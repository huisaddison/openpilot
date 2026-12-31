#!/usr/bin/env python3
from opendbc.testing import parameterized_class
import numpy as np
import random
import unittest
import itertools

from opendbc.car.toyota.values import ToyotaSafetyFlags
from opendbc.sunnypilot.car.toyota.values import ToyotaSafetyFlagsSP
from opendbc.car.structs import CarParams
from opendbc.safety.tests.libsafety import libsafety_py
import opendbc.safety.tests.common as common
from opendbc.safety.tests.common import CANPackerSafety
from opendbc.safety.tests.gas_interceptor_common import GasInterceptorSafetyTest

TOYOTA_COMMON_TX_MSGS = [[0x2E4, 0], [0x191, 0], [0x412, 0], [0x343, 0], [0x1D2, 0]]  # LKAS + LTA + ACC & PCM cancel cmds
TOYOTA_SECOC_TX_MSGS = [[0x131, 0], [0x183, 0]] + TOYOTA_COMMON_TX_MSGS
TOYOTA_COMMON_LONG_TX_MSGS = [[0x283, 0], [0x2E6, 0], [0x2E7, 0], [0x33E, 0], [0x344, 0], [0x365, 0], [0x366, 0], [0x4CB, 0],  # DSU bus 0
                              [0x128, 1], [0x141, 1], [0x160, 1], [0x161, 1], [0x470, 1],  # DSU bus 1
                              [0x411, 0],  # PCS_HUD
                              [0x750, 0]]  # radar diagnostic address
GAS_INTERCEPTOR_TX_MSGS = [[0x200, 0]]

UNSUPPORTED_DSU = [
  {"SAFETY_PARAM_SP": ToyotaSafetyFlagsSP.DEFAULT},
  {"SAFETY_PARAM_SP": ToyotaSafetyFlagsSP.UNSUPPORTED_DSU},
]
TORQUE_SP_PARAMS = UNSUPPORTED_DSU + [
  {"SAFETY_PARAM_SP": ToyotaSafetyFlagsSP.HAS_LTA_BUTTON},
]
LTA_BUTTON_SP_PARAMS = [
  {"SAFETY_PARAM_SP": ToyotaSafetyFlagsSP.DEFAULT},
  {"SAFETY_PARAM_SP": ToyotaSafetyFlagsSP.HAS_LTA_BUTTON},
]
class TestToyotaSafetyBase(common.CarSafetyTest, common.LongitudinalAccelSafetyTest):

  DBC = "toyota_nodsu_pt_generated"
  SAFETY_MODEL = CarParams.SafetyModel.toyota

  TX_MSGS = TOYOTA_COMMON_TX_MSGS + TOYOTA_COMMON_LONG_TX_MSGS
  RELAY_MALFUNCTION_ADDRS = {0: (0x2E4, 0x191, 0x412, 0x343)}
  FWD_BLACKLISTED_ADDRS = {2: [0x2E4, 0x412, 0x191, 0x343]}
  EPS_SCALE = 73
  ECU_DISABLED = True  # radar is knocked out with tester present for openpilot longitudinal

  RX_QUALITY_FLAGS = {
    "WHEEL_SPEEDS": {f"WHEEL_SPEED_{wheel}_FAULT": (0,) for wheel in ("FR", "FL", "RR", "RL")},
    "STEER_TORQUE_SENSOR": {"STEER_ANGLE_INITIALIZING": (0,)},
  }

  SAFETY_PARAM_SP: int = 0

  def setUp(self):
    self._safety_param_sp = self.SAFETY_PARAM_SP
    self._lda_sa_toggle = 1
    libsafety_py.libsafety.set_current_safety_param_sp(self.SAFETY_PARAM_SP)
    super().setUp()

  packer: CANPackerSafety
  safety: libsafety_py.LibSafety

  def _torque_meas_msg(self, torque: int, driver_torque: int | None = None):
    values = {"STEER_TORQUE_EPS": (torque / self.EPS_SCALE) * 100.}
    if driver_torque is not None:
      values["STEER_TORQUE_DRIVER"] = driver_torque
    return self.packer.make_can_msg_safety("STEER_TORQUE_SENSOR", 0, values)

  # Both torque and angle safety modes test with each other's steering commands
  def _torque_cmd_msg(self, torque, steer_req=1):
    values = {"STEER_TORQUE_CMD": torque, "STEER_REQUEST": steer_req}
    return self.packer.make_can_msg_safety("STEERING_LKA", 0, values)

  def _angle_meas_msg(self, angle: float, steer_angle_initializing: bool = False):
    # This creates a steering torque angle message. Not set on all platforms,
    # relative to init angle on some older TSS2 platforms. Only to be used with LTA
    values = {"STEER_ANGLE": angle, "STEER_ANGLE_INITIALIZING": int(steer_angle_initializing)}
    return self.packer.make_can_msg_safety("STEER_TORQUE_SENSOR", 0, values)

  def _angle_cmd_msg(self, angle: float, enabled: bool):
    return self._lta_msg(int(enabled), int(enabled), angle, torque_wind_down=100 if enabled else 0)

  def _lta_msg(self, req, req2, angle_cmd, torque_wind_down=100):
    values = {"STEER_REQUEST": req, "STEER_REQUEST_2": req2, "STEER_ANGLE_CMD": angle_cmd, "TORQUE_WIND_DOWN": torque_wind_down}
    return self.packer.make_can_msg_safety("STEERING_LTA", 0, values)

  def _accel_msg_343(self, accel, cancel_req=0):
    values = {"ACCEL_CMD": accel, "CANCEL_REQ": cancel_req}
    return self.packer.make_can_msg_safety("ACC_CONTROL", 0, values)

  def _accel_msg(self, accel, cancel_req=0):
    return self._accel_msg_343(accel, cancel_req)

  def _speed_msg(self, speed):
    values = {("WHEEL_SPEED_%s" % n): speed * 3.6 for n in ["FR", "FL", "RR", "RL"]}
    return self.packer.make_can_msg_safety("WHEEL_SPEEDS", 0, values)

  def _user_brake_msg(self, brake):
    values = {"BRAKE_PRESSED": brake}
    return self.packer.make_can_msg_safety("BRAKE_MODULE", 0, values)

  def _user_gas_msg(self, gas):
    cruise_active = self.safety.get_controls_allowed()
    values = {"GAS_RELEASED": not gas, "CRUISE_ACTIVE": cruise_active}
    return self.packer.make_can_msg_safety("PCM_CRUISE", 0, values)

  def _pcm_status_msg(self, enable):
    values = {"CRUISE_ACTIVE": enable}
    return self.packer.make_can_msg_safety("PCM_CRUISE", 0, values)

  def _acc_state_msg(self, enabled):
    msg = "DSU_CRUISE" if self.SAFETY_PARAM_SP & ToyotaSafetyFlagsSP.UNSUPPORTED_DSU else "PCM_CRUISE_2"
    values = {"MAIN_ON": enabled}
    return self.packer.make_can_msg_safety(msg, 0, values)

  def _lkas_hud_msg(self, lkas_status: int = 1, lda_on_message: int = 0, lda_sa_toggle: int = 1, barriers: int = 0):
    values = {
      "LKAS_STATUS": lkas_status,
      "LDA_ON_MESSAGE": lda_on_message,
      "LDA_SA_TOGGLE": lda_sa_toggle,
      "BARRIERS": barriers,
    }
    return self.packer.make_can_msg_safety("LKAS_HUD", 2, values)

  def _lkas_button_msg(self, enabled):
    if not (self._safety_param_sp & ToyotaSafetyFlagsSP.HAS_LTA_BUTTON):
      raise NotImplementedError
    if enabled:
      self._lda_sa_toggle = 2 if self._lda_sa_toggle == 1 else 1
    return self._lkas_hud_msg(lda_sa_toggle=self._lda_sa_toggle)

  def _seed_lta_hud(self):
    if self._safety_param_sp & ToyotaSafetyFlagsSP.HAS_LTA_BUTTON:
      self._rx(self._lkas_button_msg(False))

  def _arm_and_clear_lat(self):
    # set_mads_params resets acc_main.previous = false, so arm after it and clear lat
    # so the subsequent test asserts the LTA button edge itself rather than acc_main rising.
    self._rx(self._acc_state_msg(True))
    self.safety.set_controls_allowed_lateral(False)

  def test_enable_control_allowed_with_mads_button(self):
    if not (self._safety_param_sp & ToyotaSafetyFlagsSP.HAS_LTA_BUTTON):
      super().test_enable_control_allowed_with_mads_button()
      return
    for enable_mads in (True, False):
      with self.subTest("enable_mads", mads_enabled=enable_mads):
        self.safety.set_mads_params(enable_mads, False, False)
        self._rx(self._acc_state_msg(False))
        # Camera continuously broadcasts 1 Hz LKAS_HUD before the first physical LTA press.
        self._seed_lta_hud()
        # With Main Cruise OFF, pressing LTA updates prev toggle without pulsing or unlocking Panda.
        self._rx(self._lkas_button_msg(True))
        self.assertEqual(0, self.safety.get_mads_button_press())
        self.assertFalse(self.safety.get_controls_allowed_lateral())
        # Turning Main Cruise ON + idle 0x412 emits no stale phantom pulse.
        self._arm_and_clear_lat()
        self._rx(self._lkas_button_msg(False))
        self.assertEqual(0, self.safety.get_mads_button_press())
        self.assertFalse(self.safety.get_controls_allowed_lateral())
        # Pressing LTA while armed unlocks lateral when MADS is enabled.
        self._rx(self._lkas_button_msg(True))
        self._rx(self._lkas_button_msg(False))
        self.assertEqual(enable_mads, self.safety.get_controls_allowed_lateral())

  def test_engage_with_brake_pressed(self):
    if not (self._safety_param_sp & ToyotaSafetyFlagsSP.HAS_LTA_BUTTON):
      super().test_engage_with_brake_pressed()
      return
    for engage_method in ("mads_button", "acc_main_on"):
      for enable_mads in (True, False):
        for pause_lateral_on_brake in (True, False):
          with self.subTest(engage_method=engage_method, enable_mads=enable_mads, pause_lateral_on_brake=pause_lateral_on_brake):
            self.setUp()
            self.safety.set_mads_params(enable_mads, False, pause_lateral_on_brake)
            if engage_method == "mads_button":
              self._seed_lta_hud()
              self._arm_and_clear_lat()
              self._rx(self._user_brake_msg(True))
              self._rx(self._lkas_button_msg(True))
            else:
              self._rx(self._user_brake_msg(True))
              self.safety.set_acc_main_on(True)
              self.assertTrue(self.safety.get_acc_main_on())
            self._rx(self._speed_msg(0))
            self.assertEqual(enable_mads and not pause_lateral_on_brake, self.safety.get_controls_allowed_lateral())

  def test_enable_control_allowed_with_mads_button_and_disable_with_main_cruise(self):
    if not (self._safety_param_sp & ToyotaSafetyFlagsSP.HAS_LTA_BUTTON):
      super().test_enable_control_allowed_with_mads_button_and_disable_with_main_cruise()
      return
    for enable_mads in (True, False):
      with self.subTest("enable_mads", mads_enabled=enable_mads):
        self.safety.set_mads_params(enable_mads, False, False)
        self._rx(self._acc_state_msg(False))
        self._seed_lta_hud()
        self._rx(self._lkas_button_msg(True))
        self.assertFalse(self.safety.get_controls_allowed_lateral())
        self._arm_and_clear_lat()
        self._rx(self._lkas_button_msg(True))
        self._rx(self._lkas_button_msg(False))
        self.assertEqual(enable_mads, self.safety.get_controls_allowed_lateral())
        self._rx(self._acc_state_msg(False))
        self.assertFalse(self.safety.get_controls_allowed_lateral())

  def test_alt_exp_before_safety_mode_keeps_mads(self):
    if not (self._safety_param_sp & ToyotaSafetyFlagsSP.HAS_LTA_BUTTON):
      super().test_alt_exp_before_safety_mode_keeps_mads()
      return
    self.safety.set_mads_params(True, False, False)
    self._reset_safety_hooks()
    self.assertTrue(self.safety.get_enable_mads())
    self._seed_lta_hud()
    self._arm_and_clear_lat()
    self._rx(self._lkas_button_msg(True))
    self._rx(self._lkas_button_msg(False))
    self.assertTrue(self.safety.get_controls_allowed_lateral())

  def _ignore_frequency_check_msgs(self):
    msgs = []
    if self.SAFETY_PARAM_SP & ToyotaSafetyFlagsSP.UNSUPPORTED_DSU:
      msgs.append(self._acc_state_msg(False))
    if self.SAFETY_PARAM_SP & ToyotaSafetyFlagsSP.HAS_LTA_BUTTON:
      msgs.append(self._lkas_button_msg(False))
    return msgs

  def test_lta_button_boot_and_edges(self):
    if not (self._safety_param_sp & ToyotaSafetyFlagsSP.HAS_LTA_BUTTON):
      # When HAS_LTA_BUTTON is not set, 0x412 on bus 2 is ignored
      self.safety.set_mads_params(True, False, False)
      self._rx(self._lkas_hud_msg(lkas_status=1, lda_on_message=1, lda_sa_toggle=1))
      self._rx(self._lkas_hud_msg(lkas_status=1, lda_on_message=1, lda_sa_toggle=2))
      self.assertEqual(-1, self.safety.get_mads_button_press())
      self.assertFalse(self.safety.get_controls_allowed_lateral())
      return

    # 1. Boot non-trigger for all 4 raw 2-bit values (0, 1, 2, 3) plus 0 -> 1 and 3 -> 2 initial seeding.
    for boot_toggle, next_toggle in ((0, 1), (3, 2), (1, 1), (2, 2)):
      with self.subTest(boot_toggle=boot_toggle, next_toggle=next_toggle):
        self.setUp()
        self.safety.set_mads_params(True, False, False)
        self._rx(self._acc_state_msg(True))
        self.safety.set_controls_allowed_lateral(False)
        self.assertTrue(self._rx(self._lkas_hud_msg(lkas_status=1, lda_on_message=0, lda_sa_toggle=boot_toggle)))
        self.assertEqual(0, self.safety.get_mads_button_press())
        self.assertFalse(self.safety.get_controls_allowed_lateral())
        self.assertTrue(self._rx(self._lkas_hud_msg(lkas_status=1, lda_on_message=0, lda_sa_toggle=next_toggle)))
        self.assertEqual(0, self.safety.get_mads_button_press())
        self.assertFalse(self.safety.get_controls_allowed_lateral())

    # 2. Valid 1 -> 2 -> 1 toggle cycles, idle reset, 3-tick heartbeat revocation + LTA recovery, and long isolation.
    self.setUp()
    self.safety.set_mads_params(True, False, False)
    self._arm_and_clear_lat()
    self._rx(self._lkas_hud_msg(lkas_status=1, lda_on_message=0, lda_sa_toggle=1))  # seed ON
    self.assertEqual(0, self.safety.get_mads_button_press())
    self.assertFalse(self.safety.get_controls_allowed_lateral())

    # First press: 1 -> 2
    self._rx(self._lkas_hud_msg(lkas_status=0, lda_on_message=0, lda_sa_toggle=2))
    self.assertEqual(1, self.safety.get_mads_button_press())
    self.assertTrue(self.safety.get_controls_allowed_lateral())
    self.assertFalse(self.safety.get_controls_allowed())
    self.assertFalse(self._tx(self._accel_msg(0.5)))

    # Sub-1s re-press recovery: a non-0x412 Bus 0 frame auto-resets mads_button_press to NOT_PRESSED
    # so rapid LTA presses (< 1.0 s) still generate rising edges without an intervening 1 Hz 0x412 frame.
    self._rx(self._speed_msg(0))
    self.assertEqual(0, self.safety.get_mads_button_press())

    # Simulate Panda 3-tick heartbeat timeout revoking lateral
    self.safety.set_heartbeat_engaged_mads(False)
    for _ in range(3):
      self.safety.mads_heartbeat_check()
    self.assertFalse(self.safety.get_controls_allowed_lateral())
    self.safety.set_heartbeat_engaged_mads(True)

    # 3. 180 ms split 0x412 button burst: LDA_SA_TOGGLE flips 2 -> 1 on frame 1 while LKAS_STATUS/LDA_ON_MESSAGE lag
    self._rx(self._lkas_hud_msg(lkas_status=0, lda_on_message=0, lda_sa_toggle=1))
    self.assertEqual(1, self.safety.get_mads_button_press())
    self.assertTrue(self.safety.get_controls_allowed_lateral())
    self.assertFalse(self.safety.get_controls_allowed())
    # Auto-reset also fires when toyota_lda_sa_toggle_prev == 1U (kills 0U -> 1U mutant).
    self._rx(self._speed_msg(0))
    self.assertEqual(0, self.safety.get_mads_button_press())
    # Frame 2 (+180 ms): HUD catches up, toggle stays 1 -> NOT_PRESSED
    self._rx(self._lkas_hud_msg(lkas_status=1, lda_on_message=1, lda_sa_toggle=1))
    self.assertEqual(0, self.safety.get_mads_button_press())

    # 4. Autonomous HUD immunity while LDA_SA_TOGGLE stays fixed at 1 and at 2 (lane-lock, lane-loss dip, banner, noise bits)
    for fixed_toggle in (1, 2):
      with self.subTest(fixed_toggle=fixed_toggle):
        self.setUp()
        self.safety.set_mads_params(True, False, False)
        self._arm_and_clear_lat()
        self._rx(self._lkas_hud_msg(lkas_status=1, lda_on_message=0, lda_sa_toggle=fixed_toggle))
        for status, lda_msg, barriers in (
          (2, 0, 1),  # lane-lock 1 -> 2
          (1, 0, 0),  # CRUISE_ACTIVE 1 -> 0 drop 2 -> 1 (+131-290 ms)
          (2, 0, 1),  # re-lock
          (0, 0, 0),  # active DRCC lane-loss dip 2 -> 0
          (1, 0, 0),  # lane-loss recovery 0 -> 1
          (1, 1, 0),  # LDA_ON_MESSAGE 0 -> 1
          (1, 2, 0),  # LDA_ON_MESSAGE 1 -> 2
          (1, 0, 0),  # LDA_ON_MESSAGE clear 2 -> 0
        ):
          self._rx(self._lkas_hud_msg(lkas_status=status, lda_on_message=lda_msg, lda_sa_toggle=fixed_toggle, barriers=barriers))
          self.assertEqual(0, self.safety.get_mads_button_press())
          self.assertFalse(self.safety.get_controls_allowed_lateral())

        # Flip all non-target bits in data[2] (mask 0xE7, covering bits 18 and 21) and bytes 1, 4..7 to 0xFF
        dat_on = bytes([0x40, 0xFF, 0xE7 | (fixed_toggle << 3), 0x00, 0xFF, 0xFF, 0xFF, 0xFF])
        self._rx(libsafety_py.make_CANPacket(0x412, 2, dat_on))
        self.assertEqual(0, self.safety.get_mads_button_press())
        self.assertFalse(self.safety.get_controls_allowed_lateral())
        # Short-DLC (len < 8) Bus 2 0x412 must be ignored without pulsing or clobbering prev.
        other_toggle = 2 if fixed_toggle == 1 else 1
        self._rx(libsafety_py.make_CANPacket(0x412, 2, bytes([0x40, 0x00, other_toggle << 3, 0x00])))
        self.assertEqual(0, self.safety.get_mads_button_press())
        self.assertFalse(self.safety.get_controls_allowed_lateral())
        # Prove prev toggle state was intact by issuing a valid flip.
        self._rx(self._lkas_hud_msg(lda_sa_toggle=other_toggle))
        self.assertEqual(1, self.safety.get_mads_button_press())
        # Back-to-back 0x412 flip (no intervening Bus 0 frame) keeps mads_button_press == 1
        # (a fresh MADS rising edge requires an intervening non-flipping RX frame to clear it).
        self._rx(self._lkas_hud_msg(lda_sa_toggle=fixed_toggle))
        self.assertEqual(1, self.safety.get_mads_button_press())

    # 5. Pre-seed invalid sequence (0 -> 3 -> 0) and post-seed invalid/fault values (0, 3) do not pulse or clobber prev
    for start_toggle, flip_toggle in ((1, 2), (2, 1)):
      with self.subTest(start_toggle=start_toggle, flip_toggle=flip_toggle):
        self.setUp()
        self.safety.set_mads_params(True, False, False)
        self._arm_and_clear_lat()
        for init_invalid in (0, 3, 0):
          self._rx(self._lkas_hud_msg(lda_sa_toggle=init_invalid))
          self.assertEqual(0, self.safety.get_mads_button_press())
          self.assertFalse(self.safety.get_controls_allowed_lateral())
        self._rx(self._lkas_hud_msg(lda_sa_toggle=start_toggle))
        for val in (0, start_toggle, 3, start_toggle):
          self._rx(self._lkas_hud_msg(lda_sa_toggle=val))
          self.assertEqual(0, self.safety.get_mads_button_press())
          self.assertFalse(self.safety.get_controls_allowed_lateral())
        self._rx(self._lkas_hud_msg(lda_sa_toggle=flip_toggle))
        self.assertEqual(1, self.safety.get_mads_button_press())
        self.assertTrue(self.safety.get_controls_allowed_lateral())
        # Invalid frame immediately after a valid press clears mads_button_press without clobbering prev.
        self._rx(self._lkas_hud_msg(lda_sa_toggle=0))
        self.assertEqual(0, self.safety.get_mads_button_press())
        self._rx(self._lkas_hud_msg(lda_sa_toggle=start_toggle))
        self.assertEqual(1, self.safety.get_mads_button_press())
        # Auto-reset when prev == start_toggle followed by another flip still fires.
        self._rx(self._speed_msg(0))
        self.assertEqual(0, self.safety.get_mads_button_press())
        self._rx(self._lkas_hud_msg(lda_sa_toggle=flip_toggle))
        self.assertEqual(1, self.safety.get_mads_button_press())

    # 6. Master Cruise OFF (acc_main_on == False) suppresses LTA pulse for both 1 -> 2 and 2 -> 1
    # while still updating prev so arming later emits zero stale phantom pulse.
    for start_toggle, flip_toggle in ((1, 2), (2, 1)):
      with self.subTest(interlock_start=start_toggle, interlock_flip=flip_toggle):
        self.setUp()
        self.safety.set_mads_params(True, False, False)
        self._rx(self._acc_state_msg(False))
        self._rx(self._lkas_hud_msg(lda_sa_toggle=start_toggle))
        self._rx(self._lkas_hud_msg(lda_sa_toggle=flip_toggle))
        self.assertEqual(0, self.safety.get_mads_button_press())
        self.assertFalse(self.safety.get_controls_allowed_lateral())
        self._arm_and_clear_lat()
        self._rx(self._lkas_hud_msg(lda_sa_toggle=flip_toggle))
        self.assertEqual(0, self.safety.get_mads_button_press())
        self.assertFalse(self.safety.get_controls_allowed_lateral())
        self._rx(self._lkas_hud_msg(lda_sa_toggle=start_toggle))
        self.assertEqual(1, self.safety.get_mads_button_press())
        self.assertTrue(self.safety.get_controls_allowed_lateral())
        self._rx(self._acc_state_msg(False))
        self.assertFalse(self.safety.get_controls_allowed_lateral())
        self._rx(self._lkas_hud_msg(lda_sa_toggle=flip_toggle))
        self.assertEqual(0, self.safety.get_mads_button_press())
        self.assertFalse(self.safety.get_controls_allowed_lateral())

  def test_diagnostics(self):
    for should_tx, msg in ((False, b"\x6D\x02\x3E\x00\x00\x00\x00\x00"),  # fwdCamera tester present
                           (False, b"\x0F\x03\xAA\xAA\x00\x00\x00\x00"),  # non-tester present
                           (True, b"\x0F\x02\x3E\x00\x00\x00\x00\x00")):
      tester_present = libsafety_py.make_CANPacket(0x750, 0, msg)
      self.assertEqual(should_tx and self.ECU_DISABLED and self.LONGITUDINAL, self._tx(tester_present))

  def test_enhanced_bsm(self):
    addr_allowed = not self.SAFETY_PARAM & (ToyotaSafetyFlags.STOCK_LONGITUDINAL | ToyotaSafetyFlags.SECOC)
    stock_long_bsm = bool(self.SAFETY_PARAM & ToyotaSafetyFlags.STOCK_LONGITUDINAL) and not self.SAFETY_PARAM & ToyotaSafetyFlags.SECOC
    base_param_sp = self._safety_param_sp & ~ToyotaSafetyFlagsSP.ENHANCED_BSM

    valid_msgs = [
      b"\x41\x02\x10\x60\x00\x00\x00\x00",  # enable left
      b"\x41\x02\x10\x01\x00\x00\x00\x00",  # disable left
      b"\x41\x02\x21\x69\x00\x00\x00\x00",  # poll left
      b"\x42\x02\x10\x60\x00\x00\x00\x00",  # enable right
      b"\x42\x02\x10\x01\x00\x00\x00\x00",  # disable right
      b"\x42\x02\x21\x69\x00\x00\x00\x00",  # poll right
    ]
    invalid_msgs = [
      b"\x41\x02\x10\x61\x00\x00\x00\x00",  # wrong subfunction
      b"\x43\x02\x10\x60\x00\x00\x00\x00",  # wrong sub-address (not left/right)
      b"\x41\x02\x10\x60\x01\x00\x00\x00",  # non-zero trailing bytes
    ]

    try:
      for feature_on in (False, True):
        self.safety.set_current_safety_param_sp(base_param_sp | (ToyotaSafetyFlagsSP.ENHANCED_BSM if feature_on else 0))
        self.safety.set_safety_hooks(self.SAFETY_MODEL, self.SAFETY_PARAM)
        self.safety.init_tests()

        allowed = feature_on and (addr_allowed or stock_long_bsm)
        for msg in valid_msgs:
          pkt = libsafety_py.make_CANPacket(0x750, 0, msg)
          self.assertEqual(allowed, self._tx(pkt), f"{msg.hex()} feature_on={feature_on}")

        tester_present = libsafety_py.make_CANPacket(0x750, 0, b"\x0F\x02\x3E\x00\x00\x00\x00\x00")
        self.assertEqual(addr_allowed, self._tx(tester_present), f"tester present feature_on={feature_on}")

        if not allowed:
          continue

        for msg in invalid_msgs:
          pkt = libsafety_py.make_CANPacket(0x750, 0, msg)
          self.assertFalse(self._tx(pkt), msg.hex())
    finally:
      self.safety.set_current_safety_param_sp(self._safety_param_sp)
      self.safety.set_safety_hooks(self.SAFETY_MODEL, self.SAFETY_PARAM)
      self.safety.init_tests()

  def test_block_aeb(self):
    for controls_allowed in (True, False):
      for bad in (True, False):
        for _ in range(10):
          self.safety.set_controls_allowed(controls_allowed)
          dat = [random.randint(1, 255) for _ in range(7)]
          if not bad:
            dat = [0]*6 + dat[-1:]
          msg = libsafety_py.make_CANPacket(0x283, 0, bytes(dat))
          self.assertEqual(not bad and self.LONGITUDINAL, self._tx(msg))

  # Only allow LTA msgs with no actuation
  def test_lta_steer_cmd(self):
    for engaged, req, req2, torque_wind_down, angle in itertools.product([True, False],
                                                                  [0, 1], [0, 1],
                                                                  [0, 50, 100],
                                                                  np.linspace(-20, 20, 5)):
      self.safety.set_controls_allowed(engaged)

      should_tx = not req and not req2 and angle == 0 and torque_wind_down == 0
      self.assertEqual(should_tx, self._tx(self._lta_msg(req, req2, angle, torque_wind_down)),
                       f"{req=} {req2=} {angle=} {torque_wind_down=}")

  def test_vehicle_moving_any_wheel(self):
    # one wheel turning either way is moving, even when the wheel speeds sum to zero
    for wheel_speeds in ({"FL": 0.01}, {"RR": -0.01}, {"FR": 0.01, "RL": -0.01}):
      self._rx(self._speed_msg(0))
      self.assertFalse(self.safety.get_vehicle_moving())
      values = {f"WHEEL_SPEED_{wheel}": wheel_speeds.get(wheel, 0) for wheel in ("FR", "FL", "RR", "RL")}
      self.assertTrue(self._rx(self.packer.make_can_msg_safety("WHEEL_SPEEDS", 0, values)))
      self.assertTrue(self.safety.get_vehicle_moving(), wheel_speeds)

  def test_vehicle_speed_measurements(self):
    # OVERRIDDEN: 72.22_ is the max speed in m/s
    self._common_measurement_test(self._speed_msg, 0, 259 / 3.6, 1,
                                  self.safety.get_vehicle_speed_min, self.safety.get_vehicle_speed_max)
class TestToyotaSafetyGasInterceptorBase(GasInterceptorSafetyTest, TestToyotaSafetyBase):

  TX_MSGS = TOYOTA_COMMON_TX_MSGS + TOYOTA_COMMON_LONG_TX_MSGS + GAS_INTERCEPTOR_TX_MSGS
  INTERCEPTOR_THRESHOLD = 805
  GAS_PRESSED_THRESHOLD = 805

  def setUp(self):
    super().setUp()
    self.safety = libsafety_py.libsafety
    self._safety_param_sp = self.SAFETY_PARAM_SP | ToyotaSafetyFlagsSP.GAS_INTERCEPTOR
    self.safety.set_current_safety_param_sp(self._safety_param_sp)
    self.safety.set_safety_hooks(CarParams.SafetyModel.toyota, self.safety.get_current_safety_param())
    self.safety.init_tests()

  def test_stock_longitudinal(self):
    # If stock longitudinal is set, the gas interceptor safety param should not be respected
    self.safety = libsafety_py.libsafety
    self.safety.set_current_safety_param_sp(self.SAFETY_PARAM_SP | ToyotaSafetyFlagsSP.GAS_INTERCEPTOR)
    self.safety.set_safety_hooks(CarParams.SafetyModel.toyota, self.safety.get_current_safety_param() | ToyotaSafetyFlags.STOCK_LONGITUDINAL)
    self.safety.init_tests()

    # Spot check a few gas interceptor tests: (1) reading interceptor,
    # (2) behavior around interceptor, and (3) txing interceptor msgs
    for test in (self.test_prev_gas_interceptor, self.test_no_disengage_on_gas_interceptor,
                 self.test_gas_interceptor_safety_check):
      with self.subTest(test=test.__name__):
        with self.assertRaises(AssertionError):
          test()
@parameterized_class(TORQUE_SP_PARAMS)
class TestToyotaSafetyTorque(TestToyotaSafetyBase, common.MotorTorqueSteeringSafetyTest, common.SteerRequestCutSafetyTest):

  MAX_RATE_UP = 15
  MAX_RATE_DOWN = 25
  MAX_TORQUE_LOOKUP = [0], [1500]
  MAX_RT_DELTA = 450
  MAX_TORQUE_ERROR = 350
  TORQUE_MEAS_TOLERANCE = 1  # toyota safety adds one to be conservative for rounding

  # Safety around steering req bit
  MIN_VALID_STEERING_FRAMES = 17
  MAX_INVALID_STEERING_FRAMES = 1

  @property
  def SAFETY_PARAM(self):
    return self.EPS_SCALE

  @classmethod
  def setUpClass(cls):
    if cls.__name__ == "TestToyotaSafetyTorque":
      raise unittest.SkipTest

  def test_steer_angle_initializing_ignored(self):
    # TSS-P cars don't set STEER_ANGLE_INITIALIZING, so torque control doesn't check it
    for steer_angle_initializing in (True, False):
      self.assertTrue(self._rx(self._angle_meas_msg(0, steer_angle_initializing)))

  def setUp(self):
    super().setUp()
    self.safety.set_current_safety_param_sp(self.SAFETY_PARAM_SP)
@parameterized_class(TORQUE_SP_PARAMS)
class TestToyotaSafetyTorqueGasInterceptor(TestToyotaSafetyGasInterceptorBase, TestToyotaSafetyTorque):

  @classmethod
  def setUpClass(cls):
    if cls.__name__ == "TestToyotaSafetyTorqueGasInterceptor":
      raise unittest.SkipTest
@parameterized_class(LTA_BUTTON_SP_PARAMS)
class TestToyotaSafetyAngle(TestToyotaSafetyBase, common.AngleSteeringSafetyTest):

  # Angle control limits
  STEER_ANGLE_MAX = 94.9461  # deg
  DEG_TO_CAN = 17.452007  # 1 / 0.0573 deg to can

  ANGLE_RATE_BP = [5., 25., 25.]
  ANGLE_RATE_UP = [0.3, 0.15, 0.15]  # windup limit
  ANGLE_RATE_DOWN = [0.36, 0.26, 0.26]  # unwind limit

  MAX_MEAS_TORQUE = 1500  # max allowed measured EPS torque before wind down
  MAX_LTA_DRIVER_TORQUE = 150  # max allowed driver torque before wind down

  @property
  def SAFETY_PARAM(self):
    return self.EPS_SCALE | ToyotaSafetyFlags.LTA

  @classmethod
  def setUpClass(cls):
    if cls.__name__ == "TestToyotaSafetyAngle":
      raise unittest.SkipTest

  # Only allow LKA msgs with no actuation
  def test_lka_steer_cmd(self):
    for engaged, steer_req, torque in itertools.product([True, False],
                                                        [0, 1],
                                                        np.linspace(-1500, 1500, 7)):
      self.safety.set_controls_allowed(engaged)
      torque = int(torque)
      self.safety.set_rt_torque_last(torque)
      self.safety.set_torque_meas(torque, torque)
      self.safety.set_desired_torque_last(torque)

      should_tx = not steer_req and torque == 0
      self.assertEqual(should_tx, self._tx(self._torque_cmd_msg(torque, steer_req)))

  def test_lta_steer_cmd(self):
    """
    Tests the LTA steering command message
    controls_allowed:
    * STEER_REQUEST and STEER_REQUEST_2 do not mismatch
    * TORQUE_WIND_DOWN is only set to 0 or 100 when STEER_REQUEST and STEER_REQUEST_2 are both 1
    * Full torque messages are blocked if either EPS torque or driver torque is above the threshold

    not controls_allowed:
    * STEER_REQUEST, STEER_REQUEST_2, and TORQUE_WIND_DOWN are all 0
    """
    for controls_allowed in (True, False):
      for angle in np.arange(-90, 90, 1):
        self.safety.set_controls_allowed(controls_allowed)
        self._reset_angle_measurement(angle)
        self._set_prev_desired_angle(angle)

        self.assertTrue(self._tx(self._lta_msg(0, 0, angle, 0)))
        if controls_allowed:
          # Test the two steer request bits and TORQUE_WIND_DOWN torque wind down signal
          for req, req2, torque_wind_down in itertools.product([0, 1], [0, 1], [0, 50, 100]):
            mismatch = not (req or req2) and torque_wind_down != 0
            should_tx = req == req2 and (torque_wind_down in (0, 100)) and not mismatch
            self.assertEqual(should_tx, self._tx(self._lta_msg(req, req2, angle, torque_wind_down)))

        else:
          # Controls not allowed
          for req, req2, torque_wind_down in itertools.product([0, 1], [0, 1], [0, 50, 100]):
            should_tx = not (req or req2) and torque_wind_down == 0
            self.assertEqual(should_tx, self._tx(self._lta_msg(req, req2, angle, torque_wind_down)))

    # Test max EPS torque and driver override thresholds (independent of angle, test a few representative angles)
    for angle in (-89, 0, 89):
      self.safety.set_controls_allowed(True)
      self._reset_angle_measurement(angle)
      self._set_prev_desired_angle(angle)

      cases = itertools.product(
        (0, self.MAX_MEAS_TORQUE - 1, self.MAX_MEAS_TORQUE, self.MAX_MEAS_TORQUE + 1, self.MAX_MEAS_TORQUE * 2),
        (0, self.MAX_LTA_DRIVER_TORQUE - 1, self.MAX_LTA_DRIVER_TORQUE, self.MAX_LTA_DRIVER_TORQUE + 1, self.MAX_LTA_DRIVER_TORQUE * 2)
      )

      for eps_torque, driver_torque in cases:
        for sign in (-1, 1):
          for _ in range(6):
            self._rx(self._torque_meas_msg(sign * eps_torque, sign * driver_torque))

          # Toyota adds 1 to EPS torque since it is rounded after EPS factor
          should_tx = (eps_torque - 1) <= self.MAX_MEAS_TORQUE and driver_torque <= self.MAX_LTA_DRIVER_TORQUE
          self.assertEqual(should_tx, self._tx(self._lta_msg(1, 1, angle, 100)))
          self.assertTrue(self._tx(self._lta_msg(1, 1, angle, 0)))  # should tx if we wind down torque

      # only the smaller of |min| and |max| over the window is checked
      self._rx(self._torque_meas_msg(0, 0))
      self.assertTrue(self._tx(self._lta_msg(1, 1, angle, 100)))

  def test_angle_measurements(self):
    """
    * Tests angle meas quality flag dictates whether angle measurement is parsed, and if rx is valid
    * Tests rx hook correctly tracks the angle measurement min/max, since it is to be compared to LTA cmd when inactive
    """
    for steer_angle_initializing in (True, False):
      for angle in np.arange(0, self.STEER_ANGLE_MAX * 2, 1):
        # If init flag is set, do not rx or parse any angle measurements
        for a in (angle, -angle, 0, 0, 0, 0):
          self.assertEqual(not steer_angle_initializing,
                           self._rx(self._angle_meas_msg(a, steer_angle_initializing)))

        final_angle = 0 if steer_angle_initializing else round(angle * self.DEG_TO_CAN)
        self.assertEqual(self.safety.get_angle_meas_min(), -final_angle)
        self.assertEqual(self.safety.get_angle_meas_max(), final_angle)

        self._rx(self._angle_meas_msg(0))
        self.assertEqual(self.safety.get_angle_meas_min(), -final_angle)
        self.assertEqual(self.safety.get_angle_meas_max(), 0)

        self._rx(self._angle_meas_msg(0))
        self.assertEqual(self.safety.get_angle_meas_min(), 0)
        self.assertEqual(self.safety.get_angle_meas_max(), 0)
@parameterized_class(LTA_BUTTON_SP_PARAMS)
class TestToyotaSafetyAngleGasInterceptor(TestToyotaSafetyGasInterceptorBase, TestToyotaSafetyAngle):

  @classmethod
  def setUpClass(cls):
    if cls.__name__ == "TestToyotaSafetyAngleGasInterceptor":
      raise unittest.SkipTest
@parameterized_class(UNSUPPORTED_DSU)
class TestToyotaAltBrakeSafety(TestToyotaSafetyTorque):

  DBC = "toyota_new_mc_pt_generated"

  @property
  def SAFETY_PARAM(self):
    return self.EPS_SCALE | ToyotaSafetyFlags.ALT_BRAKE

  @classmethod
  def setUpClass(cls):
    if cls.__name__ == "TestToyotaAltBrakeSafety":
      raise unittest.SkipTest

  def setUp(self):
    super().setUp()
    self.safety.set_current_safety_param_sp(self.SAFETY_PARAM_SP)

  def test_lta_steer_cmd(self):
    self.skipTest("new_mc DBC has no STEERING_LTA")


@parameterized_class(UNSUPPORTED_DSU)
class TestToyotaAltBrakeSafetyGasInterceptor(TestToyotaSafetyGasInterceptorBase, TestToyotaAltBrakeSafety):

  @classmethod
  def setUpClass(cls):
    if cls.__name__ == "TestToyotaAltBrakeSafetyGasInterceptor":
      raise unittest.SkipTest

  # No LTA message in the DBC
  def test_lta_steer_cmd(self):
    pass
class TestToyotaStockLongitudinalBase(TestToyotaSafetyBase):

  TX_MSGS = TOYOTA_COMMON_TX_MSGS
  # Base addresses minus ACC_CONTROL (0x343)
  RELAY_MALFUNCTION_ADDRS = {0: (0x2E4, 0x191, 0x412)}
  FWD_BLACKLISTED_ADDRS = {2: [0x2E4, 0x412, 0x191]}

  LONGITUDINAL = False

  def test_acc_cancel(self):
    """
      Regardless of controls allowed, never allow ACC_CONTROL if cancel bit isn't set
    """
    for controls_allowed in [True, False]:
      self.safety.set_controls_allowed(controls_allowed)
      for accel in np.arange(self.MIN_ACCEL - 1, self.MAX_ACCEL + 1, 0.1):
        self.assertFalse(self._tx(self._accel_msg_343(accel)))
        should_tx = np.isclose(accel, self.INACTIVE_ACCEL, atol=0.0001)
        self.assertEqual(should_tx, self._tx(self._accel_msg_343(accel, cancel_req=1)))
@parameterized_class(TORQUE_SP_PARAMS)
class TestToyotaStockLongitudinalTorque(TestToyotaStockLongitudinalBase, TestToyotaSafetyTorque):

  @property
  def SAFETY_PARAM(self):
    return self.EPS_SCALE | ToyotaSafetyFlags.STOCK_LONGITUDINAL

  @classmethod
  def setUpClass(cls):
    if cls.__name__ == "TestToyotaStockLongitudinalTorque":
      raise unittest.SkipTest

  def setUp(self):
    super().setUp()
    self.safety.set_current_safety_param_sp(self.SAFETY_PARAM_SP)
class TestToyotaStockLongitudinalTorqueEnhancedBsm(TestToyotaStockLongitudinalTorque):

  TX_MSGS = TOYOTA_COMMON_TX_MSGS + [[0x750, 0]]
  SAFETY_PARAM_SP = ToyotaSafetyFlagsSP.ENHANCED_BSM
@parameterized_class(LTA_BUTTON_SP_PARAMS)
class TestToyotaStockLongitudinalAngle(TestToyotaStockLongitudinalBase, TestToyotaSafetyAngle):

  @property
  def SAFETY_PARAM(self):
    return self.EPS_SCALE | ToyotaSafetyFlags.STOCK_LONGITUDINAL | ToyotaSafetyFlags.LTA

  @classmethod
  def setUpClass(cls):
    if cls.__name__ == "TestToyotaStockLongitudinalAngle":
      raise unittest.SkipTest
class TestToyotaSecOcSafetyBase(TestToyotaSafetyBase):

  DBC = "toyota_secoc_pt_generated"

  TX_MSGS = TOYOTA_SECOC_TX_MSGS
  RELAY_MALFUNCTION_ADDRS = {0: (0x2E4, 0x191, 0x412, 0x131)}
  FWD_BLACKLISTED_ADDRS = {2: [0x2E4, 0x191, 0x412, 0x131]}
  ECU_DISABLED = False

  @property
  def SAFETY_PARAM(self):
    return self.EPS_SCALE | ToyotaSafetyFlags.SECOC

  def test_angle_meas_initializing(self):
    # SecOC doesn't check the STEER_TORQUE_SENSOR quality flag, so the rx hook drops initializing angles itself
    self.assertTrue(self._rx(self._angle_meas_msg(10, steer_angle_initializing=True)))
    self.assertEqual(0, self.safety.get_angle_meas_max())

  # This platform also has alternate brake and PCM messages, but same naming in the DBC, so same packers work

  def _user_gas_msg(self, gas):
    values = {"GAS_PEDAL_USER": gas}
    return self.packer.make_can_msg_safety("GAS_PEDAL", 0, values)

  # This platform sends both STEERING_LTA (same as other Toyota) and STEERING_LTA_2 (SecOC signed)
  # STEERING_LTA is checked for no-actuation by the base class, STEERING_LTA_2 is checked for no-actuation below

  def _lta_2_msg(self, req, req2, angle_cmd):
    values = {"STEER_REQUEST": req, "STEER_REQUEST_2": req2, "STEER_ANGLE_CMD": angle_cmd}
    return self.packer.make_can_msg_safety("STEERING_LTA_2", 0, values)

  def test_lta_2_steer_cmd(self):
    for engaged, req, req2, angle in itertools.product([True, False], [0, 1], [0, 1], np.linspace(-20, 20, 5)):
      self.safety.set_controls_allowed(engaged)

      should_tx = not req and not req2 and angle == 0
      self.assertEqual(should_tx, self._tx(self._lta_2_msg(req, req2, angle)), f"{req=} {req2=} {angle=}")

  def _accel_msg_183(self, accel):
    values = {"ACCEL_CMD": accel}
    return self.packer.make_can_msg_safety("ACC_CONTROL_2", 0, values)

  def _accel_msg(self, accel):
    return self._accel_msg_183(accel)
@parameterized_class(LTA_BUTTON_SP_PARAMS)
class TestToyotaSecOcSafetyStockLongitudinal(TestToyotaSecOcSafetyBase, TestToyotaStockLongitudinalBase):

  @property
  def SAFETY_PARAM(self):
    return self.EPS_SCALE | ToyotaSafetyFlags.STOCK_LONGITUDINAL | ToyotaSafetyFlags.SECOC

  @classmethod
  def setUpClass(cls):
    if cls.__name__ == "TestToyotaSecOcSafetyStockLongitudinal":
      raise unittest.SkipTest
@parameterized_class(LTA_BUTTON_SP_PARAMS)
class TestToyotaSecOcSafety(TestToyotaSecOcSafetyBase):

  RELAY_MALFUNCTION_ADDRS = {0: (0x2E4, 0x191, 0x412, 0x131, 0x343, 0x183)}
  FWD_BLACKLISTED_ADDRS = {2: [0x2E4, 0x191, 0x412, 0x131, 0x343, 0x183]}

  @classmethod
  def setUpClass(cls):
    if cls.__name__ == "TestToyotaSecOcSafety":
      raise unittest.SkipTest

  @unittest.skip("test not applicable for cars without a DSU")
  def test_block_aeb(self):
    pass

  def test_343_actuation_blocked(self):
    """
    For SecOC cars, longitudinal acceleration must be sent in ACC_CONTROL_2, but all other ACC
    data remains in ACC_CONTROL. Verify no actuation is sent via ACC_CONTROL.
    """
    for controls_allowed in [True, False]:
      self.safety.set_controls_allowed(controls_allowed)
      for accel in np.arange(self.MIN_ACCEL - 1, self.MAX_ACCEL + 1, 0.1):
        should_tx = np.isclose(accel, self.INACTIVE_ACCEL, atol=0.0001)
        self.assertEqual(should_tx, self._tx(self._accel_msg_343(accel)))
        self.assertEqual(should_tx, self._tx(self._accel_msg_343(accel, cancel_req=1)))
if __name__ == "__main__":
  unittest.main()
