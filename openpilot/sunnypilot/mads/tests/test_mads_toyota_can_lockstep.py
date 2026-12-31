"""Cross-layer lockstep integration tests:
raw Bus 0 + Bus 2 CAN -> compiled libsafety + ToyotaCarInterface -> CarEvents ->
SelfdriveStateMachine -> ModularAssistiveDrivingSystem -> AlertManager.
"""

from opendbc.can import CANPacker
from opendbc.car import structs
from opendbc.car.can_definitions import CanData
from opendbc.car.toyota.interface import CarInterface as ToyotaCarInterface
from opendbc.car.toyota.values import CAR
from opendbc.safety.tests.libsafety import libsafety_py
from openpilot.cereal import custom, log
from openpilot.selfdrive.car.car_events import CarEvents
from openpilot.selfdrive.selfdrived.alertmanager import AlertManager
from openpilot.selfdrive.selfdrived.events import ET, Events
from openpilot.selfdrive.selfdrived.state import StateMachine as SelfdriveStateMachine
from openpilot.sunnypilot.mads.helpers import MadsSteeringModeOnBrake
from openpilot.sunnypilot.mads.mads import ModularAssistiveDrivingSystem
from openpilot.sunnypilot.selfdrive.selfdrived.events import EVENTS_SP, EventsSP
from openpilot.common.test import OpenpilotTestCase

State = custom.ModularAssistiveDrivingSystem.ModularAssistiveDrivingSystemState
AudibleAlert = log.SelfdriveState.AudibleAlert
ButtonType = structs.CarState.ButtonEvent.Type
GearShifter = structs.CarState.GearShifter
SafetyModel = structs.CarParams.SafetyModel
ORIG_LKAS_ENABLE_EVENT = EVENTS_SP[custom.OnroadEventSP.EventName.lkasEnable]

# Toyota GEAR_PACKET (0x3BC) enum values from _toyota_2017.dbc
GEAR_DRIVE = 0
GEAR_REVERSE = 16
GEAR_PARK = 32


class LockstepToyotaRig:
  """Runs compiled libsafety and ToyotaCarInterface/MADS/AlertManager in lockstep."""

  def __init__(self, mocker, boot_lda_sa_toggle: int = 1, boot_lkas_status: int = 1):
    self.packer = CANPacker("toyota_nodsu_pt_generated")
    self.CP = ToyotaCarInterface.get_non_essential_params(CAR.TOYOTA_RAV4_TSS2_2023.value)
    self.CP_SP = ToyotaCarInterface.get_non_essential_params_sp(self.CP, CAR.TOYOTA_RAV4_TSS2_2023.value)
    self.CP.openpilotLongitudinalControl = False
    self.CI = ToyotaCarInterface(self.CP, self.CP_SP)

    self.safety = libsafety_py.libsafety
    self.safety.set_current_safety_param_sp(self.CP_SP.safetyParam)
    self.safety.set_safety_hooks(self.CP.safetyConfigs[0].safetyModel.raw, self.CP.safetyConfigs[0].safetyParam)
    self.safety.init_tests()
    self.safety.set_mads_params(True, False, False)

    self.sd = mocker.MagicMock()
    self.sd.CP = self.CP
    self.sd.CP_SP = self.CP_SP
    self.sd.params = mocker.MagicMock()
    self.sd.params.get_bool = mocker.MagicMock(side_effect=lambda k: {
      "Mads": True,
      "MadsMainCruiseAllowed": False,
      "MadsUnifiedEngagementMode": True,
      "DisengageOnAccelerator": False,
    }.get(k, False))
    self.sd.params.get = mocker.MagicMock(return_value=MadsSteeringModeOnBrake.REMAIN_ACTIVE)
    self.sd.events = Events()
    self.sd.events_sp = EventsSP()
    self.sd.enabled = False
    self.sd.active = False
    self.sd.enabled_prev = False
    self.sd.disengage_on_accelerator = False
    self.sd.initialized = True
    self.sd.CS_prev = structs.CarState()
    self.sd.state_machine = SelfdriveStateMachine()

    panda_state = mocker.MagicMock()
    panda_state.controlsAllowedLateral = False
    panda_state.safetyModel = SafetyModel.toyota
    self.sd.sm = {"pandaStates": [panda_state]}

    self.car_events = CarEvents(self.CP)
    self.mads = ModularAssistiveDrivingSystem(self.sd)
    self.am = AlertManager()
    self.frame = 0
    self.t_ns = 1_000_000_000

    # Vehicle state broadcast on every tick
    self.main_on = 0
    self.cruise_active = 0
    self.brake_pressed = 0
    self.gas_pressed = 0
    self.cancel_btn = 0
    self.speed_kph = 50.0
    self.gear = GEAR_DRIVE
    self.steer_angle = 0.1
    self.lda_sa_toggle = boot_lda_sa_toggle
    self.lkas_status = boot_lkas_status
    self.lda_on_message = 0
    self.barriers = 0
    self.last_lta_button_events = 0
    self.last_mads_button_press = 0
    self.blocked_active_lta_tx = 0

    # LKAS_HUD is registered upfront in cam_messages so frame 1 seeds both Panda and Python.
    # Frame 1 registers lazy Bus 0 VLDict messages; from frame 2 onward cs.canValid is enforced.
    self.step(send_0x412=True, check_can_valid=False)
    self.step(send_0x412=False, check_can_valid=False)

  def _pack(self, name: str, bus: int, values: dict) -> tuple[CanData, libsafety_py.CANPacket]:
    addr, dat, bus = self.packer.make_can_msg(name, bus, values)
    return CanData(addr, dat, bus), libsafety_py.make_CANPacket(addr, bus, dat)

  def _build_tick_msgs(self, send_0x412: bool) -> list[tuple[CanData, libsafety_py.CANPacket]]:
    msgs = [
      self._pack("WHEEL_SPEEDS", 0, {f"WHEEL_SPEED_{w}": self.speed_kph for w in ("FL", "FR", "RL", "RR")}),
      self._pack("BRAKE_MODULE", 0, {"BRAKE_PRESSED": self.brake_pressed}),
      self._pack("STEER_TORQUE_SENSOR", 0, {
        "STEER_ANGLE": self.steer_angle,
        "STEER_ANGLE_INITIALIZING": 0,
        "STEER_TORQUE_DRIVER": 0,
        "STEER_TORQUE_EPS": 0,
      }),
      self._pack("STEER_ANGLE_SENSOR", 0, {"STEER_ANGLE": self.steer_angle, "STEER_FRACTION": 0.0, "STEER_RATE": 0.0}),
      self._pack("EPS_STATUS", 0, {"LKA_STATE": 1, "LTA_STATE": 1}),
      self._pack("PCM_CRUISE_2", 0, {"MAIN_ON": self.main_on, "SET_SPEED": 80 if self.main_on else 0, "ACC_FAULTED": 0, "LOW_SPEED_LOCKOUT": 0}),
      self._pack("PCM_CRUISE", 0, {"CRUISE_ACTIVE": self.cruise_active, "GAS_RELEASED": 0 if self.gas_pressed else 1, "CRUISE_STATE": 0}),
      self._pack("PCM_CRUISE_SM", 0, {"UI_SET_SPEED": 50 if self.main_on else 0, "TEMP_ACC_FAULTED": 0}),
      self._pack("GEAR_PACKET", 0, {"GEAR": self.gear}),
      self._pack("BODY_CONTROL_STATE", 0, {
        "DOOR_OPEN_FL": 0, "DOOR_OPEN_FR": 0, "DOOR_OPEN_RL": 0, "DOOR_OPEN_RR": 0,
        "SEATBELT_DRIVER_UNLATCHED": 0, "PARKING_BRAKE": 0,
      }),
      self._pack("BODY_CONTROL_STATE_2", 0, {"UNITS": 0}),
      self._pack("ESP_CONTROL", 0, {"BRAKE_HOLD_ACTIVE": 0, "TC_DISABLED": 0}),
      self._pack("BLINKERS_STATE", 0, {"TURN_SIGNALS": 0}),
      self._pack("VSC1S07", 0, {"GVC": 0.0}),
      self._pack("LIGHT_STALK", 0, {"AUTO_HIGH_BEAM": 0}),
      self._pack("CLUTCH", 0, {"CANCEL_BTN": self.cancel_btn}),
      self._pack("ACC_CONTROL", 0, {"ACC_TYPE": 1, "DISTANCE": 0}),
      self._pack("PCS_HUD", 0, {"FCW": 0}),
      self._pack("PRE_COLLISION", 0, {"PRECOLLISION_ACTIVE": 0, "FORCE": 0}),
      self._pack("RSA1", 2, {}),
      self._pack("RSA2", 2, {}),
    ]
    if send_0x412:
      msgs.append(self._pack("LKAS_HUD", 2, {
        "LKAS_STATUS": self.lkas_status,
        "LDA_ON_MESSAGE": self.lda_on_message,
        "LDA_SA_TOGGLE": self.lda_sa_toggle,
        "BARRIERS": self.barriers,
      }))
    return msgs

  def _tx_active_lta_allowed(self) -> bool:
    _, pkt = self._pack("STEERING_LTA", 0, {
      "STEER_REQUEST": 1,
      "STEER_REQUEST_2": 1,
      "STEER_ANGLE_CMD": self.steer_angle,
      "TORQUE_WIND_DOWN": 100,
    })
    return bool(self.safety.safety_tx_hook(pkt))

  def step(self, send_0x412: bool = False, check_can_valid: bool = True) -> tuple[str, structs.CarState]:
    self.t_ns += 10_000_000
    self.frame += 1
    msgs = self._build_tick_msgs(send_0x412)

    for _, pkt in msgs:
      self.safety.safety_rx_hook(pkt)
    self.last_mads_button_press = self.safety.get_mads_button_press()

    can_data = [cd for cd, _ in msgs]
    cs, _ = self.CI.update([(self.t_ns, can_data)])
    if check_can_valid:
      assert cs.canValid and not cs.canTimeout, f"CAN invalid on frame {self.frame}: canValid={cs.canValid}, canTimeout={cs.canTimeout}"
    self.last_lta_button_events = sum(1 for be in cs.buttonEvents if be.type == ButtonType.lkas and be.pressed)

    self.sd.sm["pandaStates"][0].controlsAllowedLateral = bool(self.safety.get_controls_allowed_lateral())
    self.sd.events.clear()
    self.sd.events_sp.clear()
    self.sd.events.add_from_msg(self.car_events.update(cs, self.sd.CS_prev, structs.CarControl()).to_msg())
    if (cs.gasPressed and not self.sd.CS_prev.gasPressed and self.sd.disengage_on_accelerator) or \
       (cs.brakePressed and (not self.sd.CS_prev.brakePressed or not cs.standstill)) or \
       (cs.regenBraking and (not self.sd.CS_prev.regenBraking or not cs.standstill)):
      self.sd.events.add(log.OnroadEvent.EventName.pedalPressed)

    self.sd.enabled, self.sd.active = self.sd.state_machine.update(self.sd.events)
    self.mads.update(cs)
    self.safety.safety_heartbeat_mads(bool(self.mads.enabled))
    self.sd.sm["pandaStates"][0].controlsAllowedLateral = bool(self.safety.get_controls_allowed_lateral())

    clear_event_types = set()
    if ET.WARNING not in self.sd.state_machine.current_alert_types:
      clear_event_types.add(ET.WARNING)
    if self.sd.enabled or (ET.NO_ENTRY not in (c := self.sd.state_machine.current_alert_types) and (ET.ENABLE in c or ET.USER_DISABLE in c)):
      clear_event_types.add(ET.NO_ENTRY)
    callback_args = [self.CP, cs, self.sd.sm, False, self.sd.state_machine.soft_disable_timer, None]
    alerts = self.sd.events.create_alerts(self.sd.state_machine.current_alert_types, callback_args)
    alerts_sp = self.sd.events_sp.create_alerts(self.sd.state_machine.current_alert_types, callback_args)
    self.am.add_many(self.frame, alerts + alerts_sp)
    self.am.process_alerts(self.frame, clear_event_types)

    tx_allowed = self._tx_active_lta_allowed()
    expected_tx = bool(self.mads.active or self.sd.active)
    if expected_tx and not tx_allowed:
      self.blocked_active_lta_tx += 1
    if not self.panda_lat and not self.panda_lon:
      assert not tx_allowed, f"Unexpected 0x191 TX allowed while Panda disabled on frame {self.frame}"

    self.sd.CS_prev = cs
    assert not (self.sd.enabled and not self.mads.enabled)
    assert not (self.sd.active and not self.mads.active)
    return self.context(cs), cs

  def press_lta(self, lkas_status: int | None = None, lda_on_message: int | None = None, barriers: int | None = None) -> tuple[str, structs.CarState]:
    self.lda_sa_toggle = 2 if self.lda_sa_toggle == 1 else 1
    if lkas_status is not None:
      self.lkas_status = lkas_status
    if lda_on_message is not None:
      self.lda_on_message = lda_on_message
    if barriers is not None:
      self.barriers = barriers
    return self.step(send_0x412=True)

  def settle(self, n: int = 25):
    for _ in range(n):
      self.step(send_0x412=False)

  def context(self, cs: structs.CarState) -> str:
    if not cs.cruiseState.available:
      return "OFF"
    if self.sd.enabled and self.mads.enabled:
      return "LON_AND_LAT"
    if not self.sd.enabled and self.mads.enabled:
      return "LAT_ONLY"
    return "ARMED"

  def revoke_armed_heartbeat(self):
    # In REMAIN_ACTIVE, Panda latches controls_allowed_lateral on Main Cruise ON / Brake exit
    # until 3 consecutive 1 Hz heartbeat mismatches revoke it (main.c:210, mads.h:127-135).
    assert not self.mads.enabled
    self.safety.safety_heartbeat_mads(bool(self.mads.enabled))
    for _ in range(3):
      self.safety.mads_heartbeat_check()

  @property
  def panda_lat(self) -> bool:
    return bool(self.safety.get_controls_allowed_lateral())

  @property
  def panda_lon(self) -> bool:
    return bool(self.safety.get_controls_allowed())


class TestMADSToyotaCANLockstep(OpenpilotTestCase):
  def setup_method(self):
    self._mocker = self._fixture("mocker")
    prev = EVENTS_SP[custom.OnroadEventSP.EventName.lkasEnable]
    EVENTS_SP[custom.OnroadEventSP.EventName.lkasEnable] = ORIG_LKAS_ENABLE_EVENT
    self.addCleanup(EVENTS_SP.__setitem__, custom.OnroadEventSP.EventName.lkasEnable, prev)

  def test_nvram_boot_states_and_invalid_init_zero_triggers(self):
    for boot_val, next_val in ((1, 1), (2, 2), (0, 1), (3, 2)):
      with self.subTest(boot_val=boot_val, next_val=next_val):
        rig = LockstepToyotaRig(self._mocker, boot_lda_sa_toggle=boot_val, boot_lkas_status=1)
        rig.main_on = 1
        ctx, _ = rig.step(send_0x412=False)
        assert ctx == "ARMED"
        assert rig.last_lta_button_events == 0
        assert rig.last_mads_button_press == 0
        rig.revoke_armed_heartbeat()
        assert not rig.panda_lat and not rig.panda_lon

        rig.lda_sa_toggle = next_val
        ctx, _ = rig.step(send_0x412=True)
        assert ctx == "ARMED"
        assert rig.last_lta_button_events == 0
        assert rig.last_mads_button_press == 0
        assert not rig.panda_lat and not rig.panda_lon

  def test_lon_and_lat_lane_lock_brake_and_cancel_no_bounceback(self):
    for origin in ("armed", "lat_only"):
      for exit_mode in ("brake", "cancel_btn", "cancel_pcm_only"):
        with self.subTest(origin=origin, exit_mode=exit_mode):
          rig = LockstepToyotaRig(self._mocker, boot_lda_sa_toggle=1, boot_lkas_status=1)
          rig.main_on = 1
          assert rig.step()[0] == "ARMED"
          rig.revoke_armed_heartbeat()
          assert not rig.panda_lat
          if origin == "lat_only":
            assert rig.press_lta(lkas_status=0, lda_on_message=0)[0] == "LAT_ONLY"
            assert rig.last_lta_button_events == 1 and rig.last_mads_button_press == 1
            rig.settle(25)

          rig.cruise_active = 1
          assert rig.step()[0] == "LON_AND_LAT"
          assert rig.panda_lat and rig.panda_lon
          rig.lkas_status = 2
          rig.barriers = 1
          assert rig.step(send_0x412=True)[0] == "LON_AND_LAT"
          assert rig.last_lta_button_events == 0 and rig.last_mads_button_press == 0
          rig.settle(25)

          rig.cruise_active = 0
          if exit_mode == "brake":
            rig.brake_pressed = 1
          elif exit_mode == "cancel_btn":
            rig.cancel_btn = 1
          assert rig.step()[0] == "ARMED"
          assert not rig.panda_lon
          rig.revoke_armed_heartbeat()
          assert not rig.panda_lat
          rig.brake_pressed = 0
          rig.cancel_btn = 0
          rig.settle(20)  # +200 ms before camera drops LKAS_STATUS 2 -> 1

          rig.lkas_status = 1
          rig.barriers = 0
          ctx, _ = rig.step(send_0x412=True)
          assert ctx == "ARMED"
          assert rig.last_lta_button_events == 0
          assert rig.last_mads_button_press == 0
          assert not rig.panda_lat and not rig.panda_lon
          assert not rig._tx_active_lta_allowed()
          assert rig.blocked_active_lta_tx == 0

  def test_active_drcc_lane_loss_dip_and_mid_dip_disengage(self):
    rig = LockstepToyotaRig(self._mocker, boot_lda_sa_toggle=1, boot_lkas_status=2)
    rig.main_on = 1
    rig.cruise_active = 1
    assert rig.step()[0] == "LON_AND_LAT"
    rig.barriers = 1
    assert rig.step(send_0x412=True)[0] == "LON_AND_LAT"

    # Active DRCC lane-loss dip: 2 -> 0 -> (500 ms) -> 1
    rig.lkas_status = 0
    rig.barriers = 0
    assert rig.step(send_0x412=True)[0] == "LON_AND_LAT"
    assert rig.last_lta_button_events == 0 and rig.last_mads_button_press == 0
    rig.settle(50)
    rig.lkas_status = 1
    assert rig.step(send_0x412=True)[0] == "LON_AND_LAT"
    assert rig.last_lta_button_events == 0 and rig.last_mads_button_press == 0

    # Disengage mid-dip at LKAS_STATUS == 0, then recover 0 -> 1 -> stays ARMED
    rig.lkas_status = 0
    assert rig.step(send_0x412=True)[0] == "LON_AND_LAT"
    rig.cruise_active = 0
    rig.brake_pressed = 1
    assert rig.step()[0] == "ARMED"
    rig.revoke_armed_heartbeat()
    rig.brake_pressed = 0
    rig.settle(20)
    rig.lkas_status = 1
    assert rig.step(send_0x412=True)[0] == "ARMED"
    assert rig.last_lta_button_events == 0 and rig.last_mads_button_press == 0
    assert not rig.panda_lat and not rig.panda_lon
    assert rig.blocked_active_lta_tx == 0

  def test_split_180ms_lta_button_burst_single_press_zero_blocked_tx(self):
    rig = LockstepToyotaRig(self._mocker, boot_lda_sa_toggle=2, boot_lkas_status=0)
    rig.main_on = 1
    assert rig.step()[0] == "ARMED"
    rig.revoke_armed_heartbeat()
    assert not rig.panda_lat

    # Frame 1: LDA_SA_TOGGLE flips 2 -> 1 while LKAS_STATUS/LDA_ON_MESSAGE stay 0
    ctx, _ = rig.press_lta(lkas_status=0, lda_on_message=0)
    assert ctx == "LAT_ONLY"
    assert rig.last_lta_button_events == 1 and rig.last_mads_button_press == 1
    assert rig.panda_lat and not rig.panda_lon
    assert rig._tx_active_lta_allowed()

    # Hold 180 ms (18 ticks) checking 0 blocked 0x191 frames
    for _ in range(18):
      assert rig.step()[0] == "LAT_ONLY"
      assert rig._tx_active_lta_allowed()

    # Frame 2 (+180 ms): LKAS_STATUS and LDA_ON_MESSAGE catch up while LDA_SA_TOGGLE stays 1
    rig.lkas_status = 1
    rig.lda_on_message = 1
    ctx, _ = rig.step(send_0x412=True)
    assert ctx == "LAT_ONLY"
    assert rig.last_lta_button_events == 0 and rig.last_mads_button_press == 0
    assert rig.panda_lat and not rig.panda_lon
    assert rig.blocked_active_lta_tx == 0

  def test_full_4_context_ux_contract(self):
    # (OFF -> ARMED -> OFF, OFF ignores LTA/SET/Cancel, ARMED NO_ENTRY in Park,
    #  ARMED -> LAT_ONLY -> LTA ignored -> Brake stays LAT_ONLY -> Paused silent pause/resume ->
    #  Paused ignores LTA, Cancel/Main OFF disengage chime -> rapid <1s Cancel -> LTA ->
    #  LAT_ONLY -> LON_AND_LAT engage chime -> LON_AND_LAT ignores LTA ->
    #  LON_AND_LAT Brake/Cancel -> ARMED disengage chime)
    rig = LockstepToyotaRig(self._mocker, boot_lda_sa_toggle=1, boot_lkas_status=0)
    assert rig.context(rig.sd.CS_prev) == "OFF"
    assert not rig.panda_lat and not rig.panda_lon

    # OFF ignores LTA and Cancel immediately in both Python and Panda (acc_main_on interlock).
    assert rig.press_lta()[0] == "OFF"
    assert not rig.mads.enabled and not rig.panda_lon and not rig.panda_lat
    assert rig.last_mads_button_press == 0
    assert rig.am.current_alert.audible_alert == AudibleAlert.none
    rig.cancel_btn = 1
    assert rig.step()[0] == "OFF"
    assert not rig.panda_lat and not rig.panda_lon
    rig.cancel_btn = 0

    # OFF -> ARMED (after 3 s heartbeat check, Panda revokes lateral; idle 0x412 at post-OFF toggle emits no phantom press)
    rig.main_on = 1
    assert rig.step()[0] == "ARMED"
    rig.revoke_armed_heartbeat()
    assert not rig.panda_lat and not rig.panda_lon
    assert rig.step(send_0x412=True)[0] == "ARMED"
    assert rig.last_lta_button_events == 0 and rig.last_mads_button_press == 0
    assert not rig.panda_lat and not rig.panda_lon
    assert rig.am.current_alert.audible_alert == AudibleAlert.none

    # ARMED + Park + LTA -> NO_ENTRY refusal, stays ARMED (not paused)
    rig.speed_kph = 0.0
    rig.gear = GEAR_PARK
    assert rig.step()[0] == "ARMED"
    assert rig.press_lta()[0] == "ARMED"
    assert rig.mads.state_machine.state == State.disabled
    assert rig.am.current_alert.audible_alert == AudibleAlert.refuse
    rig.revoke_armed_heartbeat()
    rig.settle(25)
    rig.gear = GEAR_DRIVE
    rig.speed_kph = 40.0
    rig.step()

    # ARMED -> LAT_ONLY via LTA (engage chime)
    assert rig.press_lta()[0] == "LAT_ONLY"
    assert rig.panda_lat and not rig.panda_lon
    assert rig.am.current_alert.alert_type == "lkasEnable/enable"
    assert rig.am.current_alert.audible_alert == AudibleAlert.engage
    rig.settle(25)
    assert rig.am.current_alert.audible_alert == AudibleAlert.none

    # LAT_ONLY ignores LTA (engage-only)
    assert rig.press_lta()[0] == "LAT_ONLY"
    assert rig.panda_lat and not rig.panda_lon
    assert rig.am.current_alert.audible_alert == AudibleAlert.none

    # LAT_ONLY + Brake -> stays LAT_ONLY
    rig.brake_pressed = 1
    assert rig.step()[0] == "LAT_ONLY"
    assert rig.panda_lat and not rig.panda_lon
    assert rig.am.current_alert.audible_alert == AudibleAlert.none
    rig.brake_pressed = 0

    # LAT_ONLY -> State.paused (Reverse at standstill) silent -> resume silent
    rig.speed_kph = 0.0
    rig.gear = GEAR_REVERSE
    assert rig.step()[0] == "LAT_ONLY"
    assert rig.mads.state_machine.state == State.paused
    assert rig.am.current_alert.audible_alert == AudibleAlert.none
    rig.gear = GEAR_DRIVE
    assert rig.step()[0] == "LAT_ONLY"
    assert rig.mads.state_machine.state == State.enabled
    assert rig.am.current_alert.audible_alert == AudibleAlert.none
    rig.speed_kph = 40.0
    rig.settle(25)

    # Paused ignores LTA; explicit exits (Cancel, Main Cruise OFF) -> AudibleAlert.disengage
    for exit_kind in ("cancel", "main_off"):
      with self.subTest(paused_exit=exit_kind):
        rig.speed_kph = 0.0
        rig.gear = GEAR_PARK
        rig.step()
        assert rig.mads.state_machine.state == State.paused
        assert rig.press_lta()[0] == "LAT_ONLY"
        assert rig.mads.state_machine.state == State.paused
        assert rig.am.current_alert.audible_alert == AudibleAlert.none
        if exit_kind == "cancel":
          rig.cancel_btn = 1
          assert rig.step()[0] == "ARMED"
          rig.cancel_btn = 0
        else:
          rig.main_on = 0
          assert rig.step()[0] == "OFF"
          assert not rig.panda_lat and not rig.panda_lon
        assert rig.mads.state_machine.state == State.disabled
        assert rig.am.current_alert.audible_alert == AudibleAlert.disengage
        rig.settle(25)
        rig.gear = GEAR_DRIVE
        rig.speed_kph = 40.0
        rig.main_on = 1
        rig.step()
        rig.revoke_armed_heartbeat()
        rig.press_lta()
        rig.settle(25)
        assert rig.am.current_alert.audible_alert == AudibleAlert.none

    # LAT_ONLY -> Cancel -> ARMED -> rapid < 1 s LTA re-engage -> Cancel -> ARMED
    rig.cancel_btn = 1
    assert rig.step()[0] == "ARMED"
    assert rig.am.current_alert.audible_alert == AudibleAlert.disengage
    rig.cancel_btn = 0
    rig.settle(4)  # +40 ms (< 1 s, before Panda heartbeat revocation)
    assert rig.press_lta()[0] == "LAT_ONLY"
    assert rig.panda_lat and not rig.panda_lon
    assert rig.am.current_alert.alert_type == "lkasEnable/enable"
    assert rig.am.current_alert.audible_alert == AudibleAlert.engage
    assert rig._tx_active_lta_allowed()
    rig.settle(25)
    assert rig.am.current_alert.audible_alert == AudibleAlert.none

    rig.cancel_btn = 1
    assert rig.step()[0] == "ARMED"
    assert rig.am.current_alert.audible_alert == AudibleAlert.disengage
    rig.cancel_btn = 0
    rig.revoke_armed_heartbeat()
    rig.settle(25)

    # ARMED -> LON_AND_LAT (engage chime: pcmEnable/enable)
    rig.cruise_active = 1
    assert rig.step()[0] == "LON_AND_LAT"
    assert rig.panda_lat and rig.panda_lon
    assert rig.am.current_alert.alert_type == "pcmEnable/enable"
    assert rig.am.current_alert.audible_alert == AudibleAlert.engage
    rig.settle(25)
    assert rig.am.current_alert.audible_alert == AudibleAlert.none

    # LON_AND_LAT -> Brake -> ARMED (disengage chime)
    rig.cruise_active = 0
    rig.brake_pressed = 1
    assert rig.step()[0] == "ARMED"
    assert rig.am.current_alert.audible_alert == AudibleAlert.disengage
    rig.brake_pressed = 0
    rig.revoke_armed_heartbeat()
    rig.settle(25)

    # ARMED -> LAT_ONLY via LTA -> settle -> LON_AND_LAT (promotion engage chime: pcmEnable/enable)
    assert rig.press_lta()[0] == "LAT_ONLY"
    assert rig.panda_lat and not rig.panda_lon
    assert rig.am.current_alert.alert_type == "lkasEnable/enable"
    assert rig.am.current_alert.audible_alert == AudibleAlert.engage
    rig.settle(25)
    assert rig.am.current_alert.audible_alert == AudibleAlert.none

    rig.cruise_active = 1
    assert rig.step()[0] == "LON_AND_LAT"
    assert rig.panda_lat and rig.panda_lon
    assert rig.am.current_alert.alert_type == "pcmEnable/enable"
    assert rig.am.current_alert.audible_alert == AudibleAlert.engage
    rig.settle(25)
    assert rig.am.current_alert.audible_alert == AudibleAlert.none

    # LON_AND_LAT ignores LTA
    assert rig.press_lta()[0] == "LON_AND_LAT"
    assert rig.panda_lat and rig.panda_lon
    assert rig.am.current_alert.audible_alert == AudibleAlert.none

    # LON_AND_LAT -> Main Cruise OFF -> OFF (disengage chime)
    rig.main_on = 0
    rig.cruise_active = 0
    assert rig.step()[0] == "OFF"
    assert not rig.panda_lat and not rig.panda_lon
    assert rig.am.current_alert.audible_alert == AudibleAlert.disengage
    assert rig.blocked_active_lta_tx == 0
