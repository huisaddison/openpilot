"""
Copyright (c) 2021-, Haibin Wen, sunnypilot, and a number of other contributors.

This file is part of sunnypilot and is licensed under the MIT License.
See the LICENSE.md file in the root directory for more details.
"""


from openpilot.cereal import log, custom
from opendbc.car import structs
from opendbc.car.toyota.values import CAR
from openpilot.common.realtime import DT_CTRL
from openpilot.selfdrive.car.car_events import CarEvents
from openpilot.selfdrive.selfdrived.alertmanager import AlertManager
from openpilot.selfdrive.selfdrived.events import ET, NormalPermanentAlert, Events
from openpilot.selfdrive.selfdrived.state import StateMachine as SelfdriveStateMachine
from openpilot.sunnypilot.mads.helpers import MadsSteeringModeOnBrake
from openpilot.sunnypilot.mads.mads import ModularAssistiveDrivingSystem
from openpilot.sunnypilot.mads.state import StateMachine, SOFT_DISABLE_TIME
from openpilot.sunnypilot.selfdrive.selfdrived.events import EventsSP, EVENTS_SP
from openpilot.common.test import OpenpilotTestCase

State = custom.ModularAssistiveDrivingSystem.ModularAssistiveDrivingSystemState
AudibleAlert = log.SelfdriveState.AudibleAlert
ButtonType = structs.CarState.ButtonEvent.Type
EventName = log.OnroadEvent.EventName
EventNameSP = custom.OnroadEventSP.EventName
GearShifter = structs.CarState.GearShifter
SafetyModel = structs.CarParams.SafetyModel
ORIG_LKAS_ENABLE_EVENT = EVENTS_SP[EventNameSP.lkasEnable]

# The event types that maintain the current state
MAINTAIN_STATES = {State.enabled: (None,), State.disabled: (None,), State.softDisabling: (ET.SOFT_DISABLE,),
                   State.paused: (None,), State.overriding: (ET.OVERRIDE_LATERAL,)}
ALL_STATES = (State.schema.enumerants.values())
# The event types checked in DISABLED section of state machine
ENABLE_EVENT_TYPES = (ET.ENABLE, ET.OVERRIDE_LATERAL)


def make_event(event_types):
  event = {}
  for ev in event_types:
    event[ev] = NormalPermanentAlert("alert")
  EVENTS_SP[0] = event  # type: ignore[assignment] # ty: ignore[invalid-assignment]
  return 0


class MockMADS:
  def __init__(self, mocker):
    self.main_enabled_toggle = False
    self.selfdrive = mocker.MagicMock()
    self.selfdrive.enabled = False
    self.selfdrive.state_machine = mocker.MagicMock()
    self.selfdrive.state_machine.current_alert_types = [ET.PERMANENT]
    self.selfdrive.events = Events()
    self.selfdrive.events_sp = EventsSP()


class TestMADSStateMachine(OpenpilotTestCase):
  def setup_method(self):
    prev = EVENTS_SP[EventNameSP.lkasEnable]
    EVENTS_SP[EventNameSP.lkasEnable] = ORIG_LKAS_ENABLE_EVENT
    self.addCleanup(EVENTS_SP.__setitem__, EventNameSP.lkasEnable, prev)
    mocker = self._fixture("mocker")
    self.mads = MockMADS(mocker)
    self.state_machine = StateMachine(self.mads)
    self.events = self.mads.selfdrive.events
    self.events_sp = self.mads.selfdrive.events_sp
    self.mads.selfdrive.state_machine.soft_disable_timer = int(SOFT_DISABLE_TIME / DT_CTRL)

  def clear_events(self):
    self.events.clear()
    self.events_sp.clear()
    self.mads.selfdrive.state_machine.current_alert_types = [ET.PERMANENT]

  def test_immediate_disable(self):
    for state in ALL_STATES:
      for et in MAINTAIN_STATES[state]:
        self.events_sp.add(make_event([et, ET.IMMEDIATE_DISABLE]))
        self.state_machine.state = state
        self.state_machine.update()
        assert State.disabled == self.state_machine.state
        self.clear_events()

  def test_user_disable(self):
    for state in ALL_STATES:
      for et in MAINTAIN_STATES[state]:
        self.events_sp.add(make_event([et, ET.USER_DISABLE]))
        self.state_machine.state = state
        self.state_machine.update()
        assert State.disabled == self.state_machine.state
        self.clear_events()

  def test_user_disable_to_paused(self):
    paused_events = (EventNameSP.silentLkasDisable, )
    for state in ALL_STATES:
      for et in MAINTAIN_STATES[state]:
        if et is not None:
          self.events_sp.add(make_event([et]))
        for en in paused_events:
          self.events_sp.add(en)
          self.state_machine.state = state
          self.state_machine.update()
          final_state = State.paused if self.events_sp.has(en) and state != State.disabled else State.disabled
          assert self.state_machine.state == final_state
          self.clear_events()

  def test_non_silent_user_disable_overrides_silent_lkas_disable(self):
    for state in (State.enabled, State.paused, State.softDisabling, State.overriding):
      for source in ("events_sp", "events"):
        with self.subTest(state=state, source=source):
          self.state_machine.state = state
          self.events_sp.add(EventNameSP.silentLkasDisable)
          if source == "events_sp":
            self.events_sp.add(EventNameSP.lkasDisable)
          else:
            self.events.add(EventName.parkBrake)
          self.state_machine.update()
          assert self.state_machine.state == State.disabled
          assert self.mads.selfdrive.state_machine.current_alert_types.count(ET.USER_DISABLE) == 1
          self.clear_events()

  def test_immediate_disable_overrides_user_and_silent_disable(self):
    for state in (State.enabled, State.paused, State.softDisabling, State.overriding):
      for user_event in (EventNameSP.silentLkasDisable, EventNameSP.lkasDisable):
        with self.subTest(state=state, user_event=user_event):
          self.state_machine.state = state
          self.events_sp.add(user_event)
          self.events_sp.add(EventNameSP.controlsMismatchLateral)
          self.state_machine.update()
          assert self.state_machine.state == State.disabled
          cat = self.mads.selfdrive.state_machine.current_alert_types
          assert cat.count(ET.IMMEDIATE_DISABLE) == 1
          assert ET.USER_DISABLE not in cat
          self.clear_events()

  def test_disabled_entry_guards(self):
    for blocker in (EventNameSP.controlsMismatchLateral, EventNameSP.lkasDisable):
      with self.subTest(blocker=blocker):
        self.state_machine.state = State.disabled
        self.events_sp.add(EventNameSP.lkasEnable)
        self.events_sp.add(blocker)
        self.state_machine.update()
        assert self.state_machine.state == State.disabled
        self.clear_events()

    for main_enabled_toggle, expected_state in ((False, State.disabled), (True, State.paused)):
      with self.subTest(main_enabled_toggle=main_enabled_toggle):
        self.mads.main_enabled_toggle = main_enabled_toggle
        self.state_machine.state = State.disabled
        self.events_sp.add(EventNameSP.lkasEnable)
        self.events.add(EventName.wrongGear)
        self.state_machine.update()
        assert self.state_machine.state == expected_state
        self.clear_events()

  def test_soft_disable(self):
    for state in ALL_STATES:
      for et in MAINTAIN_STATES[state]:
        self.events_sp.add(make_event([et, ET.SOFT_DISABLE]))
        self.state_machine.state = state
        self.state_machine.update()
        assert self.state_machine.state == State.disabled if state == State.disabled else State.softDisabling
        self.clear_events()

  def test_soft_disable_timer(self):
    self.state_machine.state = State.enabled
    self.events_sp.add(make_event([ET.SOFT_DISABLE]))
    self.state_machine.update()
    for _ in range(int(SOFT_DISABLE_TIME / DT_CTRL)):
      assert self.state_machine.state == State.softDisabling
      self.mads.selfdrive.state_machine.soft_disable_timer -= 1
      self.state_machine.update()

    assert self.state_machine.state == State.disabled
    self.clear_events()

  def test_no_entry(self):
    for et in ENABLE_EVENT_TYPES:
      self.events_sp.add(make_event([ET.NO_ENTRY, et]))
      self.state_machine.update()
      assert self.state_machine.state == State.disabled
      self.clear_events()

  def test_no_entry_paused(self):
    self.state_machine.state = State.paused
    self.events_sp.add(make_event([ET.NO_ENTRY]))
    self.state_machine.update()
    assert self.state_machine.state == State.paused
    self.clear_events()

  def test_override_lateral(self):
    self.state_machine.state = State.enabled
    self.events_sp.add(make_event([ET.OVERRIDE_LATERAL]))
    self.state_machine.update()
    assert self.state_machine.state == State.overriding
    self.clear_events()

  def test_paused_to_enabled(self):
    self.state_machine.state = State.paused
    self.events_sp.add(make_event([ET.ENABLE]))
    self.state_machine.update()
    assert self.state_machine.state == State.enabled
    self.clear_events()

  def test_maintain_states(self):
    for state in ALL_STATES:
      for et in MAINTAIN_STATES[state]:
        self.state_machine.state = state
        self.events_sp.add(make_event([et]))
        self.state_machine.update()
        assert self.state_machine.state == state
        self.clear_events()

  def test_paused_can_unpause_and_preenabled_warning(self):
    # can_unpause=False keeps State.paused paused even when ET.ENABLE is present.
    self.state_machine.state = State.paused
    self.events.add(EventName.pcmEnable)
    self.mads.selfdrive.enabled = False
    self.mads.selfdrive.active = False
    self.mads.unified_engagement_mode = True
    assert self.state_machine.update(can_unpause=False) == (True, False)
    assert self.state_machine.state == State.paused

    # ET.ENABLE + ET.NO_ENTRY still surfaces ET.NO_ENTRY when can_unpause=False.
    self.clear_events()
    self.events.add(EventName.pcmEnable)
    self.events.add(EventName.selfdriveInitializing)
    assert self.state_machine.update(can_unpause=False) == (True, False)
    assert self.state_machine.state == State.paused
    assert ET.NO_ENTRY in self.mads.selfdrive.state_machine.current_alert_types

    # USER_DISABLE and IMMEDIATE_DISABLE override State.paused regardless of can_unpause.
    for disable_ev in (EventNameSP.lkasDisable, make_event([ET.IMMEDIATE_DISABLE])):
      self.clear_events()
      self.state_machine.state = State.paused
      self.events_sp.add(disable_ev)
      self.state_machine.update(can_unpause=False)
      assert self.state_machine.state == State.disabled

    # can_unpause=True unpauses on ET.ENABLE.
    self.clear_events()
    self.state_machine.state = State.paused
    self.events.add(EventName.pcmEnable)
    assert self.state_machine.update(can_unpause=True) == (True, True)
    assert self.state_machine.state == State.enabled

    # selfdrive.active is True unpauses State.paused under UEM even when can_unpause=False.
    self.clear_events()
    self.state_machine.state = State.paused
    self.mads.selfdrive.enabled = True
    self.mads.selfdrive.active = True
    self.mads.unified_engagement_mode = True
    assert self.state_machine.update(can_unpause=False) == (True, True)
    assert self.state_machine.state == State.enabled

    # ET.WARNING must still be appended while MADS is active during preEnabled (sd.enabled=True, sd.active=False).
    self.clear_events()
    self.state_machine.state = State.enabled
    self.mads.selfdrive.enabled = True
    self.mads.selfdrive.active = False
    assert self.state_machine.update(can_unpause=True) == (True, True)
    assert ET.WARNING in self.mads.selfdrive.state_machine.current_alert_types


def _make_cs(
  cruise_available=True,
  cruise_enabled=False,
  brake_pressed=False,
  regen_braking=False,
  gas_pressed=False,
  standstill=False,
  v_ego=15.0,
  gear_shifter=GearShifter.drive,
  steer_fault_permanent=False,
  steer_fault_temporary=False,
  door_open=False,
  seatbelt_unlatched=False,
  parking_brake=False,
  button_enable=False,
  steering_pressed=False,
  button_events=(),
):
  cs = structs.CarState()
  cs.cruiseState.available = cruise_available
  cs.cruiseState.enabled = cruise_enabled
  cs.brakePressed = brake_pressed
  cs.regenBraking = regen_braking
  cs.gasPressed = gas_pressed
  cs.standstill = standstill
  cs.vEgo = v_ego
  cs.gearShifter = gear_shifter
  cs.steerFaultPermanent = steer_fault_permanent
  cs.steerFaultTemporary = steer_fault_temporary
  cs.doorOpen = door_open
  cs.seatbeltUnlatched = seatbelt_unlatched
  cs.parkingBrake = parking_brake
  cs.buttonEnable = button_enable
  cs.steeringPressed = steering_pressed
  cs.buttonEvents = list(button_events)
  return cs


def _btn(btn_type, pressed=True):
  return structs.CarState.ButtonEvent(type=btn_type, pressed=pressed)


class TestMADSDualContextStateMachine(OpenpilotTestCase):
  def setup_method(self):
    self._mocker = self._fixture("mocker")
    # TestMADSStateMachine mutates EVENTS_SP[0] (lkasEnable); restore it for real event semantics.
    prev = EVENTS_SP[EventNameSP.lkasEnable]
    EVENTS_SP[EventNameSP.lkasEnable] = ORIG_LKAS_ENABLE_EVENT
    self.addCleanup(EVENTS_SP.__setitem__, EventNameSP.lkasEnable, prev)
    self._reset()

  def _reset(self):
    mocker = self._mocker

    self.CP = structs.CarParams()
    self.CP.brand = "toyota"
    self.CP.carFingerprint = CAR.TOYOTA_RAV4_TSS2_2023.value
    self.CP.pcmCruise = True
    self.CP.openpilotLongitudinalControl = False

    self.sd = mocker.MagicMock()
    self.sd.CP = self.CP
    self.sd.CP_SP = structs.CarParamsSP()
    self.sd.params = mocker.MagicMock()
    # Intentionally set conflicting remote/sunnylink values to verify they are ignored.
    self.sd.params.get_bool = mocker.MagicMock(side_effect=lambda k: {
      "Mads": True,
      "MadsMainCruiseAllowed": True,
      "MadsUnifiedEngagementMode": False,
      "DisengageOnAccelerator": False,
    }.get(k, False))
    self.sd.params.get = mocker.MagicMock(return_value=MadsSteeringModeOnBrake.DISENGAGE)

    self.sd.events = Events()
    self.sd.events_sp = EventsSP()
    self.sd.enabled = False
    self.sd.active = False
    self.sd.enabled_prev = False
    self.sd.disengage_on_accelerator = False
    self.sd.initialized = True
    self.sd.CS_prev = _make_cs(cruise_available=False, cruise_enabled=False)
    self.sd.state_machine = SelfdriveStateMachine()

    panda_state = mocker.MagicMock()
    panda_state.controlsAllowedLateral = True
    panda_state.safetyModel = SafetyModel.toyota
    self.sd.sm = {'pandaStates': [panda_state]}

    self.car_events = CarEvents(self.CP)
    self.mads = ModularAssistiveDrivingSystem(self.sd)
    self.am = AlertManager()
    self.frame = 0

  def _step(self, cs, extra_events=()):
    self.sd.events.clear()
    self.sd.events_sp.clear()

    cc = structs.CarControl()
    self.sd.events.add_from_msg(self.car_events.update(cs, self.sd.CS_prev, cc).to_msg())
    # Match selfdrived.py:296-299 pedalPressed condition.
    if (cs.gasPressed and not self.sd.CS_prev.gasPressed and self.sd.disengage_on_accelerator) or \
       (cs.brakePressed and (not self.sd.CS_prev.brakePressed or not cs.standstill)) or \
       (cs.regenBraking and (not self.sd.CS_prev.regenBraking or not cs.standstill)):
      self.sd.events.add(EventName.pedalPressed)
    for ev in extra_events:
      self.sd.events.add(ev)

    self.sd.enabled, self.sd.active = self.sd.state_machine.update(self.sd.events)
    self.mads.update(cs)
    self.frame += 1
    self._process_alerts(self.am, self.frame, cs)
    self.sd.CS_prev = cs

    # Invariant: no illegal LON_ONLY state (longitudinal enabled/active without MADS lateral enabled/active).
    assert not (self.sd.enabled and not self.mads.enabled)
    assert not (self.sd.active and not self.mads.active)
    return self._context(cs)

  def _context(self, cs):
    if not cs.cruiseState.available:
      assert not self.sd.enabled and not self.mads.enabled
      return "OFF"
    if self.sd.enabled and self.mads.enabled:
      return "LON_AND_LAT"
    if not self.sd.enabled and self.mads.enabled:
      return "LAT_ONLY"
    return "ARMED"

  def _enter_armed(self):
    assert self._step(_make_cs(cruise_available=True, cruise_enabled=False)) == "ARMED"

  def _enter_lat_only(self, brake_pressed=False, standstill=False, v_ego=15.0):
    self._enter_armed()
    ctx = self._step(_make_cs(
      cruise_available=True,
      cruise_enabled=False,
      brake_pressed=brake_pressed,
      standstill=standstill,
      v_ego=v_ego,
      button_events=[_btn(ButtonType.lkas, True), _btn(ButtonType.lkas, False)],
    ))
    assert ctx == "LAT_ONLY"
    assert self.mads.enabled and self.mads.active and not self.sd.enabled

  def _enter_lon_and_lat_from_armed(self):
    self._enter_armed()
    assert self._step(_make_cs(cruise_available=True, cruise_enabled=True)) == "LON_AND_LAT"
    assert self.sd.enabled and self.mads.enabled and self.mads.active

  def _enter_lon_and_lat_from_lat_only(self):
    self._enter_lat_only()
    # Advance > 20 frames (0.2 s) so lkasEnable/enable EngagementAlert expires before promotion.
    for _ in range(25):
      assert self._step(_make_cs(cruise_available=True, cruise_enabled=False)) == "LAT_ONLY"
    assert self.am.current_alert.audible_alert == AudibleAlert.none
    assert self._step(_make_cs(cruise_available=True, cruise_enabled=True)) == "LON_AND_LAT"
    assert self.sd.events.events.count(EventName.pcmEnable) == 1
    assert self.am.current_alert.alert_type == "pcmEnable/enable"
    assert self.am.current_alert.audible_alert == AudibleAlert.engage
    assert self.sd.enabled and self.mads.enabled and self.mads.active

  def test_off_to_armed_ignores_main_cruise_toggle(self):
    assert self._context(self.sd.CS_prev) == "OFF"
    self._enter_armed()
    assert not self.sd.enabled and not self.mads.enabled and not self.mads.active

  def test_off_ignores_lta_set_res_cancel(self):
    for btns in (
      [_btn(ButtonType.lkas, True)],
      [_btn(ButtonType.decelCruise, True)],
      [_btn(ButtonType.accelCruise, True)],
      [_btn(ButtonType.resumeCruise, True)],
      [_btn(ButtonType.cancel, True)],
    ):
      assert self._step(_make_cs(cruise_available=False, cruise_enabled=False, button_events=btns)) == "OFF"

  def test_armed_lta_to_lat_only(self):
    self._enter_lat_only()

  def test_armed_lta_with_brake_held_enters_lat_only(self):
    for standstill, v_ego in ((True, 0.0), (False, 10.0)):
      with self.subTest(standstill=standstill):
        self._reset()
        self._enter_lat_only(brake_pressed=True, standstill=standstill, v_ego=v_ego)

  def test_armed_pcm_enable_to_lon_and_lat(self):
    self._enter_lon_and_lat_from_armed()

  def test_armed_rejected_pcm_enable_stays_armed(self):
    self._enter_armed()
    ctx = self._step(_make_cs(cruise_available=True, cruise_enabled=True, brake_pressed=True, standstill=False, v_ego=10.0))
    assert ctx == "ARMED"
    assert not self.sd.enabled and not self.mads.enabled

  def test_lat_only_survives_brake_moving_and_standstill(self):
    self._enter_lat_only()
    for standstill, v_ego in ((False, 10.0), (True, 0.0)):
      assert self._step(_make_cs(cruise_available=True, cruise_enabled=False, brake_pressed=True, standstill=standstill, v_ego=v_ego)) == "LAT_ONLY"
      assert self.mads.enabled and self.mads.active

  def test_lat_only_ignores_lta(self):
    self._enter_lat_only()
    for _ in range(25):
      assert self._step(_make_cs(cruise_available=True, cruise_enabled=False)) == "LAT_ONLY"
    ctx = self._step(_make_cs(cruise_available=True, cruise_enabled=False, button_events=[_btn(ButtonType.lkas, True), _btn(ButtonType.lkas, False)]))
    assert ctx == "LAT_ONLY"
    assert self.mads.enabled and self.mads.active
    assert not self.sd.events_sp.has(EventNameSP.lkasDisable)
    assert self.am.current_alert.audible_alert == AudibleAlert.none

    # Pressing LTA while in LAT_ONLY State.paused is also ignored; Cancel exits to ARMED.
    assert self._step(_make_cs(cruise_available=True, cruise_enabled=False, standstill=True, v_ego=0.0, gear_shifter=GearShifter.park)) == "LAT_ONLY"
    assert self.mads.state_machine.state == State.paused
    ctx = self._step(_make_cs(cruise_available=True, cruise_enabled=False, standstill=True, v_ego=0.0,
                              gear_shifter=GearShifter.park, button_events=[_btn(ButtonType.lkas, True)]))
    assert ctx == "LAT_ONLY"
    assert self.mads.state_machine.state == State.paused
    assert not self.sd.events_sp.has(EventNameSP.lkasDisable)
    assert self.am.current_alert.audible_alert == AudibleAlert.none
    ctx = self._step(_make_cs(cruise_available=True, cruise_enabled=False, standstill=True, v_ego=0.0,
                              gear_shifter=GearShifter.park, button_events=[_btn(ButtonType.cancel, True)]))
    assert ctx == "ARMED"
    assert self.mads.state_machine.state == State.disabled
    assert self.sd.events_sp.events.count(EventNameSP.lkasDisable) == 1

  def test_lat_only_cancel_to_armed_and_release_does_not_disable_next_lta(self):
    self._enter_lat_only()
    assert self._step(_make_cs(cruise_available=True, cruise_enabled=False, button_events=[_btn(ButtonType.cancel, True)])) == "ARMED"
    # Release edge paired with a quick LTA press must not immediately disable LAT_ONLY.
    ctx = self._step(_make_cs(cruise_available=True, cruise_enabled=False, button_events=[_btn(ButtonType.cancel, False), _btn(ButtonType.lkas, True)]))
    assert ctx == "LAT_ONLY"
    assert self.mads.enabled and self.mads.active

  def test_lat_only_promotes_to_lon_and_lat_with_engage_chime(self):
    self._enter_lon_and_lat_from_lat_only()
    for _ in range(25):
      assert self._step(_make_cs(cruise_available=True, cruise_enabled=True)) == "LON_AND_LAT"
      assert not self.sd.events.has(EventName.pcmEnable)
    assert self.am.current_alert.audible_alert == AudibleAlert.none

  def test_lon_and_lat_ignores_lta(self):
    self._enter_lon_and_lat_from_armed()
    ctx = self._step(_make_cs(cruise_available=True, cruise_enabled=True, button_events=[_btn(ButtonType.lkas, True), _btn(ButtonType.lkas, False)]))
    assert ctx == "LON_AND_LAT"
    assert not self.sd.events_sp.has(EventNameSP.manualSteeringRequired)
    assert self.sd.enabled and self.mads.enabled and self.mads.active

  def test_lon_and_lat_brake_and_cancel_exit_uniformly_to_armed(self):
    cases = (
      ("from_armed_brake", self._enter_lon_and_lat_from_armed, _make_cs(cruise_available=True, cruise_enabled=False, brake_pressed=True)),
      ("from_armed_cancel_pcm_only", self._enter_lon_and_lat_from_armed, _make_cs(cruise_available=True, cruise_enabled=False)),
      ("from_armed_cancel_btn_same_frame", self._enter_lon_and_lat_from_armed,
       _make_cs(cruise_available=True, cruise_enabled=False, button_events=[_btn(ButtonType.cancel, True)])),
      ("from_lat_only_brake", self._enter_lon_and_lat_from_lat_only, _make_cs(cruise_available=True, cruise_enabled=False, brake_pressed=True)),
      ("from_lat_only_cancel_pcm_only", self._enter_lon_and_lat_from_lat_only, _make_cs(cruise_available=True, cruise_enabled=False)),
      ("from_lat_only_cancel_btn_same_frame", self._enter_lon_and_lat_from_lat_only,
       _make_cs(cruise_available=True, cruise_enabled=False, button_events=[_btn(ButtonType.cancel, True)])),
    )
    for name, enter, exit_cs in cases:
      with self.subTest(case=name):
        self._reset()
        enter()
        assert self._step(exit_cs) == "ARMED"
        assert self.sd.events_sp.events.count(EventNameSP.lkasDisable) == 1
        assert not self.sd.enabled and not self.mads.enabled and not self.mads.active

  def test_main_cruise_off_exits_to_off_from_all_non_off_states(self):
    for name, enter in (
      ("armed", self._enter_armed),
      ("lat_only", self._enter_lat_only),
      ("lon_and_lat", self._enter_lon_and_lat_from_armed),
    ):
      with self.subTest(state=name):
        self._reset()
        enter()
        assert self._step(_make_cs(cruise_available=False, cruise_enabled=False)) == "OFF"
        assert not self.sd.enabled and not self.mads.enabled and not self.mads.active

  def test_sunnylink_param_sync_immunity(self):
    for _ in range(10):
      self.mads.read_params()
    assert self.mads.main_enabled_toggle is False
    assert self.mads.unified_engagement_mode is True
    assert self.mads.steering_mode_on_brake == MadsSteeringModeOnBrake.REMAIN_ACTIVE

  def test_immediate_disable_in_lat_only_and_lon_and_lat(self):
    for name, enter, cruise_enabled in (
      ("lat_only", self._enter_lat_only, False),
      ("lon_and_lat", self._enter_lon_and_lat_from_armed, True),
    ):
      with self.subTest(state=name):
        self._reset()
        enter()
        self._step(_make_cs(cruise_available=True, cruise_enabled=cruise_enabled, steer_fault_permanent=True))
        assert not self.sd.enabled and not self.mads.enabled and not self.mads.active
        assert ET.IMMEDIATE_DISABLE in self.sd.state_machine.current_alert_types
        assert ET.USER_DISABLE not in self.sd.state_machine.current_alert_types

  def test_lat_only_gear_pause_and_resume(self):
    self._enter_lat_only()
    for gear in (GearShifter.park, GearShifter.reverse):
      self._step(_make_cs(cruise_available=True, cruise_enabled=False, v_ego=0.0, standstill=True, gear_shifter=gear))
      assert self.mads.state_machine.state == State.paused
      assert self.mads.enabled and not self.mads.active

      self._step(_make_cs(cruise_available=True, cruise_enabled=False, v_ego=0.0, standstill=True, gear_shifter=GearShifter.drive))
      assert self.mads.state_machine.state == State.enabled
      assert self.mads.enabled and self.mads.active

  def _process_alerts(self, am, frame, cs):
    clear_event_types = set()
    if ET.WARNING not in self.sd.state_machine.current_alert_types:
      clear_event_types.add(ET.WARNING)
    if self.sd.enabled or (ET.NO_ENTRY not in (c := self.sd.state_machine.current_alert_types) and (ET.ENABLE in c or ET.USER_DISABLE in c)):
      clear_event_types.add(ET.NO_ENTRY)
    callback_args = [self.CP, cs, self.sd.sm, False, self.sd.state_machine.soft_disable_timer, None]
    alerts = self.sd.events.create_alerts(self.sd.state_machine.current_alert_types, callback_args)
    alerts_sp = self.sd.events_sp.create_alerts(self.sd.state_machine.current_alert_types, callback_args)
    am.add_many(frame, alerts + alerts_sp)
    am.process_alerts(frame, clear_event_types)

  def test_lat_only_same_frame_pause_and_main_cruise_off_disables_and_chimes(self):
    cases = (
      ("door_open_standstill", {"standstill": True, "v_ego": 0.0, "door_open": True}),
      ("seatbelt_standstill", {"standstill": True, "v_ego": 0.0, "seatbelt_unlatched": True}),
      ("park_standstill", {"standstill": True, "v_ego": 0.0, "gear_shifter": GearShifter.park}),
      ("reverse_moving", {"standstill": False, "v_ego": 1.0, "gear_shifter": GearShifter.reverse}),
      ("park_brake_moving", {"standstill": False, "v_ego": 5.0, "parking_brake": True}),
    )
    for name, pause_kwargs in cases:
      with self.subTest(case=name):
        self._reset()
        am = AlertManager()
        self._enter_lat_only()

        # Prime AlertManager with silentLkasDisable inserted before lkasDisable to catch tie-break muting.
        pause_cs = _make_cs(cruise_available=True, cruise_enabled=False, standstill=True, v_ego=0.0, door_open=True)
        self._step(pause_cs)
        assert self.mads.state_machine.state == State.paused
        self._process_alerts(am, 1, pause_cs)
        assert "silentLkasDisable/userDisable" in am.alerts

        resume_cs = _make_cs(cruise_available=True, cruise_enabled=False, standstill=True, v_ego=0.0)
        self._step(resume_cs)
        assert self.mads.state_machine.state == State.enabled
        self._process_alerts(am, 2, resume_cs)

        exit_cs = _make_cs(cruise_available=False, cruise_enabled=False, **pause_kwargs)
        assert self._step(exit_cs) == "OFF"
        self._process_alerts(am, 100, exit_cs)
        assert self.mads.state_machine.state == State.disabled
        assert not self.sd.events_sp.has(EventNameSP.silentLkasDisable)
        assert self.sd.events_sp.events.count(EventNameSP.lkasDisable) == 1
        assert self.sd.state_machine.current_alert_types.count(ET.USER_DISABLE) == 1
        assert am.current_alert.audible_alert == AudibleAlert.disengage

        self.sd.sm['pandaStates'][0].controlsAllowedLateral = False
        for _ in range(5):
          assert self._step(_make_cs(cruise_available=False, cruise_enabled=False)) == "OFF"
          assert self.mads.state_machine.state == State.disabled
          assert not self.mads.enabled and not self.mads.active
          assert self.mads.lateral_mismatch_counter == 0

  def test_lat_only_paused_main_cruise_off_and_level_recovery(self):
    self._enter_lat_only()
    self._step(_make_cs(cruise_available=True, cruise_enabled=False, v_ego=0.0, standstill=True, gear_shifter=GearShifter.park))
    assert self.mads.state_machine.state == State.paused

    assert self._step(_make_cs(cruise_available=False, cruise_enabled=False, v_ego=0.0, standstill=True, gear_shifter=GearShifter.park)) == "OFF"
    assert self.mads.state_machine.state == State.disabled
    assert not self.mads.enabled and not self.mads.active
    assert self.sd.events_sp.events.count(EventNameSP.lkasDisable) == 1

    # Level-enforced recovery if already paused while CS_prev.cruiseState.available is False.
    self._reset()
    self._enter_lat_only()
    self._step(_make_cs(cruise_available=True, cruise_enabled=False, v_ego=0.0, standstill=True, gear_shifter=GearShifter.park))
    assert self.mads.state_machine.state == State.paused
    self.sd.CS_prev = _make_cs(cruise_available=False, cruise_enabled=False, v_ego=0.0, standstill=True, gear_shifter=GearShifter.park)
    assert self._step(_make_cs(cruise_available=False, cruise_enabled=False, v_ego=0.0, standstill=True, gear_shifter=GearShifter.park)) == "OFF"
    assert self.mads.state_machine.state == State.disabled
    assert self.sd.events_sp.events.count(EventNameSP.lkasDisable) == 1
    assert self._step(_make_cs(cruise_available=False, cruise_enabled=False, v_ego=0.0, standstill=True, gear_shifter=GearShifter.drive)) == "OFF"
    assert self.mads.state_machine.state == State.disabled

  def test_lat_only_same_frame_pause_with_cancel_exits_and_lta_pauses(self):
    pause_cases = (
      ("door_open", {"standstill": True, "v_ego": 0.0, "door_open": True}),
      ("park", {"standstill": True, "v_ego": 0.0, "gear_shifter": GearShifter.park}),
      ("reverse", {"standstill": False, "v_ego": 1.0, "gear_shifter": GearShifter.reverse}),
      ("park_brake", {"standstill": False, "v_ego": 5.0, "parking_brake": True}),
    )
    for name, pause_kwargs in pause_cases:
      with self.subTest(button="cancel", case=name):
        self._reset()
        self._enter_lat_only()
        exit_cs = _make_cs(cruise_available=True, cruise_enabled=False, button_events=[_btn(ButtonType.cancel, True)], **pause_kwargs)
        assert self._step(exit_cs) == "ARMED"
        assert self.mads.state_machine.state == State.disabled
        assert not self.sd.events_sp.has(EventNameSP.silentLkasDisable)
        assert self.sd.events_sp.events.count(EventNameSP.lkasDisable) == 1
        assert self._step(_make_cs(cruise_available=True, cruise_enabled=False)) == "ARMED"
        assert self.mads.state_machine.state == State.disabled

      with self.subTest(button="lta", case=name):
        self._reset()
        self._enter_lat_only()
        pause_cs = _make_cs(cruise_available=True, cruise_enabled=False, button_events=[_btn(ButtonType.lkas, True)], **pause_kwargs)
        assert self._step(pause_cs) == "LAT_ONLY"
        assert self.mads.state_machine.state == State.paused
        assert not self.sd.events_sp.has(EventNameSP.lkasDisable)
        assert self._step(_make_cs(cruise_available=True, cruise_enabled=False)) == "LAT_ONLY"
        assert self.mads.state_machine.state == State.enabled

  def test_armed_lta_with_no_entry_refuses_without_paused_latch_or_spam(self):
    cases = (
      ("park", {"v_ego": 0.0, "standstill": True, "gear_shifter": GearShifter.park}),
      ("reverse", {"v_ego": 0.0, "standstill": True, "gear_shifter": GearShifter.reverse}),
      ("door_open_moving", {"v_ego": 10.0, "standstill": False, "door_open": True}),
      ("seatbelt_moving", {"v_ego": 10.0, "standstill": False, "seatbelt_unlatched": True}),
    )
    for name, kw in cases:
      with self.subTest(case=name):
        self._reset()
        self._enter_armed()
        assert self._step(_make_cs(cruise_available=True, cruise_enabled=False, button_events=[_btn(ButtonType.lkas, True)], **kw)) == "ARMED"
        assert self.mads.state_machine.state == State.disabled
        assert not self.mads.enabled
        assert ET.NO_ENTRY in self.sd.state_machine.current_alert_types

        # Subsequent ticks without LTA must not re-trigger NO_ENTRY spam or latch into State.paused.
        assert self._step(_make_cs(cruise_available=True, cruise_enabled=False, **kw)) == "ARMED"
        assert self.mads.state_machine.state == State.disabled
        assert ET.NO_ENTRY not in self.sd.state_machine.current_alert_types

        # Clearing the condition must remain ARMED instead of silently engaging lateral.
        assert self._step(_make_cs(cruise_available=True, cruise_enabled=False)) == "ARMED"
        assert self.mads.state_machine.state == State.disabled
        assert not self.mads.enabled and not self.mads.active

  def test_lon_and_lat_exits_cleanly_on_reverse_park_brake_main_cruise_off_and_soft_disable(self):
    # reverseGear exit
    self._reset()
    self._enter_lon_and_lat_from_armed()
    assert self._step(_make_cs(cruise_available=True, cruise_enabled=True, v_ego=1.0, gear_shifter=GearShifter.reverse)) == "ARMED"
    assert self.mads.state_machine.state == State.disabled
    assert self.sd.events.has(EventName.reverseGear)
    assert not self.sd.events_sp.has(EventNameSP.silentReverseGear)
    assert not self.sd.events_sp.has(EventNameSP.silentLkasDisable)
    assert self.sd.events_sp.events.count(EventNameSP.lkasDisable) == 1
    assert self.sd.state_machine.current_alert_types.count(ET.USER_DISABLE) == 1
    assert self._step(_make_cs(cruise_available=True, cruise_enabled=False)) == "ARMED"

    # parkBrake exit
    self._reset()
    self._enter_lon_and_lat_from_armed()
    assert self._step(_make_cs(cruise_available=True, cruise_enabled=True, v_ego=5.0, parking_brake=True)) == "ARMED"
    assert self.mads.state_machine.state == State.disabled
    assert self.sd.events.has(EventName.parkBrake)
    assert not self.sd.events_sp.has(EventNameSP.silentParkBrake)
    assert not self.sd.events_sp.has(EventNameSP.silentLkasDisable)
    assert self.sd.events_sp.events.count(EventNameSP.lkasDisable) == 1
    assert self.sd.state_machine.current_alert_types.count(ET.USER_DISABLE) == 1
    assert self._step(_make_cs(cruise_available=True, cruise_enabled=False)) == "ARMED"

    # Main Cruise OFF alone and paired with reverse / parkBrake
    for name, extra in (
      ("alone", {}),
      ("with_reverse", {"v_ego": 1.0, "gear_shifter": GearShifter.reverse}),
      ("with_park_brake", {"v_ego": 5.0, "parking_brake": True}),
    ):
      with self.subTest(main_cruise_off=name):
        self._reset()
        self._enter_lon_and_lat_from_armed()
        assert self._step(_make_cs(cruise_available=False, cruise_enabled=False, **extra)) == "OFF"
        assert self.mads.state_machine.state == State.disabled
        assert self.sd.events_sp.events.count(EventNameSP.lkasDisable) == 1
        assert not self.sd.events_sp.has(EventNameSP.silentLkasDisable)

    # 3.0s softDisabling expiry while doorOpen at standstill
    self._reset()
    self._enter_lon_and_lat_from_armed()
    sd_cs = _make_cs(cruise_available=True, cruise_enabled=True, v_ego=0.0, standstill=True, door_open=True)
    self._step(sd_cs)
    assert self.mads.state_machine.state == State.softDisabling
    for _ in range(int(SOFT_DISABLE_TIME / DT_CTRL) - 1):
      self._step(sd_cs)
      assert self.mads.state_machine.state == State.softDisabling
    assert self._step(sd_cs) == "ARMED"
    assert self.mads.state_machine.state == State.disabled
    assert not self.sd.enabled and not self.mads.enabled
    assert not self.sd.events_sp.has(EventNameSP.lkasDisable)
    assert not self.sd.events_sp.has(EventNameSP.silentLkasDisable)
    assert self._step(_make_cs(cruise_available=True, cruise_enabled=False, v_ego=0.0, standstill=True)) == "ARMED"

  def test_lat_only_same_frame_pause_and_immediate_disable(self):
    self._enter_lat_only()
    fault_cs = _make_cs(cruise_available=True, cruise_enabled=False, v_ego=0.0, standstill=True, door_open=True, steer_fault_permanent=True)
    assert self._step(fault_cs) == "ARMED"
    assert self.mads.state_machine.state == State.disabled
    assert self.sd.state_machine.current_alert_types.count(ET.IMMEDIATE_DISABLE) == 1
    assert ET.USER_DISABLE not in self.sd.state_machine.current_alert_types
    assert not self.sd.events_sp.has(EventNameSP.silentLkasDisable)

  def test_armed_same_frame_lta_and_cancel_and_duplicate_lta(self):
    self._enter_armed()
    both_cs = _make_cs(cruise_available=True, cruise_enabled=False, button_events=[_btn(ButtonType.lkas, True), _btn(ButtonType.cancel, True)])
    assert self._step(both_cs) == "ARMED"
    assert self.mads.state_machine.state == State.disabled
    assert not self.sd.events_sp.has(EventNameSP.lkasEnable)

    dup_cs = _make_cs(cruise_available=True, cruise_enabled=False, button_events=[_btn(ButtonType.lkas, True), _btn(ButtonType.lkas, True)])
    assert self._step(dup_cs) == "LAT_ONLY"
    assert self.sd.events_sp.events.count(EventNameSP.lkasEnable) == 1

  def test_button_enable_promotion_and_cruising_strip(self):
    self.CP.pcmCruise = False
    self.car_events = CarEvents(self.CP)
    self._enter_lat_only()
    for _ in range(25):
      assert self._step(_make_cs(cruise_available=True, cruise_enabled=False)) == "LAT_ONLY"
    assert self.am.current_alert.audible_alert == AudibleAlert.none

    assert self._step(_make_cs(cruise_available=True, cruise_enabled=False, button_enable=True)) == "LON_AND_LAT"
    assert self.sd.events.events.count(EventName.buttonEnable) == 1
    assert self.am.current_alert.alert_type == "buttonEnable/enable"
    assert self.am.current_alert.audible_alert == AudibleAlert.engage

    # Subsequent frames while cruising must strip buttonEnable.
    assert self._step(_make_cs(cruise_available=True, cruise_enabled=False, button_enable=True)) == "LON_AND_LAT"
    assert not self.sd.events.has(EventName.buttonEnable)

  def test_rapid_armed_to_lat_only_to_lon_and_lat_overtakes_lkas_enable(self):
    self._enter_lat_only()
    assert self.am.current_alert.alert_type == "lkasEnable/enable"
    assert self.am.current_alert.audible_alert == AudibleAlert.engage
    for _ in range(2):
      assert self._step(_make_cs(cruise_available=True, cruise_enabled=False)) == "LAT_ONLY"
    assert self._step(_make_cs(cruise_available=True, cruise_enabled=True)) == "LON_AND_LAT"
    assert self.am.current_alert.alert_type == "pcmEnable/enable"
    assert self.am.current_alert.audible_alert == AudibleAlert.engage

  def test_same_frame_paused_to_lon_and_lat_with_primed_alert_manager(self):
    self._enter_lat_only()
    # Prime silentLkasEnable/enable into AlertManager before pcmEnable/enable has ever been seen.
    self._step(_make_cs(cruise_available=True, cruise_enabled=False, standstill=True, v_ego=0.0, door_open=True))
    assert self.mads.state_machine.state == State.paused
    self._step(_make_cs(cruise_available=True, cruise_enabled=False, standstill=True, v_ego=0.0))
    assert self.mads.state_machine.state == State.enabled
    assert "silentLkasEnable/enable" in self.am.alerts
    assert "pcmEnable/enable" not in self.am.alerts

    for _ in range(25):
      self._step(_make_cs(cruise_available=True, cruise_enabled=False, standstill=True, v_ego=0.0))
    assert self.am.current_alert.audible_alert == AudibleAlert.none

    # Re-pause, then clear pause and promote to LON_AND_LAT on the exact same frame.
    self._step(_make_cs(cruise_available=True, cruise_enabled=False, standstill=True, v_ego=0.0, door_open=True))
    assert self.mads.state_machine.state == State.paused
    assert self._step(_make_cs(cruise_available=True, cruise_enabled=True, standstill=True, v_ego=0.0)) == "LON_AND_LAT"
    assert not self.sd.events_sp.has(EventNameSP.silentLkasEnable)
    assert self.mads.state_machine.state == State.enabled
    assert self.am.current_alert.alert_type == "pcmEnable/enable"
    assert self.am.current_alert.audible_alert == AudibleAlert.engage

  def test_pause_mode_preenable_standstill_and_brake_release(self):
    for origin in ("lat_only", "armed"):
      for with_no_entry_on_release in (False, True):
        with self.subTest(origin=origin, with_no_entry_on_release=with_no_entry_on_release):
          self._reset()
          self.CP.pcmCruise = False
          self.car_events = CarEvents(self.CP)
          self.mads.steering_mode_on_brake = MadsSteeringModeOnBrake.PAUSE
          if origin == "lat_only":
            self._enter_lat_only(brake_pressed=False, standstill=True, v_ego=0.0)
            self._step(_make_cs(cruise_available=True, cruise_enabled=False, brake_pressed=True, standstill=True, v_ego=0.0))
            assert self.mads.state_machine.state == State.paused
            for _ in range(25):
              self._step(_make_cs(cruise_available=True, cruise_enabled=False, brake_pressed=True, standstill=True, v_ego=0.0))
          else:
            self._enter_armed()
            self._step(_make_cs(cruise_available=True, cruise_enabled=False, brake_pressed=True, standstill=True, v_ego=0.0))
            for _ in range(25):
              self._step(_make_cs(cruise_available=True, cruise_enabled=False, brake_pressed=True, standstill=True, v_ego=0.0))

          assert self.am.current_alert.audible_alert == AudibleAlert.none
          enable_cs = _make_cs(cruise_available=True, cruise_enabled=False, brake_pressed=True, standstill=True, v_ego=0.0, button_enable=True)
          assert self._step(enable_cs) == "LON_AND_LAT"
          assert self.sd.enabled and not self.sd.active
          assert self.mads.state_machine.state == State.paused
          assert self.mads.enabled and not self.mads.active
          assert self.am.current_alert.alert_type == "buttonEnable/enable"
          assert self.am.current_alert.audible_alert == AudibleAlert.engage

          for _ in range(25):
            self._step(_make_cs(cruise_available=True, cruise_enabled=False, brake_pressed=True, standstill=True, v_ego=0.0))
            assert self.mads.state_machine.state == State.paused

          extra = (EventName.selfdriveInitializing,) if with_no_entry_on_release else ()
          release_cs = _make_cs(cruise_available=True, cruise_enabled=False, brake_pressed=False, standstill=True, v_ego=0.0)
          assert self._step(release_cs, extra_events=extra) == "LON_AND_LAT"
          assert self.sd.enabled and self.sd.active
          assert self.mads.state_machine.state == State.enabled
          assert self.mads.enabled and self.mads.active
          assert not self.sd.events_sp.has(EventNameSP.silentLkasEnable)
          assert self.am.current_alert.audible_alert == AudibleAlert.none

  def test_preenable_soft_disable_does_not_oscillate_and_wrong_cruise_stays_paused(self):
    # preEnabled (sd.enabled=True, sd.active=False) + ET.SOFT_DISABLE must initialize timer,
    # stay in softDisabling without flapping, and pause MADS (not disable) on 3.0s expiry.
    self.CP.pcmCruise = False
    self.car_events = CarEvents(self.CP)
    self.mads.steering_mode_on_brake = MadsSteeringModeOnBrake.REMAIN_ACTIVE
    self._enter_armed()
    self._step(_make_cs(cruise_available=True, cruise_enabled=False, brake_pressed=True, standstill=True, v_ego=0.0))
    enable_cs = _make_cs(cruise_available=True, cruise_enabled=False, brake_pressed=True, standstill=True, v_ego=0.0, button_enable=True)
    assert self._step(enable_cs) == "LON_AND_LAT"
    assert self.sd.enabled and not self.sd.active
    sd_cs = _make_cs(cruise_available=True, cruise_enabled=False, brake_pressed=True, standstill=True, v_ego=0.0, door_open=True)
    self._step(sd_cs)
    assert self.mads.state_machine.state == State.softDisabling
    assert self.sd.state_machine.soft_disable_timer == int(SOFT_DISABLE_TIME / DT_CTRL)
    assert ET.SOFT_DISABLE in self.sd.state_machine.current_alert_types
    for _ in range(int(SOFT_DISABLE_TIME / DT_CTRL) - 1):
      self._step(sd_cs)
      assert self.mads.state_machine.state == State.softDisabling
    # Timer expires while still in preEnabled -> State.paused (mads.enabled=True, mads.active=False).
    assert self._step(sd_cs) == "LON_AND_LAT"
    assert self.sd.enabled and not self.sd.active
    assert self.mads.state_machine.state == State.paused
    assert self.mads.enabled and not self.mads.active
    for _ in range(20):
      assert self._step(sd_cs) == "LON_AND_LAT"
      assert self.mads.state_machine.state == State.paused
    # Closing the door while still holding brake silently unpauses MADS; releasing brake activates both.
    closed_brake_cs = _make_cs(cruise_available=True, cruise_enabled=False, brake_pressed=True, standstill=True, v_ego=0.0)
    assert self._step(closed_brake_cs) == "LON_AND_LAT"
    assert self.mads.state_machine.state == State.enabled
    assert self.mads.enabled and self.mads.active
    release_cs = _make_cs(cruise_available=True, cruise_enabled=False, brake_pressed=False, standstill=True, v_ego=0.0)
    assert self._step(release_cs) == "LON_AND_LAT"
    assert self.sd.enabled and self.sd.active and self.mads.enabled and self.mads.active

    # ET.SOFT_DISABLE without ET.NO_ENTRY (bigModelFailed) in preEnabled stays paused without oscillating,
    # and releasing brake transitions both selfdrive and MADS into softDisabling then ARMED together.
    self._reset()
    self.CP.pcmCruise = False
    self.car_events = CarEvents(self.CP)
    self.mads.steering_mode_on_brake = MadsSteeringModeOnBrake.REMAIN_ACTIVE
    self._enter_armed()
    self._step(_make_cs(cruise_available=True, cruise_enabled=False, brake_pressed=True, standstill=True, v_ego=0.0))
    assert self._step(enable_cs) == "LON_AND_LAT"
    assert self.sd.enabled and not self.sd.active
    self._step(closed_brake_cs, extra_events=(EventName.bigModelFailed,))
    assert self.mads.state_machine.state == State.softDisabling
    for _ in range(int(SOFT_DISABLE_TIME / DT_CTRL) - 1):
      self._step(closed_brake_cs, extra_events=(EventName.bigModelFailed,))
      assert self.mads.state_machine.state == State.softDisabling
    assert self._step(closed_brake_cs, extra_events=(EventName.bigModelFailed,)) == "LON_AND_LAT"
    assert self.mads.state_machine.state == State.paused
    for _ in range(20):
      assert self._step(closed_brake_cs, extra_events=(EventName.bigModelFailed,)) == "LON_AND_LAT"
      assert self.mads.state_machine.state == State.paused
      assert not self.sd.events_sp.has(EventNameSP.silentLkasEnable)
    assert self._step(release_cs, extra_events=(EventName.bigModelFailed,)) == "LON_AND_LAT"
    assert self.sd.enabled and self.sd.active and self.mads.enabled and self.mads.active
    assert self.mads.state_machine.state == State.softDisabling
    assert self.sd.state_machine.soft_disable_timer == int(SOFT_DISABLE_TIME / DT_CTRL)
    # selfdrived transitions preEnabled->enabled on frame t, then enabled->softDisabling on frame t+1 (resetting timer to 300),
    # so 300 more frames keep both in softDisabling and frame t+301 drops both to ARMED together.
    for _ in range(int(SOFT_DISABLE_TIME / DT_CTRL)):
      self._step(release_cs, extra_events=(EventName.bigModelFailed,))
      assert self.mads.state_machine.state == State.softDisabling
    assert self._step(release_cs, extra_events=(EventName.bigModelFailed,)) == "ARMED"
    assert not self.sd.enabled and not self.mads.enabled

    # Pressing Cancel while paused in preEnabled and on exact soft_disable_timer expiry both chime disengage.
    for cancel_on_expiry in (False, True):
      with self.subTest(cancel_on_expiry=cancel_on_expiry):
        self._reset()
        self.CP.pcmCruise = False
        self.car_events = CarEvents(self.CP)
        self.mads.steering_mode_on_brake = MadsSteeringModeOnBrake.REMAIN_ACTIVE
        self._enter_armed()
        self._step(_make_cs(cruise_available=True, cruise_enabled=False, brake_pressed=True, standstill=True, v_ego=0.0))
        assert self._step(enable_cs) == "LON_AND_LAT"
        self._step(sd_cs)
        steps_before = int(SOFT_DISABLE_TIME / DT_CTRL) - 1 if cancel_on_expiry else int(SOFT_DISABLE_TIME / DT_CTRL) + 250
        for _ in range(steps_before):
          self._step(sd_cs)
        cancel_cs = _make_cs(
          cruise_available=True, cruise_enabled=False, brake_pressed=True, standstill=True, v_ego=0.0,
          door_open=True, button_events=[_btn(ButtonType.cancel, True)],
        )
        assert self._step(cancel_cs) == "ARMED"
        assert self.mads.state_machine.state == State.disabled
        assert self.sd.events_sp.has(EventNameSP.lkasDisable)
        assert self.am.alerts["lkasDisable/userDisable"].alert.audible_alert == AudibleAlert.disengage
        assert self.am.alerts["lkasDisable/userDisable"].start_frame == self.frame
        if not cancel_on_expiry:
          assert self.am.current_alert.audible_alert == AudibleAlert.disengage

    # wrongCruiseMode ET.NO_ENTRY keeps State.paused paused instead of silently unpausing.
    self._reset()
    self._enter_lat_only()
    self._step(_make_cs(cruise_available=True, cruise_enabled=False, v_ego=0.0, standstill=True, gear_shifter=GearShifter.reverse))
    assert self.mads.state_machine.state == State.paused
    self._step(
      _make_cs(cruise_available=True, cruise_enabled=False, v_ego=0.0, standstill=True, gear_shifter=GearShifter.drive),
      extra_events=(EventName.wrongCruiseMode,),
    )
    assert self.mads.state_machine.state == State.paused
    assert not self.sd.events.has(EventName.wrongCruiseMode)

  def test_remain_active_rolling_reverse_to_drive_feathering_brake_unpauses(self):
    self._enter_lat_only()
    self._step(_make_cs(cruise_available=True, cruise_enabled=False, v_ego=1.0, standstill=False, gear_shifter=GearShifter.reverse))
    assert self.mads.state_machine.state == State.paused
    assert self.mads.enabled and not self.mads.active

    # Shifting R -> D while creeping and feathering brake emits pedalPressed (ET.NO_ENTRY) every frame;
    # stripping pedalPressed before should_silent_lkas_enable lets RAV4 REMAIN_ACTIVE unpause immediately.
    self._step(_make_cs(cruise_available=True, cruise_enabled=False, v_ego=1.0, standstill=False, gear_shifter=GearShifter.drive, brake_pressed=True))
    assert self.mads.state_machine.state == State.enabled
    assert self.mads.enabled and self.mads.active

    # Also verify duplicate same-frame buttonCancel events are completely stripped.
    self.sd.events.add(EventName.buttonCancel)
    self.sd.events.add(EventName.buttonCancel)
    self.mads.update_events(_make_cs(cruise_available=True, cruise_enabled=False, v_ego=1.0, standstill=False))
    assert not self.sd.events.has(EventName.buttonCancel)

    # Also verify live read of selfdrive.disengage_on_accelerator.
    self.mads.disengage_on_accelerator = False
    self.sd.disengage_on_accelerator = True
    self.sd.CS_prev = _make_cs(cruise_available=True, cruise_enabled=False, gas_pressed=False)
    self.sd.events.add(EventName.pedalPressed)
    assert self.mads.pedal_pressed_non_gas_pressed(_make_cs(cruise_available=True, cruise_enabled=False, gas_pressed=True)) is False

  def test_lat_only_overriding_promotes_to_lon_and_lat_without_double_chime(self):
    self._enter_lat_only()
    for _ in range(25):
      assert self._step(_make_cs(cruise_available=True, cruise_enabled=False, steering_pressed=True)) == "LAT_ONLY"
    assert self.mads.state_machine.state == State.overriding
    assert self.am.current_alert.audible_alert == AudibleAlert.none

    assert self._step(_make_cs(cruise_available=True, cruise_enabled=True, steering_pressed=True)) == "LON_AND_LAT"
    assert self.mads.state_machine.state == State.overriding
    assert self.am.current_alert.alert_type == "pcmEnable/enable"
    assert self.am.current_alert.audible_alert == AudibleAlert.engage

    for _ in range(25):
      assert self._step(_make_cs(cruise_available=True, cruise_enabled=True, steering_pressed=True)) == "LON_AND_LAT"
    assert self.am.current_alert.audible_alert == AudibleAlert.none

    # Releasing steering wheel transitions overriding -> enabled without a second chime.
    assert self._step(_make_cs(cruise_available=True, cruise_enabled=True, steering_pressed=False)) == "LON_AND_LAT"
    assert self.mads.state_machine.state == State.enabled
    assert self.am.current_alert.audible_alert == AudibleAlert.none

  def test_rejected_promotion_no_entry_in_enabled_and_paused(self):
    # State.enabled (LAT_ONLY) with brake pressed while moving.
    self._enter_lat_only()
    for _ in range(25):
      self._step(_make_cs(cruise_available=True, cruise_enabled=False))
    assert self._step(_make_cs(cruise_available=True, cruise_enabled=True, brake_pressed=True, standstill=False, v_ego=10.0)) == "LAT_ONLY"
    assert not self.sd.events.has(EventName.pcmEnable)
    assert self.mads.state_machine.state == State.enabled
    assert ET.NO_ENTRY in self.sd.state_machine.current_alert_types
    assert self.am.current_alert.audible_alert == AudibleAlert.refuse

    # State.paused (doorOpen at standstill) with ET.NO_ENTRY event.
    self._reset()
    self._enter_lat_only()
    self._step(_make_cs(cruise_available=True, cruise_enabled=False, standstill=True, v_ego=0.0, door_open=True))
    assert self.mads.state_machine.state == State.paused
    for _ in range(25):
      self._step(_make_cs(cruise_available=True, cruise_enabled=False, standstill=True, v_ego=0.0, door_open=True))
    assert self.am.current_alert.audible_alert == AudibleAlert.none
    assert self._step(
      _make_cs(cruise_available=True, cruise_enabled=True, standstill=True, v_ego=0.0, door_open=True),
      extra_events=(EventName.selfdriveInitializing,),
    ) == "LAT_ONLY"
    assert not self.sd.events.has(EventName.pcmEnable)
    assert self.mads.state_machine.state == State.paused
    assert ET.NO_ENTRY in self.sd.state_machine.current_alert_types
    assert self.am.current_alert.audible_alert == AudibleAlert.refuse

  def test_unified_engagement_mode_false_matrix(self):
    self.mads.unified_engagement_mode = False
    # From ARMED (mads.enabled=False): pcmEnable is stripped and MADS does not auto-engage.
    self._enter_armed()
    cs = _make_cs(cruise_available=True, cruise_enabled=True)
    self.sd.events.clear()
    self.sd.events_sp.clear()
    self.sd.events.add_from_msg(self.car_events.update(cs, self.sd.CS_prev, structs.CarControl()).to_msg())
    self.sd.enabled, self.sd.active = self.sd.state_machine.update(self.sd.events)
    self.mads.update(cs)
    self.sd.CS_prev = cs
    assert not self.sd.events.has(EventName.pcmEnable)
    assert self.sd.enabled and not self.mads.enabled

    # From LAT_ONLY (mads.enabled=True): pcmEnable is preserved and engage chime plays.
    self._reset()
    self.mads.unified_engagement_mode = False
    self._enter_lat_only()
    for _ in range(25):
      assert self._step(_make_cs(cruise_available=True, cruise_enabled=False)) == "LAT_ONLY"
    assert self.am.current_alert.audible_alert == AudibleAlert.none
    assert self._step(_make_cs(cruise_available=True, cruise_enabled=True)) == "LON_AND_LAT"
    assert self.sd.events.events.count(EventName.pcmEnable) == 1
    assert self.am.current_alert.alert_type == "pcmEnable/enable"
    assert self.am.current_alert.audible_alert == AudibleAlert.engage


