"""
Copyright (c) 2021-, Haibin Wen, sunnypilot, and a number of other contributors.

This file is part of sunnypilot and is licensed under the MIT License.
See the LICENSE.md file in the root directory for more details.
"""
from collections.abc import Callable
from enum import Enum

from openpilot.cereal import messaging, log, custom
from opendbc.car.structs import car
from opendbc.sunnypilot.car.interfaces import has_bsm
from openpilot.common.constants import CV
from openpilot.common.params import Params
from openpilot.selfdrive.ui.sunnypilot.layouts.settings.display import OnroadBrightness
from openpilot.sunnypilot.models.helpers import ACTIVE_BUNDLE_KEYS, get_active_source
from openpilot.sunnypilot.sunnylink.sunnylink_state import SunnylinkState
from openpilot.system.ui.lib.application import gui_app
from openpilot.system.ui.sunnypilot.widgets.screen_saver import ScreenSaverSP

OpenpilotState = log.SelfdriveState.OpenpilotState
MADSState = custom.ModularAssistiveDrivingSystem.ModularAssistiveDrivingSystemState

ONROAD_BRIGHTNESS_TIMER_PAUSED = -1


class OnroadTimerStatus(Enum):
  NONE = 0
  PAUSE = 1
  RESUME = 2


class UIStateSP:
  CP: "car.CarParams | None"
  has_longitudinal_control: bool
  chestnut_present: bool
  chestnut_active: bool | None
  chestnut_loading: bool
  is_offroad: Callable[[], bool]
  is_metric: bool = False
  blinker_pause_lateral_control: bool = False
  blinker_min_lateral_control_speed: int = 20
  blinker_lateral_reengage_delay: int = 0
  _blinker_pause_timer: float = 0.0
  _blinker_pause_active: bool = False
  _blinker_pause_applied: bool = False
  _blinker_pause_last_t: float | None = None
  lat_blinker_paused: bool = False
  lat_soft_disabling: bool = False
  one_blinker_active: bool = False
  _lat_override_from_blinker_only: bool = False
  _last_non_blinker_override_t: float = float('-inf')

  def __init__(self):
    self.params = Params()
    self.CP_SP: custom.CarParamsSP | None = None
    self.has_icbm: bool = False
    self.is_sp_release: bool = self.params.get_bool("IsReleaseSpBranch")
    self.sm_services_ext = [
      "modelManagerSP", "selfdriveStateSP", "longitudinalPlanSP", "backupManagerSP",
      "lateralTorqueParameters", "carStateSP", "liveMapDataSP", "carParamsSP", "lateralDelay", "modelDataV2SP"
    ]

    self.sunnylink_state = SunnylinkState()

    self.screensaver = ScreenSaverSP(params=self.params)
    self.screensaver_enabled: bool = False

    self.active_bundle = None
    self.model_runner_tinygrad: bool = False
    self.active_runner_tinygrad: bool = False
    self.blindspot: bool = False
    self.chevron_metrics = None
    self.custom_interactive_timeout: int = 0
    self.developer_ui = None
    self.hide_v_ego_ui: bool = False
    self.onroad_brightness: int = 0
    self.onroad_brightness_timer: int = 0
    self.onroad_brightness_timer_param: int = 0
    self.rainbow_path: bool = False
    self.road_name_toggle: bool = False
    self.rocket_fuel: bool = False
    self.speed_limit_mode = None
    self.standstill_timer: bool = False
    self.sunnylink_enabled: bool = False
    self.torque_bar: bool = False
    self.enforce_torque_control: bool = False
    self.custom_torque_params: bool = False
    self.torque_override_enabled: bool = False
    self._sp_initialized: bool = False
    self._update_blinker_pause_params()
    self.reset_blinker_pause_lateral()

  def update(self) -> None:
    if self.sunnylink_enabled:
      self.sunnylink_state.start()
    else:
      self.sunnylink_state.stop()

  def onroad_brightness_handle_alerts(self, _ui_state, alert):
    if not _ui_state.received_since_started("carState"):
      return

    has_alert = _ui_state.started and self.onroad_brightness != OnroadBrightness.AUTO and alert is not None

    self.update_onroad_brightness(has_alert)
    if has_alert:
      self.reset_onroad_sleep_timer()

  def update_onroad_brightness(self, has_alert: bool) -> None:
    if has_alert:
      return

    if self.onroad_brightness_timer > 0:
      self.onroad_brightness_timer -= 1

  def reset_onroad_sleep_timer(self, timer_status: OnroadTimerStatus = OnroadTimerStatus.NONE) -> None:
    # Toggling from active state to inactive
    if timer_status == OnroadTimerStatus.PAUSE and self.onroad_brightness_timer != ONROAD_BRIGHTNESS_TIMER_PAUSED:
      self.onroad_brightness_timer = ONROAD_BRIGHTNESS_TIMER_PAUSED
    # Toggling from a previously inactive state or resetting an active timer
    elif (self.onroad_brightness_timer_param >= 0 and self.onroad_brightness != OnroadBrightness.AUTO and
          self.onroad_brightness_timer != ONROAD_BRIGHTNESS_TIMER_PAUSED) or timer_status == OnroadTimerStatus.RESUME:
      if self.onroad_brightness == OnroadBrightness.AUTO_DARK:
        self.onroad_brightness_timer = 15 * gui_app.target_fps
      else:
        self.onroad_brightness_timer = self.onroad_brightness_timer_param * gui_app.target_fps

  @property
  def onroad_brightness_timer_expired(self) -> bool:
    return self.onroad_brightness != OnroadBrightness.AUTO and self.onroad_brightness_timer == 0

  @property
  def auto_onroad_brightness(self) -> bool:
    return self.onroad_brightness in (OnroadBrightness.AUTO, OnroadBrightness.AUTO_DARK)

  @staticmethod
  def lateral_active(_ui_state) -> bool:
    if _ui_state.sm.valid["selfdriveStateSP"]:
      mads = _ui_state.sm["selfdriveStateSP"].mads
      if mads.available:
        return mads.enabled and mads.state != MADSState.paused
    return _ui_state.status.value in ("engaged", "lat_only")

  @staticmethod
  def update_status(ss, ss_sp, onroad_evt) -> str:
    state = ss.state
    mads = ss_sp.mads
    mads_state = mads.state

    if state == OpenpilotState.preEnabled:
      return "override"

    if state == OpenpilotState.overriding:
      if not mads.available:
        return "override"

      if any(getattr(e, "overrideLongitudinal", False) for e in onroad_evt):
        return "override"

    if mads_state in (MADSState.paused, MADSState.overriding):
      return "override"

    # MADS specific statuses
    if not mads.available:
      return "engaged" if ss.enabled else "disengaged"

    if not mads.enabled and not ss.enabled:
      return "disengaged"

    if mads.enabled and ss.enabled:
      return "engaged"

    if mads.enabled:
      return "lat_only"

    if ss.enabled:
      return "long_only"

    return "disengaged"

  def _update_blinker_pause_params(self) -> None:
    self.blinker_pause_lateral_control = self.params.get_bool("BlinkerPauseLateralControl")
    min_speed = self.params.get("BlinkerMinLateralControlSpeed", return_default=True)
    self.blinker_min_lateral_control_speed = 20 if min_speed is None else max(0, int(min_speed))
    reengage_delay = self.params.get("BlinkerLateralReengageDelay", return_default=True)
    self.blinker_lateral_reengage_delay = 0 if reengage_delay is None else max(0, int(reengage_delay))

  def reset_blinker_pause_lateral(self) -> None:
    self._blinker_pause_timer = 0.0
    self._blinker_pause_active = False
    self._blinker_pause_applied = False
    self._blinker_pause_last_t = None
    self.lat_blinker_paused = False
    self.lat_soft_disabling = False
    self.one_blinker_active = False
    self._lat_override_from_blinker_only = False
    self._last_non_blinker_override_t = float('-inf')

  def update_blinker_pause_lateral(self, cs, now: float) -> bool:
    enabled = self.blinker_pause_lateral_control
    is_metric = self.is_metric
    min_speed = self.blinker_min_lateral_control_speed
    reengage_delay = self.blinker_lateral_reengage_delay

    if cs is None:
      self.reset_blinker_pause_lateral()
      return False

    if not enabled:
      self._blinker_pause_last_t = now
      self._blinker_pause_active = False
      self.one_blinker_active = False
      return False

    dt = 0.0 if self._blinker_pause_last_t is None else max(0.0, now - self._blinker_pause_last_t)
    self._blinker_pause_last_t = now

    one_blinker = bool(getattr(cs, "leftBlinker", False)) != bool(getattr(cs, "rightBlinker", False))
    self.one_blinker_active = one_blinker
    speed_factor = CV.KPH_TO_MS if is_metric else CV.MPH_TO_MS
    below_speed = getattr(cs, "vEgo", 0.0) < min_speed * speed_factor

    if one_blinker and below_speed:
      self._blinker_pause_timer = float(reengage_delay)
    elif self._blinker_pause_timer > 0.0:
      remaining = self._blinker_pause_timer - dt
      self._blinker_pause_timer = 0.0 if remaining <= 1e-9 else remaining

    self._blinker_pause_active = (one_blinker and below_speed) or self._blinker_pause_timer > 0.0
    return self._blinker_pause_active

  @staticmethod
  def _compute_axis_statuses(
    ss, ss_sp, onroad_evt, has_sp: bool, has_onroad_evt: bool, blinker_paused: bool = False
  ) -> tuple[str, str, bool, bool]:
    if not ss.enabled:
      long_status = "disengaged"
    elif ss.state == OpenpilotState.preEnabled:
      long_status = "override"
    elif ss.state == OpenpilotState.overriding:
      if has_onroad_evt:
        long_status = "override" if any(getattr(e, "overrideLongitudinal", False) for e in onroad_evt) else "engaged"
      elif has_sp and ss_sp is not None and ss_sp.mads.available:
        long_status = "engaged"
      else:
        long_status = "override"
    else:
      long_status = "engaged"

    lat_blinker_paused = False
    lat_soft_disabling = False
    if has_sp and ss_sp is not None and ss_sp.mads.available:
      mads = ss_sp.mads
      if not mads.enabled:
        lat_status = "disengaged"
      elif mads.state in (MADSState.paused, MADSState.overriding):
        lat_status = "override"
      elif mads.state == MADSState.softDisabling:
        lat_status = "engaged"
        lat_soft_disabling = True
      elif blinker_paused:
        lat_status = "override"
        lat_blinker_paused = True
      else:
        lat_status = "engaged"
    else:
      if not ss.enabled:
        lat_status = "disengaged"
      elif ss.state == OpenpilotState.preEnabled:
        lat_status = "override"
      elif ss.state == OpenpilotState.overriding:
        if has_onroad_evt:
          if any(getattr(e, "overrideLateral", False) for e in onroad_evt):
            lat_status = "override"
          elif blinker_paused:
            lat_status = "override"
            lat_blinker_paused = True
          else:
            lat_status = "engaged"
        else:
          lat_status = "override"
      elif ss.state == OpenpilotState.softDisabling:
        lat_status = "engaged"
        lat_soft_disabling = True
      elif blinker_paused:
        lat_status = "override"
        lat_blinker_paused = True
      else:
        lat_status = "engaged"

    return lat_status, long_status, lat_blinker_paused, lat_soft_disabling

  @staticmethod
  def update_axis_statuses(
    ss, ss_sp, onroad_evt, has_sp: bool, has_onroad_evt: bool, blinker_paused: bool = False
  ) -> tuple[str, str]:
    lat_status, long_status, _, _ = UIStateSP._compute_axis_statuses(
      ss, ss_sp, onroad_evt, has_sp, has_onroad_evt, blinker_paused=blinker_paused
    )
    return lat_status, long_status

  def update_params(self) -> None:
    CP_SP_bytes = self.params.get("CarParamsSPPersistent")
    if CP_SP_bytes is not None:
      self.CP_SP = messaging.log_from_bytes(CP_SP_bytes, custom.CarParamsSP)
      self.has_icbm = self.CP_SP.intelligentCruiseButtonManagementAvailable and self.params.get_bool("IntelligentCruiseButtonManagement")

    self._enforce_constraints()
    source = get_active_source(chestnut=self.chestnut_present, chestnut_active=self.chestnut_active,
                               chestnut_loading=self.chestnut_loading, offroad=self.is_offroad())
    self.active_bundle = self.params.get(ACTIVE_BUNDLE_KEYS[source])
    self.model_runner_tinygrad = self.active_bundle is not None and self.active_bundle.get("runner") == "tinygrad"
    # runner the manager launches (process_config.is_tinygrad_model); with a chestnut the big slot decides
    self.active_runner_tinygrad = self.params.get("ModelRunnerTypeCache") == custom.ModelManagerSP.Runner.tinygrad
    # stock only counts the default big model's compiled pkl. a downloaded big bundle runs on the
    # chestnut just the same, so ChestnutState has to see it as available too.
    self.chestnut_compiled = self.chestnut_compiled or self.model_runner_tinygrad
    self.blindspot = self.params.get_bool("BlindSpot")
    self.chevron_metrics = self.params.get("ChevronInfo")
    self.custom_interactive_timeout = self.params.get("InteractivityTimeout", return_default=True)
    self.developer_ui = self.params.get("DevUIInfo")
    self.hide_v_ego_ui = self.params.get_bool("HideVEgoUI")
    self.onroad_brightness = int(float(self.params.get("OnroadScreenOffBrightness", return_default=True)))
    self.onroad_brightness_timer_param = self.params.get("OnroadScreenOffTimer", return_default=True)
    self.rainbow_path = self.params.get_bool("RainbowMode")
    self.road_name_toggle = self.params.get_bool("RoadNameToggle")
    self.rocket_fuel = self.params.get_bool("RocketFuel")
    self.speed_limit_mode = self.params.get("SpeedLimitMode", return_default=True)
    self.standstill_timer = self.params.get_bool("StandstillTimer")
    self.sunnylink_enabled = self.params.get_bool("SunnylinkEnabled")
    self.torque_bar = self.params.get_bool("TorqueBar")
    self.enforce_torque_control = self.params.get_bool("EnforceTorqueControl")
    self.custom_torque_params = self.params.get_bool("CustomTorqueParams")
    self.torque_override_enabled = self.params.get_bool("TorqueParamsOverrideEnabled")
    self.torque_override_lat_accel_factor = float(self.params.get("TorqueParamsOverrideLatAccelFactor", return_default=True))
    self.torque_override_friction = float(self.params.get("TorqueParamsOverrideFriction", return_default=True))
    self.true_v_ego_ui = self.params.get_bool("TrueVEgoUI")
    self.turn_signals = self.params.get_bool("ShowTurnSignals")
    self.boot_offroad_mode = self.params.get("DeviceBootMode", return_default=True)
    self.always_offroad = self.params.get_bool("OffroadMode")
    self.screensaver_enabled = self.params.get_bool("ScreenSaverEnabled")
    self._update_blinker_pause_params()

    if not self._sp_initialized:
      self._sp_initialized = True
      self.reset_onroad_sleep_timer()

  def _enforce_constraints(self) -> None:
    has_long = self.has_longitudinal_control
    CP = self.CP

    if CP is not None:
      if self.params.get_bool("EnforceTorqueControl") and self.params.get_bool("NeuralNetworkLateralControl"):
        self.params.put_bool("EnforceTorqueControl", False, block=True)
        self.params.put_bool("NeuralNetworkLateralControl", False, block=True)

      if self.params.get_bool("LateralJerkTorqueController") and self.params.get_bool("NeuralNetworkLateralControl"):
        self.params.put_bool("LateralJerkTorqueController", False, block=True)
        self.params.put_bool("NeuralNetworkLateralControl", False, block=True)

      # Angle or curvature steering: no torque-based lateral controls
      if CP.steerControlType != car.CarParams.SteerControlType.torque:
        self.params.remove("EnforceTorqueControl")
        self.params.remove("NeuralNetworkLateralControl")
        self.params.remove("LateralJerkTorqueController")

      # Alpha longitudinal: clear if not available
      if not CP.alphaLongitudinalAvailable:
        self.params.remove("AlphaLongitudinalEnabled")

      # BSM not available: clear BSM-dependent settings
      if not has_bsm(CP, self.CP_SP):
        self.params.remove("AutoLaneChangeBsmDelay")
    else:
      # No CarParams: clear all car-dependent params as safety default
      self.params.remove("EnforceTorqueControl")
      self.params.remove("NeuralNetworkLateralControl")
      self.params.remove("LateralJerkTorqueController")
      self.params.remove("AlphaLongitudinalEnabled")

    # ICBM: clear if not available or if full longitudinal control is active
    if self.CP_SP is not None:
      if not self.CP_SP.intelligentCruiseButtonManagementAvailable or has_long:
        self.params.remove("IntelligentCruiseButtonManagement")
        self.has_icbm = False
    else:
      self.params.remove("IntelligentCruiseButtonManagement")
      self.has_icbm = False

    # Cruise features requiring longitudinal or ICBM
    if not (has_long or self.has_icbm):
      self.params.remove("CustomAccIncrementsEnabled")
      self.params.remove("SmartCruiseControlVision")
      self.params.remove("SmartCruiseControlMap")


class DeviceSP:
  def __init__(self):
    self._blocked_by_screensaver: bool = False

  def _set_awake(self, on: bool, _ui_state):
    self._blocked_by_screensaver = False

    if not on and _ui_state.screensaver_enabled:
      if _ui_state.screensaver.was_dismissed:
        self.dismiss_screensaver(_ui_state)
      elif _ui_state.screensaver.is_active:
        self._blocked_by_screensaver = True
      else:
        _ui_state.screensaver.initialize()
        gui_app.push_widget(_ui_state.screensaver)
        self._blocked_by_screensaver = True
    else:
      self.dismiss_screensaver(_ui_state)

    # blocked runs every frame, so write only when actually sleeping
    if _ui_state.boot_offroad_mode == 1 and not on and not self._blocked_by_screensaver:
      _ui_state.params.put_bool("OffroadMode", True)

  def dismiss_screensaver(self, _ui_state) -> None:
    if gui_app.get_active_widget() == _ui_state.screensaver:
      gui_app.pop_widget()
    self._blocked_by_screensaver = False

  @staticmethod
  def set_onroad_brightness(_ui_state, awake: bool, cur_brightness: float, auto_floor: float, backlight_min: float) -> float:
    """The onroad brightness setting applied to the auto brightness. auto_floor is upstream's own lowest
    auto level: an alert never shows darker than that, whatever the setting or the timer."""
    if not awake or not _ui_state.started:
      return cur_brightness

    if _ui_state.sm['selfdriveState'].alertSize != log.SelfdriveState.AlertSize.none:
      return max(auto_floor, cur_brightness)

    if _ui_state.onroad_brightness_timer != 0:
      if _ui_state.onroad_brightness == OnroadBrightness.AUTO_DARK:
        return max(backlight_min, cur_brightness)
      return cur_brightness

    # 0: Auto (Default), 1: Auto (Dark), 2: Screen Off
    if _ui_state.onroad_brightness == OnroadBrightness.AUTO:
      return cur_brightness
    if _ui_state.onroad_brightness == OnroadBrightness.AUTO_DARK:
      return cur_brightness
    if _ui_state.onroad_brightness == OnroadBrightness.SCREEN_OFF:
      return 0.0

    # 3-22: 5% - 100%
    return float((_ui_state.onroad_brightness - 2) * 5)

  @staticmethod
  def backlight_and_dim(brightness: float, backlight_min: float, dims: bool) -> tuple[int, float]:
    """(backlight, UI dim) for a brightness. Where upstream dims the UI below the backlight's floor (mici,
    whose panel can't show a lower backlight), sunnypilot's darker settings do the same. Elsewhere (tizi,
    which upstream never dims) they drive the backlight itself, without drawing a full-screen overlay every
    frame. 0 is screen off: the backlight off, nothing to dim."""
    if brightness <= 0:
      return 0, 0.0
    if dims:
      return round(max(brightness, backlight_min)), max(0.0, 1 - brightness / backlight_min)
    return round(brightness), 0.0

  @staticmethod
  def set_min_onroad_brightness(_ui_state, min_brightness: float) -> float:
    if _ui_state.onroad_brightness == OnroadBrightness.AUTO_DARK:
      min_brightness = 10

    return min_brightness

  @staticmethod
  def wake_from_dimmed_onroad_brightness(_ui_state, evs) -> None:
    if _ui_state.started and (_ui_state.onroad_brightness_timer_expired or _ui_state.onroad_brightness == OnroadBrightness.AUTO_DARK):
      if any(ev.left_down for ev in evs):
        if _ui_state.onroad_brightness_timer_expired:
          gui_app.mouse_events.clear()
        _ui_state.reset_onroad_sleep_timer()
