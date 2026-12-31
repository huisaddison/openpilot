"""
Copyright (c) 2021-, sunnypilot, and a number of other contributors.

This file is part of sunnypilot and is licensed under the MIT License.
See the LICENSE.md file in the root directory for more details.
"""

from pathlib import Path
from types import SimpleNamespace
from typing import Any, cast
from unittest import mock

import numpy as np
import raylib_nb as rl

from openpilot.cereal import custom, log
from openpilot.common.basedir import BASEDIR
from openpilot.common.constants import CV
from openpilot.common.params import Params
from openpilot.common.test import OpenpilotTestCase
from openpilot.selfdrive.ui import ui_state as ui_state_mod
from openpilot.selfdrive.ui.mici.onroad import (
  DIMMED_ICON_ALPHA,
  ENGAGED_GREEN,
  ICON_WHITE,
  augmented_road_view as arv,
  driver_state as ds_mod,
  glow_highlight_texture,
  hud_renderer as hud_mod,
  long_indicator as li_mod,
  status as status_mod,
)
from openpilot.selfdrive.ui.mici.onroad.augmented_road_view import AugmentedRoadView
from openpilot.selfdrive.ui.mici.onroad.cameraview import CameraView
from openpilot.selfdrive.ui.mici.onroad.hud_renderer import HudRenderer, WHEEL_ORANGE
from openpilot.selfdrive.ui.mici.onroad.long_indicator import LongIndicator
from openpilot.selfdrive.ui.mici.onroad.status import OVERRIDE_HOLD, StatusFade
from openpilot.selfdrive.ui.sunnypilot.mici.onroad.hud_renderer import HudRendererSP
from openpilot.selfdrive.ui.ui_state import ChestnutState, UIState, UIStatus, ui_state
from openpilot.sunnypilot.selfdrive.controls.lib.blinker_pause_lateral import BlinkerPauseLateral
from openpilot.system.ui.lib.application import gui_app

OpenpilotState = log.SelfdriveState.OpenpilotState
MADSState = custom.ModularAssistiveDrivingSystem.ModularAssistiveDrivingSystemState


def _make_ui_state() -> UIState:
  state = object.__new__(UIState)
  state.started = True
  state._started_prev = True
  state._started_frame = 10
  state.started_time = 0.0
  state.status = UIStatus.DISENGAGED
  state.lat_status = UIStatus.DISENGAGED
  state.long_status = UIStatus.DISENGAGED
  state._engaged_prev = False
  state._engaged_transition_callbacks = []
  state._offroad_transition_callbacks = []
  state.chestnut_present = False
  state.chestnut_compiled = False
  state.usb_connected = False

  class _SM:
    def __init__(self):
      self.frame = 11
      self.recv_frame = {
        "selfdriveState": 11,
        "selfdriveStateSP": 11,
        "onroadEvents": 11,
      }
      self.updated = {
        "selfdriveState": True,
        "selfdriveStateSP": True,
        "onroadEvents": True,
      }
      self.data: dict = {
        "deviceState": SimpleNamespace(chestnutPresent=False),
      }

    def __getitem__(self, key: str):
      return self.data[key]

  state.sm = cast(Any, _SM())
  return state


def _evt(*, override_lat: bool = False, override_long: bool = False):
  return SimpleNamespace(overrideLateral=override_lat, overrideLongitudinal=override_long)


def _fake_texture(asset_path: str = "", width: float | None = None, height: float | None = None, **_kwargs):
  return SimpleNamespace(id=0, width=int(width or 64), height=int(height or 64), asset_path=asset_path)


def _fake_glow(asset: str, size: int | tuple[int, int], **_kwargs):
  w, h = (size, size) if isinstance(size, int) else size
  return SimpleNamespace(id=1, width=w, height=h, asset_path=f"glow:{asset}")


def _fake_measure(_font, text, font_size, _spacing=0):
  return rl.Vector2(len(text) * font_size * 0.5, font_size)


def _rgba(color: rl.Color) -> tuple[int, int, int, int]:
  return (color.r, color.g, color.b, color.a)


def _make_renderers(hud_cls=HudRenderer):
  fake_font = SimpleNamespace(texture=SimpleNamespace(id=1))
  with (
    mock.patch.object(gui_app, "font", return_value=fake_font),
    mock.patch.object(gui_app, "texture", side_effect=_fake_texture),
    mock.patch.object(hud_mod, "glow_highlight_texture", side_effect=_fake_glow),
    mock.patch.object(li_mod, "glow_highlight_texture", side_effect=_fake_glow),
  ):
    hud = hud_cls()
    long_ind = LongIndicator()
  return hud, long_ind


class TestMiciSidebarIconStatus(OpenpilotTestCase):
  def test_full_state_matrix_and_ipc_timing(self):
    D, O, E = UIStatus.DISENGAGED, UIStatus.OVERRIDE, UIStatus.ENGAGED
    S, M = OpenpilotState, MADSState
    cases = [
      # (name, ss_enabled, ss_state, mads_avail, mads_enabled, mads_state, events, has_evt, exp_lat, exp_long)
      ("armed", False, S.disabled, True, False, M.disabled, [], True, D, D),
      ("lat_only", False, S.disabled, True, True, M.enabled, [], True, E, D),
      ("lat_only_paused", False, S.disabled, True, True, M.paused, [], True, O, D),
      ("lat_only_overriding", False, S.disabled, True, True, M.overriding, [_evt(override_lat=True)], True, O, D),
      ("lat_only_soft_disabling", False, S.disabled, True, True, M.softDisabling, [], True, E, D),
      ("lon_and_lat", True, S.enabled, True, True, M.enabled, [], True, E, E),
      ("lon_and_lat_soft_disabling_ss", True, S.softDisabling, True, True, M.enabled, [], True, E, E),
      ("lon_and_lat_soft_disabling_both", True, S.softDisabling, True, True, M.softDisabling, [], True, E, E),
      ("lon_and_lat_gas_override", True, S.overriding, True, True, M.enabled, [_evt(override_long=True)], True, E, O),
      ("lon_and_lat_steer_override", True, S.overriding, True, True, M.overriding, [_evt(override_lat=True)], True, O, E),
      ("lon_and_lat_both_override", True, S.overriding, True, True, M.overriding, [_evt(override_lat=True, override_long=True)], True, O, O),
      ("pre_enabled_mads_active", True, S.preEnabled, True, True, M.enabled, [], True, E, O),
      ("pre_enabled_mads_paused", True, S.preEnabled, True, True, M.paused, [], True, O, O),
      ("long_only", True, S.enabled, True, False, M.disabled, [], True, D, E),
      ("long_only_gas_override", True, S.overriding, True, False, M.disabled, [_evt(override_long=True)], True, D, O),
      ("long_only_steer_nudge", True, S.overriding, True, False, M.disabled, [_evt(override_lat=True)], True, D, E),
      ("non_mads_gas_only", True, S.overriding, False, False, M.disabled, [_evt(override_long=True)], True, E, O),
      ("non_mads_steer_only", True, S.overriding, False, False, M.disabled, [_evt(override_lat=True)], True, O, E),
      ("non_mads_pre_enabled", True, S.preEnabled, False, False, M.disabled, [], True, O, O),
      ("ipc_skew_mads_no_onroad_events", True, S.overriding, True, True, M.enabled, [], False, E, E),
      ("ipc_skew_non_mads_no_onroad_events", True, S.overriding, False, False, M.disabled, [], False, O, O),
    ]

    for name, ss_en, ss_state, mads_avail, mads_en, mads_state, evts, has_evt, exp_lat, exp_long in cases:
      with self.subTest(case=name):
        state = _make_ui_state()
        state.sm.data["selfdriveState"] = SimpleNamespace(enabled=ss_en, state=ss_state)
        state.sm.data["selfdriveStateSP"] = SimpleNamespace(mads=SimpleNamespace(available=mads_avail, enabled=mads_en, state=mads_state))
        state.sm.data["onroadEvents"] = evts
        state.sm.recv_frame["onroadEvents"] = 11 if has_evt else 10
        state._update_status()
        self.assertEqual(state.lat_status, exp_lat)
        self.assertEqual(state.long_status, exp_long)

  def test_single_socket_updates_and_missing_sp_key(self):
    state = _make_ui_state()
    state.sm.data["selfdriveState"] = SimpleNamespace(enabled=True, state=OpenpilotState.overriding)
    state.sm.data["selfdriveStateSP"] = SimpleNamespace(mads=SimpleNamespace(available=True, enabled=True, state=MADSState.enabled))
    state.sm.data["onroadEvents"] = []
    state._update_status()
    self.assertEqual((state.lat_status, state.long_status), (UIStatus.ENGAGED, UIStatus.ENGAGED))

    # Only selfdriveStateSP updates (e.g. steering override arrives after selfdriveState)
    state.sm.frame = 12
    state.sm.updated = {"selfdriveState": False, "selfdriveStateSP": True, "onroadEvents": False}
    state.sm.data["selfdriveStateSP"] = SimpleNamespace(mads=SimpleNamespace(available=True, enabled=True, state=MADSState.overriding))
    state._update_status()
    self.assertEqual((state.lat_status, state.long_status), (UIStatus.OVERRIDE, UIStatus.ENGAGED))

    # Only onroadEvents updates (e.g. gas override arrives on 1 Hz / change socket)
    state.sm.frame = 13
    state.sm.updated = {"selfdriveState": False, "selfdriveStateSP": False, "onroadEvents": True}
    state.sm.data["onroadEvents"] = [_evt(override_long=True)]
    state._update_status()
    self.assertEqual((state.lat_status, state.long_status), (UIStatus.OVERRIDE, UIStatus.OVERRIDE))

    # Minimal sm dict omitting selfdriveStateSP when not yet received must not raise KeyError
    state_min = _make_ui_state()
    state_min.sm.recv_frame["selfdriveStateSP"] = 5  # stale (< _started_frame=10)
    state_min.sm.recv_frame["onroadEvents"] = 5
    state_min.sm.data = {
      "deviceState": SimpleNamespace(chestnutPresent=False),
      "selfdriveState": SimpleNamespace(enabled=True, state=OpenpilotState.enabled),
    }
    state_min._update_status()
    self.assertEqual((state_min.lat_status, state_min.long_status), (UIStatus.ENGAGED, UIStatus.ENGAGED))

  def test_multi_ignition_cycle_no_stale_leak(self):
    state = _make_ui_state()
    engaged_cb = mock.Mock()
    offroad_cb = mock.Mock()
    state.add_engaged_transition_callback(engaged_cb)
    state.add_offroad_transition_callback(offroad_cb)

    # Drive #1 ends engaged at recv_frame=999
    state.sm.frame = 999
    state.sm.recv_frame = {"selfdriveState": 999, "selfdriveStateSP": 999, "onroadEvents": 999}
    state.sm.data["selfdriveState"] = SimpleNamespace(enabled=True, state=OpenpilotState.enabled)
    state.sm.data["selfdriveStateSP"] = SimpleNamespace(mads=SimpleNamespace(available=True, enabled=True, state=MADSState.enabled))
    state.sm.data["onroadEvents"] = []
    state._update_status()
    self.assertEqual((state.lat_status, state.long_status), (UIStatus.ENGAGED, UIStatus.ENGAGED))
    self.assertEqual(engaged_cb.call_count, 1)

    # Go offroad
    state.started = False
    state.sm.frame = 1000
    state.sm.updated = {"selfdriveState": False, "selfdriveStateSP": False, "onroadEvents": False}
    state._update_status()
    self.assertEqual((state.status, state.lat_status, state.long_status), (UIStatus.DISENGAGED, UIStatus.DISENGAGED, UIStatus.DISENGAGED))
    self.assertEqual(engaged_cb.call_count, 2)
    self.assertEqual(offroad_cb.call_count, 1)
    engaged_cb.reset_mock()

    # Drive #2 starts at frame 5001 while old Drive #1 buffers (recv_frame=999) remain in SubMaster
    state.started = True
    state.sm.frame = 5001
    state.sm.updated = {"selfdriveState": True, "selfdriveStateSP": True, "onroadEvents": True}
    state._update_status()
    self.assertEqual(state._started_frame, 5001)
    self.assertEqual((state.status, state.lat_status, state.long_status), (UIStatus.DISENGAGED, UIStatus.DISENGAGED, UIStatus.DISENGAGED))
    self.assertFalse(state.engaged)
    engaged_cb.assert_not_called()

  def test_status_fade_override_hold_and_disengaged_clear(self):
    fade = StatusFade(0.1, lambda: ui_state.lat_status)
    sm = SimpleNamespace(frame=0)
    t = 0.0

    def _step(status: UIStatus, dt: float) -> UIStatus:
      nonlocal t
      t += dt
      sm.frame += 1
      with (
        mock.patch.object(ui_state, "sm", sm),
        mock.patch.object(ui_state, "lat_status", status),
        mock.patch.object(status_mod.rl, "get_time", return_value=t),
      ):
        fade.weight(UIStatus.ENGAGED)
      return max(UIStatus, key=lambda s: fade._weights.x[list(UIStatus).index(s)])

    # OVERRIDE -> ENGAGED holds OVERRIDE for OVERRIDE_HOLD (0.3 s), then releases to ENGAGED
    self.assertEqual(_step(UIStatus.OVERRIDE, 0.0), UIStatus.OVERRIDE)
    for _ in range(10):
      _step(UIStatus.OVERRIDE, 0.016)
    self.assertGreater(fade._weights.x[list(UIStatus).index(UIStatus.OVERRIDE)], 0.7)

    # At +0.096 s (< OVERRIDE_HOLD), OVERRIDE is still held even though raw status is ENGAGED
    for _ in range(6):
      _step(UIStatus.ENGAGED, 0.016)
    self.assertLess(t - fade._override_time, OVERRIDE_HOLD)
    self.assertGreater(fade._weights.x[list(UIStatus).index(UIStatus.OVERRIDE)], 0.9)
    self.assertLess(fade._weights.x[list(UIStatus).index(UIStatus.ENGAGED)], 0.05)

    # Once elapsed >= OVERRIDE_HOLD, ENGAGED dominates
    for _ in range(40):
      _step(UIStatus.ENGAGED, 0.016)
    self.assertGreaterEqual(t - fade._override_time, OVERRIDE_HOLD)
    self.assertGreater(fade._weights.x[list(UIStatus).index(UIStatus.ENGAGED)], 0.9)

    # OVERRIDE -> DISENGAGED -> ENGAGED within < 0.3 s clears _override_time so no white hold occurs
    _step(UIStatus.OVERRIDE, 0.016)
    self.assertGreater(fade._override_time, 0.0)
    _step(UIStatus.DISENGAGED, 0.016)
    self.assertEqual(fade._override_time, float("-inf"))
    _step(UIStatus.ENGAGED, 0.016)
    self.assertEqual(fade._override_time, float("-inf"))

    # reset() mid-hold clears _override_time and frame
    _step(UIStatus.OVERRIDE, 0.016)
    self.assertGreater(fade._override_time, 0.0)
    fade.reset()
    self.assertEqual(fade._override_time, float("-inf"))
    self.assertEqual(fade._frame, -1)
    self.assertFalse(fade._weights.initialized)

  def test_headless_rendering_parity_and_zero_alpha_skips(self):
    rect = rl.Rectangle(0, 0, 72, 240)
    scenarios = [
      # (name, lat_status, long_status, wheel_critical, exp_wheel_rgb, exp_wheel_a, exp_wheel_hl, exp_dial_rgb, exp_dial_a, exp_dial_hl)
      ("armed", UIStatus.DISENGAGED, UIStatus.DISENGAGED, False, (255, 255, 255), 82, 0, (255, 255, 255), 82, 0),
      ("armed_crit_suppressed", UIStatus.DISENGAGED, UIStatus.DISENGAGED, True, (255, 255, 255), 82, 0, (255, 255, 255), 82, 0),
      ("lat_only", UIStatus.ENGAGED, UIStatus.DISENGAGED, False, (0, 255, 64), 255, 255, (255, 255, 255), 82, 0),
      ("lat_only_paused", UIStatus.OVERRIDE, UIStatus.DISENGAGED, False, (255, 255, 255), 255, 0, (255, 255, 255), 82, 0),
      ("lon_and_lat", UIStatus.ENGAGED, UIStatus.ENGAGED, False, (0, 255, 64), 255, 255, (0, 255, 64), 255, 255),
      ("lon_and_lat_gas_ovr", UIStatus.ENGAGED, UIStatus.OVERRIDE, False, (0, 255, 64), 255, 255, (255, 255, 255), 255, 0),
      ("lon_and_lat_steer_ovr", UIStatus.OVERRIDE, UIStatus.ENGAGED, False, (255, 255, 255), 255, 0, (0, 255, 64), 255, 255),
      ("lon_and_lat_both_ovr", UIStatus.OVERRIDE, UIStatus.OVERRIDE, False, (255, 255, 255), 255, 0, (255, 255, 255), 255, 0),
      ("pre_enabled_lat_active", UIStatus.ENGAGED, UIStatus.OVERRIDE, False, (0, 255, 64), 255, 255, (255, 255, 255), 255, 0),
      ("pre_enabled_lat_paused", UIStatus.OVERRIDE, UIStatus.OVERRIDE, False, (255, 255, 255), 255, 0, (255, 255, 255), 255, 0),
      ("long_only", UIStatus.DISENGAGED, UIStatus.ENGAGED, False, (255, 255, 255), 82, 0, (0, 255, 64), 255, 255),
      ("crit_alert_lon_and_lat", UIStatus.ENGAGED, UIStatus.ENGAGED, True, (WHEEL_ORANGE.r, WHEEL_ORANGE.g, WHEEL_ORANGE.b), 255, 255, (0, 255, 64), 255, 255),
      ("crit_alert_lat_only", UIStatus.ENGAGED, UIStatus.DISENGAGED, True, (WHEEL_ORANGE.r, WHEEL_ORANGE.g, WHEEL_ORANGE.b), 255, 255, (255, 255, 255), 82, 0),
    ]

    class _RenderSM:
      def __init__(self, data: dict):
        self.frame = 0
        self._data = data

      def __getitem__(self, key: str):
        return self._data[key]

    for hud_cls in (HudRenderer, HudRendererSP):
      for name, lat_st, long_st, crit, w_rgb, w_a, w_hl, d_rgb, d_a, d_hl in scenarios:
        with self.subTest(hud=hud_cls.__name__, scenario=name):
          hud, long_ind = _make_renderers(hud_cls)
          hud.set_wheel_critical_icon(crit)
          long_ind.set_should_draw(True)
          sm = _RenderSM({
            "carState": SimpleNamespace(steeringAngleDeg=0.0),
            "selfdriveState": SimpleNamespace(personality=SimpleNamespace(raw=1)),
          })
          t = 0.0
          wheel_draws = []
          dial_draws = []
          for _ in range(90):
            t += 0.016
            sm.frame += 1
            wheel_draws.clear()
            dial_draws.clear()
            with (
              mock.patch.object(ui_state, "started", True),
              mock.patch.object(ui_state, "sm", sm),
              mock.patch.object(ui_state, "status", UIStatus.DISENGAGED),
              mock.patch.object(ui_state, "lat_status", lat_st),
              mock.patch.object(ui_state, "long_status", long_st),
              mock.patch.object(ui_state, "has_longitudinal_control", False),
              mock.patch.object(ui_state, "received_since_started", return_value=True),
              mock.patch.object(status_mod.rl, "get_time", return_value=t),
              mock.patch.object(hud_mod.rl, "draw_texture_pro", side_effect=lambda *args, out=wheel_draws: out.append(args)),
              mock.patch.object(li_mod.rl, "draw_texture_ex", side_effect=lambda *args, out=dial_draws: out.append(args)),
            ):
              hud.render_steering_wheel(rect)
              long_ind.render(rect)

          w_by_tex = {id(call[0]): _rgba(call[5]) for call in wheel_draws}
          d_by_tex = {id(call[0]): _rgba(call[4]) for call in dial_draws}

          self.assertEqual(w_by_tex[id(hud._txt_wheel)], (*w_rgb, w_a))
          if w_hl == 0:
            self.assertNotIn(id(hud._txt_wheel_highlight), w_by_tex)
          else:
            self.assertEqual(w_by_tex[id(hud._txt_wheel_highlight)], (255, 255, 255, w_hl))

          self.assertEqual(d_by_tex[id(long_ind._txt_speed_dial)], (*d_rgb, d_a))
          if d_hl == 0:
            self.assertNotIn(id(long_ind._txt_speed_dial_highlight), d_by_tex)
          else:
            self.assertEqual(d_by_tex[id(long_ind._txt_speed_dial_highlight)], (255, 255, 255, d_hl))

          # In Stock ACC mode, none of the alpha-long car/distance icons are blitted
          for icon_tex, _ in long_ind._icons:
            self.assertNotIn(id(icon_tex), d_by_tex)

    # Navigation top-icon hide fades dial & highlight to 0 and skips blits
    _, long_ind = _make_renderers()
    long_ind.set_should_draw(True)
    sm = _RenderSM({"selfdriveState": SimpleNamespace(personality=SimpleNamespace(raw=1))})
    t = 0.0
    for should_draw in (True, False):
      long_ind.set_should_draw(should_draw)
      for _ in range(90):
        t += 0.016
        sm.frame += 1
        draws = []
        with (
          mock.patch.object(ui_state, "started", True),
          mock.patch.object(ui_state, "sm", sm),
          mock.patch.object(ui_state, "long_status", UIStatus.ENGAGED),
          mock.patch.object(ui_state, "has_longitudinal_control", False),
          mock.patch.object(ui_state, "received_since_started", return_value=True),
          mock.patch.object(status_mod.rl, "get_time", return_value=t),
          mock.patch.object(li_mod.rl, "draw_texture_ex", side_effect=lambda *args, out=draws: out.append(args)),
        ):
          long_ind.render(rect)
      if should_draw:
        self.assertEqual(len(draws), 2)
      else:
        self.assertEqual(draws, [])

    # Openpilot-long mode keeps car/distance icons untinted white and skips dial blits
    _, long_ind = _make_renderers()
    long_ind.set_should_draw(True)
    long_ind.set_has_lead(True)
    sm = _RenderSM({"selfdriveState": SimpleNamespace(personality=SimpleNamespace(raw=1))})
    t = 0.0
    for _ in range(90):
      t += 0.016
      sm.frame += 1
      draws = []
      with (
        mock.patch.object(ui_state, "started", True),
        mock.patch.object(ui_state, "sm", sm),
        mock.patch.object(ui_state, "long_status", UIStatus.ENGAGED),
        mock.patch.object(ui_state, "has_longitudinal_control", True),
        mock.patch.object(ui_state, "received_since_started", return_value=True),
        mock.patch.object(status_mod.rl, "get_time", return_value=t),
        mock.patch.object(li_mod.rl, "draw_texture_ex", side_effect=lambda *args, out=draws: out.append(args)),
      ):
        long_ind.render(rect)
    d_by_tex = {id(call[0]): _rgba(call[4]) for call in draws}
    self.assertNotIn(id(long_ind._txt_speed_dial), d_by_tex)
    self.assertNotIn(id(long_ind._txt_speed_dial_highlight), d_by_tex)
    for icon_tex, _ in long_ind._icons:
      self.assertEqual(d_by_tex[id(icon_tex)][:3], (255, 255, 255))

    # HudRenderer._render steps _status unconditionally even when is_cruise_set=False
    hud, _ = _make_renderers(HudRendererSP)
    hud.is_cruise_set = False
    sm = SimpleNamespace(frame=1)
    with (
      mock.patch.object(ui_state, "sm", sm),
      mock.patch.object(ui_state, "status", UIStatus.ENGAGED),
      mock.patch.object(ui_state, "chestnut_state", ChestnutState.DISCONNECTED),
      mock.patch.object(ui_state, "blindspot", False),
      mock.patch.object(hud._torque_bar, "render"),
      mock.patch.object(hud.blind_spot_indicators, "render"),
    ):
      hud._render(rl.Rectangle(0, 0, 464, 240))
    self.assertEqual(hud._status._frame, 1)
    self.assertTrue(hud._status._weights.initialized)
    self.assertAlmostEqual(float(hud._status._weights.x[list(UIStatus).index(UIStatus.ENGAGED)]), 1.0)

    # Confirm exact DIMMED_ICON_ALPHA matches 82
    self.assertEqual(round(255 * DIMMED_ICON_ALPHA), 82)
    self.assertEqual(_rgba(ICON_WHITE), (255, 255, 255, 255))
    self.assertEqual(_rgba(ENGAGED_GREEN), (0, 255, 64, 255))

  def test_glow_highlight_texture_geometry_and_cache(self):
    assets_dir = Path(BASEDIR) / "openpilot" / "selfdrive" / "assets" / "icons_mici"
    for rel in ("longitudinal/speed_dial.png", "wheel.png"):
      p = assets_dir / rel
      self.assertGreater(p.stat().st_size, 200, f"LFS pointer not materialized: {p}")
      self.assertEqual(p.read_bytes()[:4], b"\x89PNG")

    captured: list[np.ndarray] = []

    def _capture_update(_tex, data):
      captured.append(np.array(data, copy=True))

    with (
      mock.patch.dict(gui_app._textures, {}, clear=True),
      mock.patch.object(gui_app, "_scale", 1.0),
      mock.patch.object(rl, "load_texture_from_image", side_effect=lambda _img: SimpleNamespace(id=1, width=0, height=0)),
      mock.patch.object(rl, "update_texture", side_effect=_capture_update),
      mock.patch.object(rl, "set_texture_filter") as mock_filter,
      mock.patch.object(rl, "set_texture_wrap") as mock_wrap,
    ):
      dial_tex = glow_highlight_texture(
        "icons_mici/longitudinal/speed_dial.png",
        (56, 48),
        center=(74.5 / 139, 72.5 / 119),
        radius=(64.5 / 139, 64.5 / 119),
        keep_aspect_ratio=False,
      )
      dial_rgba = captured[-1]
      self.assertEqual((dial_tex.width, dial_tex.height), (56, 48))
      self.assertEqual(dial_rgba.shape, (48, 56, 4))
      self.assertTrue(np.all(dial_rgba[..., :3] == 255))
      # Hub region around (74.5/139*56=30, 72.5/119*48=29) must exceed left/right/bottom rims
      hub_alpha = int(dial_rgba[29, 30, 3])
      left_rim_alpha = int(dial_rgba[29, 5:10, 3].max())
      right_rim_alpha = int(dial_rgba[29, 46:55, 3].max())
      bottom_right_alpha = int(dial_rgba[40:47, 42:52, 3].max())
      self.assertGreater(hub_alpha, 100)
      self.assertGreater(left_rim_alpha, 5)
      self.assertGreater(right_rim_alpha, 5)
      self.assertGreater(bottom_right_alpha, 5)
      self.assertEqual(int(dial_rgba[47, 0, 3]), 0)

      mock_filter.assert_called_with(dial_tex, rl.TextureFilter.TEXTURE_FILTER_BILINEAR)
      mock_wrap.assert_called_with(dial_tex, rl.TextureWrap.TEXTURE_WRAP_CLAMP)

      # Second call hits gui_app._textures cache without re-uploading
      dial_tex_2 = glow_highlight_texture(
        "icons_mici/longitudinal/speed_dial.png",
        (56, 48),
        center=(74.5 / 139, 72.5 / 119),
        radius=(64.5 / 139, 64.5 / 119),
        keep_aspect_ratio=False,
      )
      self.assertIs(dial_tex_2, dial_tex)
      self.assertEqual(len(captured), 1)

      # Wheel highlight keeps (52, 52) square logical dimensions
      wheel_tex = glow_highlight_texture("icons_mici/wheel.png", 52)
      wheel_rgba = captured[-1]
      self.assertEqual((wheel_tex.width, wheel_tex.height), (52, 52))
      self.assertEqual(wheel_rgba.shape, (52, 52, 4))

  def test_augmented_road_view_real_six_fade_wiring(self):
    fake_font = SimpleNamespace(texture=SimpleNamespace(id=1))
    with (
      mock.patch.object(CameraView, "__init__", return_value=None),
      mock.patch.object(arv, "BookmarkIcon"),
      mock.patch.object(arv, "NavigationPanel"),
      mock.patch.object(arv, "ModelRenderer"),
      mock.patch.object(arv, "AlertRenderer"),
      mock.patch.object(ui_state, "add_offroad_transition_callback"),
      mock.patch.object(gui_app, "texture", side_effect=_fake_texture),
      mock.patch.object(gui_app, "font", return_value=fake_font),
      mock.patch("openpilot.system.ui.lib.wrap_text.measure_text_cached", side_effect=_fake_measure),
      mock.patch("openpilot.system.ui.lib.text_measure.measure_text_cached", side_effect=_fake_measure),
      mock.patch("openpilot.system.ui.widgets.label.measure_text_cached", side_effect=_fake_measure),
      mock.patch("openpilot.system.ui.widgets.label.replace_emoji", side_effect=lambda text, _chars: (text, {})),
      mock.patch.object(hud_mod, "glow_highlight_texture", side_effect=_fake_glow),
      mock.patch.object(li_mod, "glow_highlight_texture", side_effect=_fake_glow),
      mock.patch.object(ds_mod, "glow_highlight_texture", side_effect=_fake_glow),
    ):
      view = AugmentedRoadView()
    view.frame = None
    view.available_streams = set()
    view.client = None
    view._target_client = None
    view._clients = {}
    view._rect = rl.Rectangle(0, 0, 536, 240)
    view._content_rect = rl.Rectangle(0, 0, 536, 240)

    fades = (
      view._status,
      view._confidence_ball._status,
      view._hud_renderer._status,
      view._hud_renderer._lat_status,
      view._hud_renderer._torque_bar._status,
      view._long_indicator._status,
    )
    self.assertTrue(all(isinstance(f, StatusFade) for f in fades))

    sm = SimpleNamespace(frame=7)
    with (
      mock.patch.object(ui_state, "sm", sm),
      mock.patch.object(ui_state, "status", UIStatus.DISENGAGED),
      mock.patch.object(ui_state, "lat_status", UIStatus.DISENGAGED),
      mock.patch.object(ui_state, "long_status", UIStatus.DISENGAGED),
      mock.patch.object(status_mod.rl, "get_time", return_value=1.0),
    ):
      view._render_left_panel(False, 0.0)
    for fade in (view._status, view._hud_renderer._status, view._hud_renderer._lat_status, view._long_indicator._status):
      self.assertEqual(fade._frame, 7)
      self.assertTrue(fade._weights.initialized)

    view._reset_unarmed_ui_state()
    for fade in fades:
      self.assertEqual(fade._frame, -1)
      self.assertFalse(fade._weights.initialized)
      self.assertEqual(fade._override_time, float("-inf"))

  def test_blinker_pause_state_matrix_and_isolation(self):
    D, O, E = UIStatus.DISENGAGED, UIStatus.OVERRIDE, UIStatus.ENGAGED
    S, M = OpenpilotState, MADSState
    cases = [
      # (name, ss_en, ss_st, mads_av, mads_en, mads_st, evts, has_evt, exp_lat, exp_long, exp_bp, exp_sd)
      ("armed", False, S.disabled, True, False, M.disabled, [], True, D, D, False, False),
      ("long_only", True, S.enabled, True, False, M.disabled, [], True, D, E, False, False),
      ("lat_only", False, S.disabled, True, True, M.enabled, [], True, O, D, True, False),
      ("lat_only_paused", False, S.disabled, True, True, M.paused, [], True, O, D, False, False),
      ("lat_only_overriding", False, S.disabled, True, True, M.overriding, [_evt(override_lat=True)], True, O, D, False, False),
      ("lat_only_soft_disabling", False, S.disabled, True, True, M.softDisabling, [], True, E, D, False, True),
      ("lon_and_lat", True, S.enabled, True, True, M.enabled, [], True, O, E, True, False),
      ("lon_and_lat_gas_override", True, S.overriding, True, True, M.enabled, [_evt(override_long=True)], True, O, O, True, False),
      ("lon_and_lat_steer_override", True, S.overriding, True, True, M.overriding, [_evt(override_lat=True)], True, O, E, False, False),
      ("lon_and_lat_soft_disabling", True, S.softDisabling, True, True, M.softDisabling, [], True, E, E, False, True),
      ("pre_enabled_mads_active", True, S.preEnabled, True, True, M.enabled, [], True, O, O, True, False),
      ("non_mads_enabled", True, S.enabled, False, False, M.disabled, [], True, O, E, True, False),
      ("non_mads_gas_only", True, S.overriding, False, False, M.disabled, [_evt(override_long=True)], True, O, O, True, False),
      ("non_mads_steer_only", True, S.overriding, False, False, M.disabled, [_evt(override_lat=True)], True, O, E, False, False),
      ("non_mads_no_events", True, S.overriding, False, False, M.disabled, [], False, O, O, False, False),
      ("non_mads_soft_disabling", True, S.softDisabling, False, False, M.disabled, [], True, E, E, False, True),
      ("non_mads_pre_enabled", True, S.preEnabled, False, False, M.disabled, [], True, O, O, False, False),
    ]

    for name, ss_en, ss_st, mads_av, mads_en, mads_st, evts, has_evt, exp_lat, exp_long, exp_bp, exp_sd in cases:
      with self.subTest(case=name):
        base = _make_ui_state()
        paused = _make_ui_state()
        paused.blinker_pause_lateral_control = True
        paused.blinker_min_lateral_control_speed = 20
        for st, blinker in ((base, False), (paused, True)):
          st.sm.data["selfdriveState"] = SimpleNamespace(enabled=ss_en, state=ss_st)
          st.sm.data["selfdriveStateSP"] = SimpleNamespace(mads=SimpleNamespace(available=mads_av, enabled=mads_en, state=mads_st))
          st.sm.data["onroadEvents"] = evts
          st.sm.recv_frame["onroadEvents"] = 11 if has_evt else 10
          st.sm.data["carState"] = SimpleNamespace(leftBlinker=blinker, rightBlinker=False, vEgo=5.0)
          st.sm.recv_frame["carState"] = 11
          with mock.patch.object(ui_state_mod.time, "monotonic", return_value=100.0):
            st._update_status()

        self.assertEqual(paused.lat_status, exp_lat)
        self.assertEqual(paused.long_status, exp_long)
        self.assertEqual(paused.lat_blinker_paused, exp_bp)
        self.assertEqual(paused.lat_soft_disabling, exp_sd)
        # Combined UI status and longitudinal status are 100% isolated from blinker pause
        self.assertEqual(paused.status, base.status)
        self.assertEqual(paused.long_status, base.long_status)

  def test_blinker_pause_differential_parity_and_params(self):
    # Differential parity against upstream BlinkerPauseLateral across imperial/metric, hazards, boundaries, delays, toggle-off
    for is_metric, min_speed, delay in ((False, 20, 0), (False, 20, 2), (True, 20, 2), (False, 30, 1)):
      with self.subTest(is_metric=is_metric, min_speed=min_speed, delay=delay):
        ref = BlinkerPauseLateral()
        ref.enabled = True
        ref.is_metric = is_metric
        ref.min_speed = min_speed
        ref.reengage_delay = delay
        ref.blinker_off_timer = 0.0

        st = _make_ui_state()
        st.reset_blinker_pause_lateral()
        st.blinker_pause_lateral_control = True
        st.is_metric = is_metric
        st.blinker_min_lateral_control_speed = min_speed
        st.blinker_lateral_reengage_delay = delay

        thresh = min_speed * (CV.KPH_TO_MS if is_metric else CV.MPH_TO_MS)
        dt = 0.01
        t = 10.0
        sequence = [
          # (enabled, left, right, v_ego, steps)
          (True, False, False, thresh - 1.0, 5),
          (True, True, True, thresh - 1.0, 5),      # hazards -> False
          (True, True, False, thresh, 5),           # exact threshold -> False (strict <)
          (True, True, False, thresh - 0.01, 10),   # just below threshold -> True
          (True, False, False, thresh - 0.01, 120), # countdown running (1.2 s)
          (False, False, False, thresh - 0.01, 20), # disabled mid-countdown -> False (retains timer)
          (True, False, False, thresh - 0.01, 120), # re-enabled -> finishes remaining countdown
          (True, False, True, thresh - 0.5, 10),    # right blinker below threshold -> True
          (True, False, True, thresh + 1.0, 250),   # speed crosses above threshold while signaling
        ]
        first = True
        for enabled, left, right, v_ego, steps in sequence:
          ref.enabled = enabled
          st.blinker_pause_lateral_control = enabled
          cs = SimpleNamespace(leftBlinker=left, rightBlinker=right, vEgo=v_ego)
          for _ in range(steps):
            if not first:
              t += dt
            first = False
            got = st.update_blinker_pause_lateral(cs, t)
            exp = ref.update(cs, DT_CTRL=dt)
            self.assertEqual(got, exp)

    # Real test-scoped Params seeding + update_params (ParamKeyType.INT via put_bool / put) and None-safe fallback
    p = Params()
    p.put_bool("BlinkerPauseLateralControl", True, block=True)
    p.put("BlinkerMinLateralControlSpeed", 35, block=True)
    p.put("BlinkerLateralReengageDelay", 3, block=True)
    st_p = _make_ui_state()
    st_p.params = p
    st_p._update_blinker_pause_params()
    self.assertTrue(st_p.blinker_pause_lateral_control)
    self.assertEqual(st_p.blinker_min_lateral_control_speed, 35)
    self.assertEqual(st_p.blinker_lateral_reengage_delay, 3)

    st_none = _make_ui_state()
    st_none.params = mock.MagicMock()
    st_none.params.get_bool.return_value = True
    st_none.params.get.return_value = None
    st_none._update_blinker_pause_params()
    self.assertEqual(st_none.blinker_min_lateral_control_speed, 20)
    self.assertEqual(st_none.blinker_lateral_reengage_delay, 0)

  def test_blinker_pause_non_ss_frames_prearm_cornering_and_ignition_reset(self):
    st = _make_ui_state()
    st.reset_blinker_pause_lateral()
    st.blinker_pause_lateral_control = True
    st.blinker_min_lateral_control_speed = 20
    st.blinker_lateral_reengage_delay = 2

    # 1. carState arrives BEFORE selfdriveState with blinker active -> blinker_dirty not dropped once selfdriveState arrives
    st.sm.recv_frame["selfdriveState"] = 10  # stale
    st.sm.recv_frame["carState"] = 11
    st.sm.updated = {"selfdriveState": False, "selfdriveStateSP": False, "onroadEvents": False}
    st.sm.data["selfdriveState"] = SimpleNamespace(enabled=False, state=OpenpilotState.disabled)
    st.sm.data["selfdriveStateSP"] = SimpleNamespace(mads=SimpleNamespace(available=True, enabled=True, state=MADSState.enabled))
    st.sm.data["onroadEvents"] = []
    st.sm.data["carState"] = SimpleNamespace(leftBlinker=True, rightBlinker=False, vEgo=4.0)
    with mock.patch.object(ui_state_mod.time, "monotonic", return_value=10.0):
      st._update_status()
    self.assertEqual(st.lat_status, UIStatus.DISENGAGED)

    # Next frame: selfdriveState becomes received_since_started without ss_updated -> blinker_dirty triggers update
    st.sm.frame = 12
    st.sm.recv_frame["selfdriveState"] = 12
    with mock.patch.object(ui_state_mod.time, "monotonic", return_value=10.02):
      st._update_status()
    self.assertEqual(st.lat_status, UIStatus.OVERRIDE)
    self.assertTrue(st.lat_blinker_paused)
    self.assertTrue(st._lat_override_from_blinker_only)

    # 2. Stalk turns off; countdown runs on non-ss_updated frames and restores ENGAGED on expiry
    st.sm.data["carState"] = SimpleNamespace(leftBlinker=False, rightBlinker=False, vEgo=4.0)
    st.sm.frame = 13
    with mock.patch.object(ui_state_mod.time, "monotonic", return_value=11.0):
      st._update_status()
    self.assertEqual(st.lat_status, UIStatus.OVERRIDE)
    st.sm.frame = 14
    with mock.patch.object(ui_state_mod.time, "monotonic", return_value=12.1):
      st._update_status()
    self.assertEqual(st.lat_status, UIStatus.ENGAGED)
    self.assertFalse(st.lat_blinker_paused)

    # 3. Pre-arming delay while ARMED (mads.enabled=False): wheel stays DISENGAGED, then LTA mid-delay shows OVERRIDE
    st.sm.frame = 15
    st.sm.updated["selfdriveStateSP"] = True
    st.sm.data["selfdriveStateSP"] = SimpleNamespace(mads=SimpleNamespace(available=True, enabled=False, state=MADSState.disabled))
    st.sm.data["carState"] = SimpleNamespace(leftBlinker=True, rightBlinker=False, vEgo=3.0)
    with mock.patch.object(ui_state_mod.time, "monotonic", return_value=20.0):
      st._update_status()
    self.assertEqual(st.lat_status, UIStatus.DISENGAGED)

    st.sm.frame = 16
    st.sm.updated["selfdriveStateSP"] = False
    st.sm.data["carState"] = SimpleNamespace(leftBlinker=False, rightBlinker=False, vEgo=3.0)
    with mock.patch.object(ui_state_mod.time, "monotonic", return_value=20.5):
      st._update_status()
    self.assertEqual(st.lat_status, UIStatus.DISENGAGED)

    st.sm.frame = 17
    st.sm.updated["selfdriveStateSP"] = True
    st.sm.data["selfdriveStateSP"] = SimpleNamespace(mads=SimpleNamespace(available=True, enabled=True, state=MADSState.enabled))
    with mock.patch.object(ui_state_mod.time, "monotonic", return_value=21.0):
      st._update_status()
    self.assertEqual(st.lat_status, UIStatus.OVERRIDE)
    self.assertTrue(st.lat_blinker_paused)

    # 4. Real 90-degree turn: >3 Nm torque override clears _lat_override_from_blinker_only, recovers after >=0.3 s
    st.sm.frame = 18
    st.sm.data["carState"] = SimpleNamespace(leftBlinker=True, rightBlinker=False, vEgo=4.0)
    st.sm.data["selfdriveStateSP"] = SimpleNamespace(mads=SimpleNamespace(available=True, enabled=True, state=MADSState.overriding))
    with mock.patch.object(ui_state_mod.time, "monotonic", return_value=30.0):
      st._update_status()
    self.assertEqual(st.lat_status, UIStatus.OVERRIDE)
    self.assertFalse(st.lat_blinker_paused)
    self.assertFalse(st._lat_override_from_blinker_only)

    # Release steering torque while still signaling: <0.3 s keeps False, >=0.3 s recovers True even with ss_updated=False
    st.sm.frame = 19
    st.sm.data["selfdriveStateSP"] = SimpleNamespace(mads=SimpleNamespace(available=True, enabled=True, state=MADSState.enabled))
    with mock.patch.object(ui_state_mod.time, "monotonic", return_value=30.15):
      st._update_status()
    self.assertTrue(st.lat_blinker_paused)
    self.assertFalse(st._lat_override_from_blinker_only)

    st.sm.frame = 20
    st.sm.updated["selfdriveStateSP"] = False
    with mock.patch.object(ui_state_mod.time, "monotonic", return_value=30.35):
      st._update_status()
    self.assertTrue(st._lat_override_from_blinker_only)

    # 5. Offroad + new ignition resets timer & ignores stale prior-drive carState
    st.started = False
    st.sm.frame = 21
    with mock.patch.object(ui_state_mod.time, "monotonic", return_value=31.0):
      st._update_status()
    self.assertEqual(st._blinker_pause_timer, 0.0)
    self.assertFalse(st._blinker_pause_active)
    self.assertFalse(st._lat_override_from_blinker_only)

    st.started = True
    st.sm.frame = 22
    with mock.patch.object(ui_state_mod.time, "monotonic", return_value=32.0):
      st._update_status()
    st.sm.frame = 23
    st.sm.recv_frame["selfdriveState"] = 23
    st.sm.recv_frame["selfdriveStateSP"] = 23
    st.sm.updated["selfdriveState"] = True
    st.sm.updated["selfdriveStateSP"] = True
    # carState recv_frame is still 11 (< _started_frame=22) -> must NOT trigger blinker pause
    with mock.patch.object(ui_state_mod.time, "monotonic", return_value=32.02):
      st._update_status()
    self.assertEqual(st.lat_status, UIStatus.ENGAGED)
    self.assertFalse(st.lat_blinker_paused)

  def test_blinker_pause_headless_rendering_hold_and_critical_wheel(self):
    hud, long_ind = _make_renderers()
    long_ind.set_should_draw(True)
    rect = rl.Rectangle(0, 0, 72, 240)

    class _RenderSM:
      def __init__(self):
        self.frame = 0
        self.data = {
          "carState": SimpleNamespace(steeringAngleDeg=0.0, vEgoCluster=0.0),
          "selfdriveState": SimpleNamespace(personality=SimpleNamespace(raw=1)),
          "controlsState": SimpleNamespace(lateralControlState=SimpleNamespace(which=lambda: "torqueState")),
          "carOutput": SimpleNamespace(actuatorsOutput=SimpleNamespace(torque=0.0)),
          "carControl": SimpleNamespace(latActive=False),
          "vehicleParameters": SimpleNamespace(roll=0.0),
        }

      def __getitem__(self, key: str):
        return self.data[key]

    sm = _RenderSM()
    t_now = [100.0]

    def step_render(lat_st, long_st, *, lat_bp=False, lat_sd=False, blinker_only=False, one_blinker=False, critical=False, frames=1, dt=0.016):
      wheel_draws: list = []
      dial_draws: list = []
      hud.set_wheel_critical_icon(critical)
      with (
        mock.patch.object(ui_state, "sm", sm),
        mock.patch.object(ui_state, "started", True),
        mock.patch.object(ui_state, "has_longitudinal_control", False),
        mock.patch.object(ui_state, "status", UIStatus.ENGAGED if long_st == UIStatus.ENGAGED else UIStatus.LAT_ONLY),
        mock.patch.object(ui_state, "lat_status", lat_st),
        mock.patch.object(ui_state, "long_status", long_st),
        mock.patch.object(ui_state, "lat_blinker_paused", lat_bp),
        mock.patch.object(ui_state, "lat_soft_disabling", lat_sd),
        mock.patch.object(ui_state, "_lat_override_from_blinker_only", blinker_only),
        mock.patch.object(ui_state, "one_blinker_active", one_blinker),
        mock.patch.object(ui_state, "received_since_started", return_value=True),
        mock.patch.object(status_mod.rl, "get_time", side_effect=lambda: t_now[0]),
        mock.patch.object(hud_mod.rl, "draw_texture_pro", side_effect=lambda *args: wheel_draws.append(args)),
        mock.patch.object(li_mod.rl, "draw_texture_ex", side_effect=lambda *args: dial_draws.append(args)),
      ):
        for _ in range(frames):
          sm.frame += 1
          t_now[0] += dt
          wheel_draws.clear()
          dial_draws.clear()
          hud._draw_steering_wheel(rect)
          long_ind._render(rect)
      w_map = {id(c[0]): _rgba(c[5]) for c in wheel_draws}
      d_map = {id(c[0]): _rgba(c[4]) for c in dial_draws}
      return (
        w_map.get(id(hud._txt_wheel)),
        w_map.get(id(hud._txt_wheel_highlight)),
        d_map.get(id(long_ind._txt_speed_dial)),
        d_map.get(id(long_ind._txt_speed_dial_highlight)),
      )

    # 1. LON_AND_LAT blinker pause: solid white wheel (0 glow) + green speed_dial (255 glow)
    w, wg, d, dg = step_render(UIStatus.OVERRIDE, UIStatus.ENGAGED, lat_bp=True, blinker_only=True, one_blinker=True, frames=90)
    self.assertEqual(w, (255, 255, 255, 255))
    self.assertIsNone(wg)
    self.assertEqual(d, (0, 255, 64, 255))
    self.assertEqual(dg, (255, 255, 255, 255))

    # 2. Stalk cancels (one_blinker=False): immediate fade starts on frame 1 (zero 0.3s hold!)
    w1, _, _, _ = step_render(UIStatus.ENGAGED, UIStatus.ENGAGED, lat_bp=False, blinker_only=True, one_blinker=False, frames=1)
    assert w1 is not None
    self.assertLess(w1[0], 255)  # already fading toward green on frame 1
    w_end, wg_end, _, _ = step_render(UIStatus.ENGAGED, UIStatus.ENGAGED, lat_bp=False, blinker_only=True, one_blinker=False, frames=90)
    self.assertEqual(w_end, (0, 255, 64, 255))
    self.assertEqual(wg_end, (255, 255, 255, 255))

    # 3. Speed-boundary bounce while one_blinker=True preserves 0.3s OVERRIDE_HOLD
    step_render(UIStatus.OVERRIDE, UIStatus.DISENGAGED, lat_bp=True, blinker_only=True, one_blinker=True, frames=90)
    w_hold, wg_hold, d_lat, dg_lat = step_render(
      UIStatus.ENGAGED, UIStatus.DISENGAGED, lat_bp=False, blinker_only=True, one_blinker=True, frames=5, dt=0.02
    )
    self.assertEqual(w_hold, (255, 255, 255, 255))  # still held white (< 0.3 s)
    self.assertIsNone(wg_hold)
    self.assertEqual(d_lat, (255, 255, 255, round(255 * DIMMED_ICON_ALPHA)))
    self.assertIsNone(dg_lat)

    # 4. Critical alert (FCW) during blinker pause -> WHEEL_ORANGE + 255 glow, and ZERO white flash on stalk cancel or softDisabling
    w_crit, wg_crit, _, _ = step_render(
      UIStatus.OVERRIDE, UIStatus.ENGAGED, lat_bp=True, blinker_only=True, one_blinker=True, critical=True, frames=90
    )
    self.assertEqual(w_crit, (WHEEL_ORANGE.r, WHEEL_ORANGE.g, WHEEL_ORANGE.b, 255))
    self.assertEqual(wg_crit, (255, 255, 255, 255))

    # Escalate to softDisabling while blinker is STILL ON: must stay bright orange every frame (no 300 ms white flash)
    for _ in range(10):
      w_sd, wg_sd, _, _ = step_render(
        UIStatus.ENGAGED, UIStatus.ENGAGED, lat_bp=False, lat_sd=True, blinker_only=True, one_blinker=True, critical=True, frames=1
      )
      assert w_sd is not None and wg_sd is not None
      self.assertEqual(w_sd[:3], (WHEEL_ORANGE.r, WHEEL_ORANGE.g, WHEEL_ORANGE.b))
      self.assertEqual(wg_sd[3], 255)

    # Stalk cancel mid-FCW: engaged + weight(OVERRIDE) == 1.0 continuously (zero white dip)
    step_render(UIStatus.OVERRIDE, UIStatus.ENGAGED, lat_bp=True, blinker_only=True, one_blinker=True, critical=True, frames=90)
    for _ in range(10):
      w_fcw, wg_fcw, _, _ = step_render(
        UIStatus.ENGAGED, UIStatus.ENGAGED, lat_bp=False, blinker_only=True, one_blinker=False, critical=True, frames=1
      )
      assert w_fcw is not None and wg_fcw is not None
      self.assertEqual(w_fcw[:3], (WHEEL_ORANGE.r, WHEEL_ORANGE.g, WHEEL_ORANGE.b))
      self.assertEqual(wg_fcw[3], 255)

    # 5. Real torque override release preserves full 0.3s OVERRIDE_HOLD and suppresses WHEEL_ORANGE as before
    w_ovr, wg_ovr, _, _ = step_render(
      UIStatus.OVERRIDE, UIStatus.ENGAGED, lat_bp=False, blinker_only=False, one_blinker=False, critical=True, frames=90
    )
    self.assertEqual(w_ovr, (255, 255, 255, 255))
    self.assertIsNone(wg_ovr)
    w_ovr_hold, _, _, _ = step_render(
      UIStatus.ENGAGED, UIStatus.ENGAGED, lat_bp=False, blinker_only=False, one_blinker=False, critical=False, frames=5, dt=0.02
    )
    self.assertEqual(w_ovr_hold, (255, 255, 255, 255))
    w_ovr_done, wg_ovr_done, _, _ = step_render(
      UIStatus.ENGAGED, UIStatus.ENGAGED, lat_bp=False, blinker_only=False, one_blinker=False, critical=False, frames=90, dt=0.02
    )
    self.assertEqual(w_ovr_done, (0, 255, 64, 255))
    self.assertEqual(wg_ovr_done, (255, 255, 255, 255))
