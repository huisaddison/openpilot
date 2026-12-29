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
from openpilot.selfdrive.selfdrived.events import ET, NormalPermanentAlert, Events
from openpilot.selfdrive.selfdrived.state import StateMachine as SelfdriveStateMachine
from openpilot.sunnypilot.mads.helpers import MadsSteeringModeOnBrake
from openpilot.sunnypilot.mads.mads import ModularAssistiveDrivingSystem
from openpilot.sunnypilot.mads.state import StateMachine, SOFT_DISABLE_TIME
from openpilot.sunnypilot.selfdrive.selfdrived.events import EventsSP, EVENTS_SP
from openpilot.common.test import OpenpilotTestCase

State = custom.ModularAssistiveDrivingSystem.ModularAssistiveDrivingSystemState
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
    self.selfdrive = mocker.MagicMock()
    self.selfdrive.state_machine = mocker.MagicMock()
    self.selfdrive.events = Events()
    self.selfdrive.events_sp = EventsSP()


class TestMADSStateMachine(OpenpilotTestCase):
  def setup_method(self):
    mocker = self._fixture("mocker")
    self.mads = MockMADS(mocker)
    self.state_machine = StateMachine(self.mads)
    self.events = self.mads.selfdrive.events
    self.events_sp = self.mads.selfdrive.events_sp
    self.mads.selfdrive.state_machine.soft_disable_timer = int(SOFT_DISABLE_TIME / DT_CTRL)

  def clear_events(self):
    self.events.clear()
    self.events_sp.clear()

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
        self.events_sp.add(make_event([et, ET.USER_DISABLE]))
        for en in paused_events:
          self.events_sp.add(en)
          self.state_machine.state = state
          self.state_machine.update()
          final_state = State.paused if self.events_sp.has(en) and state != State.disabled else State.disabled
          assert self.state_machine.state == final_state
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

  def _step(self, cs):
    self.sd.events.clear()
    self.sd.events_sp.clear()

    cc = structs.CarControl()
    self.sd.events.add_from_msg(self.car_events.update(cs, self.sd.CS_prev, cc).to_msg())
    # Match selfdrived.py:296-299 pedalPressed condition.
    if (cs.gasPressed and not self.sd.CS_prev.gasPressed and self.sd.disengage_on_accelerator) or \
       (cs.brakePressed and (not self.sd.CS_prev.brakePressed or not cs.standstill)) or \
       (cs.regenBraking and (not self.sd.CS_prev.regenBraking or not cs.standstill)):
      self.sd.events.add(EventName.pedalPressed)

    self.sd.enabled, self.sd.active = self.sd.state_machine.update(self.sd.events)
    self.mads.update(cs)
    self.sd.CS_prev = cs

    # Invariant: no illegal LON_ONLY state (longitudinal enabled without MADS lateral enabled).
    assert not (self.sd.enabled and not self.mads.enabled)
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
    assert self._step(_make_cs(cruise_available=True, cruise_enabled=True)) == "LON_AND_LAT"
    # pcmEnable must be stripped after selfdrive state machine updates to prevent a duplicate chime.
    assert not self.sd.events.has(EventName.pcmEnable)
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

  def test_lat_only_lta_to_armed(self):
    self._enter_lat_only()
    ctx = self._step(_make_cs(cruise_available=True, cruise_enabled=False, button_events=[_btn(ButtonType.lkas, True), _btn(ButtonType.lkas, False)]))
    assert ctx == "ARMED"
    assert not self.mads.enabled and not self.mads.active

  def test_lat_only_cancel_to_armed_and_release_does_not_disable_next_lta(self):
    self._enter_lat_only()
    assert self._step(_make_cs(cruise_available=True, cruise_enabled=False, button_events=[_btn(ButtonType.cancel, True)])) == "ARMED"
    # Release edge paired with a quick LTA press must not immediately disable LAT_ONLY.
    ctx = self._step(_make_cs(cruise_available=True, cruise_enabled=False, button_events=[_btn(ButtonType.cancel, False), _btn(ButtonType.lkas, True)]))
    assert ctx == "LAT_ONLY"
    assert self.mads.enabled and self.mads.active

  def test_lat_only_promotes_to_lon_and_lat_without_duplicate_chime(self):
    self._enter_lon_and_lat_from_lat_only()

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

