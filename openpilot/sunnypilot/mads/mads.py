"""
Copyright (c) 2021-, Haibin Wen, sunnypilot, and a number of other contributors.

This file is part of sunnypilot and is licensed under the MIT License.
See the LICENSE.md file in the root directory for more details.
"""

from openpilot.cereal import log, custom

from opendbc.car import structs
from opendbc.car.hyundai.values import HyundaiFlags
from openpilot.selfdrive.selfdrived.events import ET
from openpilot.sunnypilot.mads.helpers import MadsSteeringModeOnBrake, read_steering_mode_param, MADS_NO_ACC_MAIN_BUTTON
from openpilot.sunnypilot.mads.state import StateMachine, GEARS_ALLOW_PAUSED_SILENT

State = custom.ModularAssistiveDrivingSystem.ModularAssistiveDrivingSystemState
ButtonType = structs.CarState.ButtonEvent.Type
EventName = log.OnroadEvent.EventName
EventNameSP = custom.OnroadEventSP.EventName
GearShifter = structs.CarState.GearShifter
SafetyModel = structs.CarParams.SafetyModel

SET_SPEED_BUTTONS = (ButtonType.accelCruise, ButtonType.resumeCruise, ButtonType.decelCruise, ButtonType.setCruise)
IGNORED_SAFETY_MODES = (SafetyModel.silent, SafetyModel.noOutput)


class ModularAssistiveDrivingSystem:
  def __init__(self, selfdrive):
    self.CP = selfdrive.CP
    self.CP_SP = selfdrive.CP_SP
    self.params = selfdrive.params

    self.enabled = False
    self.active = False
    self.available = False
    self.lateral_mismatch_counter = 0
    self.allow_always = False
    self.no_main_cruise = False
    self.selfdrive = selfdrive
    self.selfdrive.enabled_prev = False
    self.state_machine = StateMachine(self)
    self.events = self.selfdrive.events
    self.events_sp = self.selfdrive.events_sp
    self.disengage_on_accelerator = self.params.get_bool("DisengageOnAccelerator")
    if self.CP.brand == "hyundai":
      if self.CP.flags & (HyundaiFlags.HAS_LDA_BUTTON | HyundaiFlags.CANFD):
        self.allow_always = True
    if self.CP.brand == "tesla":
      self.allow_always = True

    if self.CP.brand in MADS_NO_ACC_MAIN_BUTTON:
      self.no_main_cruise = True

    # read params on init
    self.enabled_toggle = self.params.get_bool("Mads")
    self.main_enabled_toggle = False
    self.steering_mode_on_brake = read_steering_mode_param(self.CP, self.CP_SP, self.params)
    self.unified_engagement_mode = True

  def read_params(self):
    pass

  def pedal_pressed_non_gas_pressed(self, CS: structs.CarState) -> bool:
    # ignore `pedalPressed` events caused by gas presses
    disengage_on_accel = getattr(self.selfdrive, 'disengage_on_accelerator', self.disengage_on_accelerator)
    if self.events.has(EventName.pedalPressed) and not (CS.gasPressed and not self.selfdrive.CS_prev.gasPressed and disengage_on_accel):
      return True

    return False

  def should_silent_lkas_enable(self, CS: structs.CarState, pedal_pressed: bool | None = None) -> bool:
    if not CS.cruiseState.available and not self.no_main_cruise and not self.allow_always:
      return False

    if pedal_pressed is None:
      pedal_pressed = self.pedal_pressed_non_gas_pressed(CS)
    if self.steering_mode_on_brake == MadsSteeringModeOnBrake.PAUSE and (CS.brakePressed or CS.regenBraking or pedal_pressed):
      return False

    if (
      self.events_sp.contains_in_list(GEARS_ALLOW_PAUSED_SILENT)
      or self.state_machine.check_contains(ET.NO_ENTRY)
      or self.state_machine.check_contains(ET.SOFT_DISABLE)
    ):
      return False

    return True

  def block_unified_engagement_mode(self) -> bool:
    """Strip pcmEnable/buttonEnable unless selfdrive.enabled just rose and either
    UEM is active or MADS is already enabled (preserving the promotion engage chime)."""
    if not self.selfdrive.enabled or self.selfdrive.enabled_prev:
      return True

    if not self.unified_engagement_mode and not self.enabled:
      return True

    return False

  def get_wrong_car_mode(self, alert_only: bool) -> None:
    if alert_only:
      if self.events.has(EventName.wrongCarMode):
        self.replace_event(EventName.wrongCarMode, EventNameSP.wrongCarModeAlertOnly)
    else:
      self.events.remove(EventName.wrongCarMode)

  def transition_paused_state(self):
    if self.state_machine.state != State.paused and not self.events_sp.has(EventNameSP.silentLkasDisable):
      self.events_sp.add(EventNameSP.silentLkasDisable)

  def add_lkas_disable(self):
    if not self.events_sp.has(EventNameSP.lkasDisable):
      self.events_sp.add(EventNameSP.lkasDisable)

  def replace_event(self, old_event: int, new_event: int):
    self.events.remove(old_event)
    self.events_sp.add(new_event)

  def data_sample(self):
    # When the safety and selfdrived do not agree on controls_allowed_lateral
    # we want to disengage sunnypilot. However the status from the panda goes through
    # another socket other than the CAN messages and one can arrive earlier than the other.
    # Therefore we allow a mismatch for two samples, then we trigger the disengagement.
    if not self.active or self.selfdrive.enabled:
      self.lateral_mismatch_counter = 0
    elif any(not ps.controlsAllowedLateral for ps in self.selfdrive.sm['pandaStates']
             if ps.safetyModel not in IGNORED_SAFETY_MODES):
      self.lateral_mismatch_counter += 1

  def update_events(self, CS: structs.CarState) -> bool:
    if not self.selfdrive.enabled and not self.selfdrive.enabled_prev and self.enabled:
      if CS.standstill:
        if self.events.has(EventName.doorOpen):
          self.replace_event(EventName.doorOpen, EventNameSP.silentDoorOpen)
          self.transition_paused_state()
        if self.events.has(EventName.seatbeltNotLatched):
          self.replace_event(EventName.seatbeltNotLatched, EventNameSP.silentSeatbeltNotLatched)
          self.transition_paused_state()
      if self.events.has(EventName.wrongGear) and (CS.vEgo < 2.5 or CS.gearShifter == GearShifter.reverse):
        self.replace_event(EventName.wrongGear, EventNameSP.silentWrongGear)
        self.transition_paused_state()
      if self.events.has(EventName.reverseGear):
        self.replace_event(EventName.reverseGear, EventNameSP.silentReverseGear)
        self.transition_paused_state()
      if self.events.has(EventName.brakeHold):
        self.replace_event(EventName.brakeHold, EventNameSP.silentBrakeHold)
        self.transition_paused_state()
      if self.events.has(EventName.parkBrake):
        self.replace_event(EventName.parkBrake, EventNameSP.silentParkBrake)
        self.transition_paused_state()

      if self.steering_mode_on_brake == MadsSteeringModeOnBrake.PAUSE:
        if CS.brakePressed or CS.regenBraking or self.pedal_pressed_non_gas_pressed(CS):
          self.transition_paused_state()

      self.events.remove(EventName.preEnableStandstill)
      self.events.remove(EventName.belowEngageSpeed)
      self.events.remove(EventName.speedTooLow)
      self.events.remove(EventName.cruiseDisabled)
      self.events.remove(EventName.manualRestart)
      self.events.remove(EventName.espActive)

    selfdrive_enable_events = self.events.has(EventName.pcmEnable) or self.events.has(EventName.buttonEnable)
    set_speed_btns_enable = any(be.type in SET_SPEED_BUTTONS for be in CS.buttonEvents)

    # wrongCarMode alert only or actively block control
    self.get_wrong_car_mode(selfdrive_enable_events or set_speed_btns_enable)

    if selfdrive_enable_events:
      if self.pedal_pressed_non_gas_pressed(CS):
        self.events_sp.add(EventNameSP.pedalPressedAlertOnly)

      if self.block_unified_engagement_mode():
        self.events.remove(EventName.pcmEnable)
        self.events.remove(EventName.buttonEnable)
    else:
      if self.main_enabled_toggle:
        if CS.cruiseState.available and not self.selfdrive.CS_prev.cruiseState.available:
          self.events_sp.add(EventNameSP.lkasEnable)

    if self.enabled and not self.selfdrive.enabled and self.selfdrive.enabled_prev:
      soft_disable_expired = (
        self.state_machine.state == State.softDisabling
        and self.selfdrive.state_machine.soft_disable_timer <= 0
        and self.state_machine.check_contains(ET.SOFT_DISABLE)
        and ET.USER_DISABLE not in getattr(self.selfdrive.state_machine, 'current_alert_types', ())
      )
      if not self.state_machine.check_contains(ET.IMMEDIATE_DISABLE) and not soft_disable_expired:
        self.add_lkas_disable()

    cancel_pressed = any(be.type == ButtonType.cancel and be.pressed for be in CS.buttonEvents)
    lkas_pressed = any(be.type == ButtonType.lkas and be.pressed for be in CS.buttonEvents)

    if cancel_pressed and self.enabled and not self.selfdrive.enabled and not self.selfdrive.enabled_prev:
      self.add_lkas_disable()

    if lkas_pressed and (CS.cruiseState.available or self.allow_always):
      if not self.selfdrive.enabled and not self.selfdrive.enabled_prev:
        if self.enabled:
          self.add_lkas_disable()
        elif not cancel_pressed and not self.events_sp.has(EventNameSP.lkasEnable):
          self.events_sp.add(EventNameSP.lkasEnable)

    if not CS.cruiseState.available and not self.no_main_cruise:
      self.events.remove(EventName.buttonEnable)
      if self.enabled and (self.selfdrive.CS_prev.cruiseState.available or not self.allow_always):
        self.add_lkas_disable()

    if self.steering_mode_on_brake == MadsSteeringModeOnBrake.DISENGAGE:
      if self.pedal_pressed_non_gas_pressed(CS):
        if self.enabled:
          self.add_lkas_disable()
        else:
          # block lkasEnable if being sent, then send pedalPressedAlertOnly event
          if self.events_sp.has(EventNameSP.lkasEnable):
            self.events_sp.remove(EventNameSP.lkasEnable)
            self.events_sp.add(EventNameSP.pedalPressedAlertOnly)

    if self.lateral_mismatch_counter >= 200:
      self.events_sp.add(EventNameSP.controlsMismatchLateral)

    pedal_pressed = self.pedal_pressed_non_gas_pressed(CS)
    for ev in (EventName.pcmDisable, EventName.buttonCancel, EventName.pedalPressed):
      while self.events.has(ev):
        self.events.remove(ev)

    can_unpause = self.should_silent_lkas_enable(CS, pedal_pressed=pedal_pressed)
    while self.events.has(EventName.wrongCruiseMode):
      self.events.remove(EventName.wrongCruiseMode)

    selfdrive_active = bool(self.selfdrive.enabled) and getattr(self.selfdrive, 'active', False) is True
    if can_unpause and self.state_machine.state == State.paused and not self.state_machine.check_contains(ET.ENABLE) and not selfdrive_active:
      self.events_sp.add(EventNameSP.silentLkasEnable)

    if self.events_sp.has(EventNameSP.silentLkasDisable) and (
      self.state_machine.has_non_silent_user_disable() or self.state_machine.check_contains(ET.IMMEDIATE_DISABLE)
    ):
      while self.events_sp.has(EventNameSP.silentLkasDisable):
        self.events_sp.remove(EventNameSP.silentLkasDisable)

    return can_unpause

  def update(self, CS: structs.CarState):
    if not self.enabled_toggle:
      return

    self.data_sample()

    can_unpause = self.update_events(CS)

    if not self.CP.passive and self.selfdrive.initialized:
      self.enabled, self.active = self.state_machine.update(can_unpause=can_unpause)

    # Copy of previous SelfdriveD states for MADS events handling
    self.selfdrive.enabled_prev = self.selfdrive.enabled
