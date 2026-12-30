"""
Copyright (c) 2021-, Haibin Wen, sunnypilot, and a number of other contributors.

This file is part of sunnypilot and is licensed under the MIT License.
See the LICENSE.md file in the root directory for more details.
"""

from openpilot.cereal import log, custom
from openpilot.selfdrive.selfdrived.events import ET
from openpilot.selfdrive.selfdrived.state import SOFT_DISABLE_TIME
from openpilot.common.realtime import DT_CTRL

State = custom.ModularAssistiveDrivingSystem.ModularAssistiveDrivingSystemState
EventName = log.OnroadEvent.EventName
EventNameSP = custom.OnroadEventSP.EventName

ACTIVE_STATES = (State.enabled, State.softDisabling, State.overriding)
ENABLED_STATES = (State.paused, *ACTIVE_STATES)

GEARS_ALLOW_PAUSED_SILENT = [EventNameSP.silentWrongGear, EventNameSP.silentReverseGear, EventNameSP.silentBrakeHold,
                             EventNameSP.silentDoorOpen, EventNameSP.silentSeatbeltNotLatched, EventNameSP.silentParkBrake]
GEARS_ALLOW_PAUSED = [EventName.wrongGear, EventName.reverseGear, EventName.brakeHold,
                      EventName.doorOpen, EventName.seatbeltNotLatched, EventName.parkBrake]


class StateMachine:
  def __init__(self, mads):
    self.mads = mads
    self.selfdrive = mads.selfdrive
    self.ss_state_machine = mads.selfdrive.state_machine
    self._events = mads.selfdrive.events
    self._events_sp = mads.selfdrive.events_sp

    self.state = State.disabled

  def append_alert_type(self, alert_type):
    if alert_type not in self.ss_state_machine.current_alert_types:
      self.ss_state_machine.current_alert_types.append(alert_type)

  def add_current_alert_types(self, alert_type):
    if not self.selfdrive.enabled:
      self.append_alert_type(alert_type)

  def has_non_silent_user_disable(self) -> bool:
    if self._events.contains(ET.USER_DISABLE):
      return True
    mapping = self._events_sp.get_events_mapping()
    return any(
      e != EventNameSP.silentLkasDisable and ET.USER_DISABLE in mapping.get(e, {})
      for e in self._events_sp.names
    )

  def check_contains(self, event_type: str) -> bool:
    return bool(self._events.contains(event_type) or self._events_sp.contains(event_type))

  def check_contains_in_list(self) -> bool:
    return bool(self._events.contains_in_list(GEARS_ALLOW_PAUSED) or self._events_sp.contains_in_list(GEARS_ALLOW_PAUSED_SILENT))

  def update(self, can_unpause: bool = True):
    # soft disable timer and current alert types are from the state machine of openpilot
    # decrement the soft disable timer at every step, as it's reset on
    # entrance in SOFT_DISABLING state

    # ENABLED, SOFT DISABLING, PAUSED, OVERRIDING
    if self.state != State.disabled:
      # immediate and user disable always have priority in a non-disabled state
      if self.check_contains(ET.IMMEDIATE_DISABLE):
        self.state = State.disabled
        self.add_current_alert_types(ET.IMMEDIATE_DISABLE)

      elif self.check_contains(ET.USER_DISABLE):
        if self._events_sp.has(EventNameSP.silentLkasDisable) and not self.has_non_silent_user_disable():
          self.state = State.paused
        else:
          self.state = State.disabled
        self.append_alert_type(ET.USER_DISABLE)

      else:
        selfdrive_active = bool(self.selfdrive.enabled) and getattr(self.selfdrive, 'active', False) is True
        selfdrive_pre_enabled = bool(self.selfdrive.enabled) and getattr(self.selfdrive, 'active', False) is False
        # ENABLED
        if self.state == State.enabled:
          if self.check_contains(ET.SOFT_DISABLE):
            self.state = State.softDisabling
            if not selfdrive_active:
              self.ss_state_machine.soft_disable_timer = int(SOFT_DISABLE_TIME / DT_CTRL)
              self.append_alert_type(ET.SOFT_DISABLE)

          elif self.check_contains(ET.OVERRIDE_LATERAL):
            self.state = State.overriding
            self.add_current_alert_types(ET.OVERRIDE_LATERAL)

        # SOFT DISABLING
        elif self.state == State.softDisabling:
          if not self.check_contains(ET.SOFT_DISABLE):
            # no more soft disabling condition, so go back to ENABLED
            self.state = State.enabled

          elif self.ss_state_machine.soft_disable_timer > 0:
            if not selfdrive_active:
              self.append_alert_type(ET.SOFT_DISABLE)

          elif self.ss_state_machine.soft_disable_timer <= 0:
            if selfdrive_active:
              self.state = State.enabled
            elif selfdrive_pre_enabled:
              self.state = State.paused
            else:
              self.state = State.disabled

        # PAUSED
        elif self.state == State.paused:
          if selfdrive_active:
            if self.check_contains(ET.SOFT_DISABLE):
              self.state = State.softDisabling
              if self.ss_state_machine.soft_disable_timer <= 0:
                self.ss_state_machine.soft_disable_timer = int(SOFT_DISABLE_TIME / DT_CTRL)
              self.append_alert_type(ET.SOFT_DISABLE)
            elif self.check_contains(ET.OVERRIDE_LATERAL):
              self.state = State.overriding
            else:
              self.state = State.enabled
          elif self.check_contains(ET.ENABLE):
            if self.check_contains(ET.NO_ENTRY):
              self.add_current_alert_types(ET.NO_ENTRY)
            elif can_unpause:
              if self.check_contains(ET.OVERRIDE_LATERAL):
                self.state = State.overriding
              else:
                self.state = State.enabled
              self.add_current_alert_types(ET.ENABLE)

        # OVERRIDING
        elif self.state == State.overriding:
          if self.check_contains(ET.SOFT_DISABLE):
            self.state = State.softDisabling
            if not selfdrive_active:
              self.ss_state_machine.soft_disable_timer = int(SOFT_DISABLE_TIME / DT_CTRL)
              self.append_alert_type(ET.SOFT_DISABLE)
          elif not self.check_contains(ET.OVERRIDE_LATERAL):
            self.state = State.enabled
          else:
            self.add_current_alert_types(ET.OVERRIDE_LATERAL)

    # DISABLED
    elif self.state == State.disabled:
      if self.check_contains(ET.ENABLE):
        if self.check_contains(ET.NO_ENTRY):
          if (getattr(self.mads, 'main_enabled_toggle', False) and self.check_contains_in_list()
              and not self.check_contains(ET.IMMEDIATE_DISABLE) and not self.has_non_silent_user_disable()):
            self.state = State.paused
          self.add_current_alert_types(ET.NO_ENTRY)

        elif not self.check_contains(ET.IMMEDIATE_DISABLE) and not self.has_non_silent_user_disable():
          if not can_unpause and bool(self.selfdrive.enabled) and getattr(self.selfdrive, 'active', False) is False:
            self.state = State.paused
          elif self.check_contains(ET.OVERRIDE_LATERAL):
            self.state = State.overriding
          else:
            self.state = State.enabled
          self.add_current_alert_types(ET.ENABLE)

    # check if MADS is engaged and actuators are enabled
    enabled = self.state in ENABLED_STATES
    active = self.state in ACTIVE_STATES
    if active:
      self.append_alert_type(ET.WARNING)

    return enabled, active
