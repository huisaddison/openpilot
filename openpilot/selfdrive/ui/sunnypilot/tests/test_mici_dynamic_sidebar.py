"""
Copyright (c) 2021-, sunnypilot, and a number of other contributors.

This file is part of sunnypilot and is licensed under the MIT License.
See the LICENSE.md file in the root directory for more details.
"""

from types import SimpleNamespace
from unittest import mock

import numpy as np
import raylib_nb as rl

from openpilot.common.filter_simple import FirstOrderFilter
from openpilot.common.test import OpenpilotTestCase
from openpilot.common.transformations.camera import DEVICE_CAMERAS, view_frame_from_device_frame
from openpilot.common.transformations.orientation import rot_from_euler
from openpilot.selfdrive.ui.mici.onroad import SIDE_PANEL_WIDTH, augmented_road_view as arv, confidence_ball as cb_mod
from openpilot.selfdrive.ui.mici.onroad.augmented_road_view import AugmentedRoadView, LEFT_COLUMN_WIDTH
from openpilot.selfdrive.ui.mici.onroad.cameraview import CameraView
from openpilot.selfdrive.ui.mici.onroad.confidence_ball import ConfidenceBall
from openpilot.selfdrive.ui.mici.onroad.navigation import PANEL_WIDTH
from openpilot.selfdrive.ui.mici.onroad.status import StatusFade
from openpilot.selfdrive.ui.sunnypilot.ui_state import MADSState
from openpilot.selfdrive.ui.ui_state import UIState, UIStatus, ui_state
from openpilot.system.ui.lib.application import gui_app


class _FakeSM:
  def __init__(
    self,
    *,
    cruise_available: bool = False,
    enabled: bool = False,
    mads_enabled: bool = False,
    v_ego: float = 0.0,
    calib_frame: int = 1,
    frame: int = 10,
  ) -> None:
    self.frame = frame
    self.recv_frame = {"extrinsicsCalibration": calib_frame}
    self.updated = {"extrinsicsCalibration": False}
    self.valid = {"extrinsicsCalibration": False}
    self.seen = {"narrowRoadCameraState": False, "deviceState": False}
    self._data = {
      "carState": SimpleNamespace(
        cruiseState=SimpleNamespace(available=cruise_available),
        vEgo=v_ego,
      ),
      "selfdriveState": SimpleNamespace(enabled=enabled),
      "selfdriveStateSP": SimpleNamespace(mads=SimpleNamespace(enabled=mads_enabled)),
      "carParams": SimpleNamespace(openpilotLongitudinalControl=False),
      "modelV2": SimpleNamespace(
        meta=SimpleNamespace(disengagePredictions=SimpleNamespace(brakeDisengageProbs=[0.0], steerOverrideProbs=[0.0]))
      ),
    }

  def __getitem__(self, key: str):
    return self._data[key]


def _make_view(screen_w: float = 536.0, screen_h: float = 240.0) -> AugmentedRoadView:
  dt = 1 / gui_app.target_fps
  view = object.__new__(AugmentedRoadView)
  view._rect = rl.Rectangle(0, 0, screen_w, screen_h)
  view._content_rect = rl.Rectangle(0, 0, screen_w, screen_h)
  view._matrix_cache_key = None
  view._cached_matrix = None
  view.device_camera = DEVICE_CAMERAS["mici", "os04c10"]
  view._stream_type = arv.NARROW_ROAD_CAM
  view.frame = None
  view.available_streams = set()
  view.client = None
  view._target_client = None
  view._clients = {}
  view.view_from_calib = view_frame_from_device_frame.copy()
  view.view_from_wide_calib = view_frame_from_device_frame.copy()
  view._show_navigation = False
  view._side_panel = 0
  view._side_panel_filter = FirstOrderFilter(0.0, 0.1, dt)

  view._fade_texture = SimpleNamespace(width=536, height=240)
  view._bookmark_icon = mock.Mock()
  view._navigation = mock.Mock()
  view._model_renderer = mock.Mock()
  view._model_renderer.has_lead = False

  torque_bar = mock.Mock()
  torque_bar._status = StatusFade(0.1)
  torque_bar._torque_filter = FirstOrderFilter(0.0, 0.1, dt)
  torque_bar._torque_line_alpha_filter = FirstOrderFilter(0.0, 0.1, dt)

  view._hud_renderer = mock.Mock()
  view._hud_renderer._status = StatusFade(0.1)
  view._hud_renderer._lat_status = StatusFade(0.1, lambda: ui_state.lat_status)
  view._hud_renderer._wheel_critical_filter = FirstOrderFilter(0.0, 0.1, dt)
  view._hud_renderer._wheel_angle_filter = FirstOrderFilter(0.0, 0.1, dt)
  view._hud_renderer._torque_bar = torque_bar
  view._hud_renderer.drawing_top_icons.return_value = False

  view._long_indicator = mock.Mock()
  view._long_indicator._status = StatusFade(0.1, lambda: ui_state.long_status)
  view._long_indicator._alpha_filter = FirstOrderFilter(np.zeros(2), 0.05, dt)
  view._long_indicator._lit_filters = [FirstOrderFilter(0.0, 0.1, dt) for _ in range(4)]

  view._alert_renderer = mock.Mock()
  view._alert_renderer.will_render.return_value = (None, True)

  view._driver_state_renderer = mock.Mock()
  view._driver_state_renderer.rect = rl.Rectangle(0, 0, 60, 60)
  view._driver_state_renderer._fade_filter = FirstOrderFilter(0.0, 0.1, dt)
  view._driver_state_renderer._color_fade_filter = FirstOrderFilter(1.0, 0.1, dt)
  view._driver_state_renderer._warning_filter = FirstOrderFilter(0.0, 0.1, dt)
  view._driver_state_renderer._warning = False
  view._driver_state_renderer._awareness_unfull = False

  view._status = StatusFade(0.1)
  view._offroad_label = mock.Mock()
  view._offroad_sublabel = mock.Mock()
  view._offroad_sublabel.text = "to use openpilot"
  view._offroad_label.get_content_height.return_value = 46
  view._offroad_sublabel.get_content_height.return_value = 40

  ball = object.__new__(ConfidenceBall)
  ball._rect = rl.Rectangle(0, 0, screen_w, screen_h)
  ball._parent_rect = None
  ball._enabled = False
  ball._is_visible = True
  ball._Widget__was_awake = True
  ball._click_release_time = None
  ball._confidence_filter = FirstOrderFilter(0.0, 0.5, dt)
  ball._alpha_filter = FirstOrderFilter(1.0, 0.05, dt)
  ball._status = StatusFade(0.1)
  ball._hidden = False
  ball.get_animate_status_probs = lambda: [0.0]
  ball.set_hidden(True, instant=True)
  view._confidence_ball = ball
  return view


def _compute_camera_dst_rect(content_rect: rl.Rectangle, mat: np.ndarray) -> tuple[float, float, float, float]:
  scale_x = content_rect.width * mat[0, 0]
  scale_y = content_rect.height * mat[1, 1]
  x_offset = content_rect.x + (content_rect.width - scale_x) / 2 + mat[0, 2] * content_rect.width / 2
  y_offset = content_rect.y + (content_rect.height - scale_y) / 2 + mat[1, 2] * content_rect.height / 2
  return (float(x_offset), float(y_offset), float(scale_x), float(scale_y))


def _assert_rect_equal(test: OpenpilotTestCase, actual: rl.Rectangle, expected: tuple[float, float, float, float]) -> None:
  test.assertEqual((actual.x, actual.y, actual.width, actual.height), expected)


class TestMiciDynamicSidebar(OpenpilotTestCase):
  def test_init_hides_ball_and_registers_offroad_callback(self):
    callbacks = []
    with (
      mock.patch.object(CameraView, "__init__", return_value=None),
      mock.patch.object(arv, "BookmarkIcon"),
      mock.patch.object(arv, "NavigationPanel"),
      mock.patch.object(arv, "ModelRenderer"),
      mock.patch.object(arv, "HudRenderer"),
      mock.patch.object(arv, "LongIndicator"),
      mock.patch.object(arv, "AlertRenderer"),
      mock.patch.object(arv, "DriverStateRenderer"),
      mock.patch.object(arv, "UnifiedLabel"),
      mock.patch.object(gui_app, "texture", return_value=SimpleNamespace(width=476, height=240)),
      mock.patch.object(ui_state, "add_offroad_transition_callback", side_effect=callbacks.append),
    ):
      view = AugmentedRoadView()
      view._navigation = mock.Mock()
      view.frame = None
      view.available_streams = set()
      view.client = None
      view._target_client = None
      view._clients = {}

    self.assertEqual(view._side_panel, 0)
    self.assertEqual(view._side_panel_filter.x, 0.0)
    self.assertTrue(view._confidence_ball._hidden)
    self.assertEqual(view._confidence_ball._alpha_filter.x, 0.0)
    self.assertTrue(view._confidence_ball._alpha_filter.initialized)
    self.assertEqual(callbacks, [view._reset_unarmed_ui_state])

  def test_confidence_ball_instant_hide_and_status_decay_when_hidden(self):
    ball = object.__new__(ConfidenceBall)
    dt = 1 / gui_app.target_fps
    ball._rect = rl.Rectangle(0, 0, 536, 240)
    ball._alpha_filter = FirstOrderFilter(1.0, 0.05, dt, initialized=False)
    ball._confidence_filter = FirstOrderFilter(0.9, 0.5, dt)
    ball._status = StatusFade(0.1)
    ball._hidden = False

    ball.set_hidden(True)
    self.assertTrue(ball._hidden)
    self.assertEqual(ball._alpha_filter.x, 1.0)
    self.assertFalse(ball._alpha_filter.initialized)

    ball.set_hidden(True, instant=True)
    self.assertTrue(ball._hidden)
    self.assertEqual(ball._alpha_filter.x, 0.0)
    self.assertTrue(ball._alpha_filter.initialized)

    ball.set_hidden(False, instant=True)
    self.assertFalse(ball._hidden)
    self.assertEqual(ball._alpha_filter.x, 1.0)

    # Seed StatusFade at 100% ENGAGED, then disarm and render past alpha < 1e-2
    sm = _FakeSM(frame=1)
    with mock.patch.object(ui_state, "sm", sm), mock.patch.object(ui_state, "status", UIStatus.ENGAGED):
      for i in range(60):
        sm.frame = i + 1
        ball._status.weight(UIStatus.ENGAGED)
      self.assertGreater(ball._status.weight(UIStatus.ENGAGED), 0.99)

    ball.set_hidden(True)
    draw_calls = []
    with (
      mock.patch.object(ui_state, "sm", sm),
      mock.patch.object(ui_state, "status", UIStatus.DISENGAGED),
      mock.patch.object(cb_mod, "draw_circle_gradient", side_effect=lambda *args: draw_calls.append(args)),
    ):
      for i in range(60):
        sm.frame = 100 + i
        ball._render(ball._rect)

    # Early frames draw with fading alpha; once alpha < 1e-2 drawing stops, yet StatusFade keeps decaying
    self.assertGreater(len(draw_calls), 0)
    self.assertLess(len(draw_calls), 25)
    self.assertLess(ball._alpha_filter.x, 1e-2)
    self.assertLess(ball._status.weight(UIStatus.ENGAGED), 0.01)
    self.assertGreater(ball._status.weight(UIStatus.DISENGAGED), 0.99)

  def test_is_system_armed_state_matrix(self):
    view = _make_view()

    cases = [
      ("offroad_stale_data", False, UIStatus.DISENGAGED, {"carState", "selfdriveState", "selfdriveStateSP"}, True, True, True, False),
      ("onroad_pre_receive_stale", True, UIStatus.DISENGAGED, set(), True, True, True, False),
      ("onroad_off", True, UIStatus.DISENGAGED, {"carState", "selfdriveState", "selfdriveStateSP"}, False, False, False, False),
      ("onroad_armed", True, UIStatus.DISENGAGED, {"carState", "selfdriveState", "selfdriveStateSP"}, True, False, False, True),
      ("onroad_lat_only", True, UIStatus.LAT_ONLY, {"carState", "selfdriveState", "selfdriveStateSP"}, True, False, True, True),
      ("onroad_lon_and_lat", True, UIStatus.ENGAGED, {"carState", "selfdriveState", "selfdriveStateSP"}, True, True, True, True),
      ("onroad_override_status", True, UIStatus.OVERRIDE, set(), False, False, False, True),
      ("onroad_enabled_only", True, UIStatus.DISENGAGED, {"selfdriveState"}, False, True, False, True),
      ("onroad_mads_enabled_only", True, UIStatus.DISENGAGED, {"selfdriveStateSP"}, False, False, True, True),
    ]

    for name, started, status, received, cruise_avail, enabled, mads_enabled, expected in cases:
      with self.subTest(name=name):
        sm = _FakeSM(cruise_available=cruise_avail, enabled=enabled, mads_enabled=mads_enabled)
        with (
          mock.patch.object(ui_state, "started", started),
          mock.patch.object(ui_state, "status", status),
          mock.patch.object(ui_state, "sm", sm),
          mock.patch.object(ui_state, "received_since_started", side_effect=lambda svc, r=received: svc in r),
        ):
          self.assertEqual(view._is_system_armed(), expected)

  def test_ui_state_ignores_stale_selfdrive_state_sp_before_received(self):
    state = object.__new__(UIState)
    state.started = True
    state._started_prev = True
    state._started_frame = 10
    state.status = UIStatus.DISENGAGED
    state.lat_status = UIStatus.DISENGAGED
    state.long_status = UIStatus.DISENGAGED
    state._engaged_prev = False
    state._engaged_transition_callbacks = []
    state._offroad_transition_callbacks = []
    class _SubSM:
      def __init__(self):
        self.frame = 11
        self.recv_frame = {
          "selfdriveState": 4,    # stale from previous drive (< _started_frame)
          "selfdriveStateSP": 5,  # stale from previous drive (< _started_frame)
          "onroadEvents": 5,      # stale from previous drive (< _started_frame)
        }
        self.updated = {"selfdriveState": True, "selfdriveStateSP": False, "onroadEvents": False}
        self.ss_enabled = True

      def __getitem__(self, key: str):
        return {
          "selfdriveState": SimpleNamespace(state=arv.OpState.disabled, enabled=self.ss_enabled),
          "selfdriveStateSP": SimpleNamespace(mads=SimpleNamespace(available=True, enabled=True, state=MADSState.enabled)),
          "onroadEvents": [SimpleNamespace(overrideLongitudinal=True, overrideLateral=False)],
        }[key]

    state.sm = _SubSM()
    # Before selfdriveState arrives, even stale selfdriveState.enabled=True must not report engaged
    self.assertFalse(state.engaged)

    # Once selfdriveState arrives (disabled) while selfdriveStateSP is still stale, stay DISENGAGED
    state.sm.recv_frame["selfdriveState"] = 11
    state.sm.ss_enabled = False
    state._update_status()
    self.assertEqual(state.status, UIStatus.DISENGAGED)
    self.assertEqual(state.lat_status, UIStatus.DISENGAGED)
    self.assertEqual(state.long_status, UIStatus.DISENGAGED)
    self.assertFalse(state.engaged)

    # Once selfdriveStateSP arrives in this drive (even with stale overrideLongitudinal event), LAT_ONLY is recognized
    state.sm.recv_frame["selfdriveStateSP"] = 12
    state._update_status()
    self.assertEqual(state.status, UIStatus.LAT_ONLY)
    self.assertEqual(state.lat_status, UIStatus.ENGAGED)
    self.assertEqual(state.long_status, UIStatus.DISENGAGED)
    self.assertTrue(state.engaged)

  def test_offroad_resets_status_fade_and_child_filters(self):
    view = _make_view()
    view._side_panel = SIDE_PANEL_WIDTH
    view._side_panel_filter.x = 1.0
    view._confidence_ball.set_hidden(False, instant=True)
    view._confidence_ball._confidence_filter.x = 0.85
    view._hud_renderer._wheel_critical_filter.x = 0.9
    view._hud_renderer._wheel_angle_filter.x = 1.0
    view._hud_renderer._torque_bar._torque_filter.x = 0.6
    view._hud_renderer._torque_bar._torque_line_alpha_filter.x = 1.0
    view._long_indicator._alpha_filter.x[:] = 1.0
    for filt in view._long_indicator._lit_filters:
      filt.x = 1.0
    view._driver_state_renderer._fade_filter.x = 1.0
    view._driver_state_renderer._color_fade_filter.x = 0.0
    view._driver_state_renderer._warning_filter.x = 1.0

    fades = (
      view._status,
      view._confidence_ball._status,
      view._hud_renderer._status,
      view._hud_renderer._lat_status,
      view._hud_renderer._torque_bar._status,
      view._long_indicator._status,
    )
    sm = _FakeSM(frame=5)
    with (
      mock.patch.object(ui_state, "sm", sm),
      mock.patch.object(ui_state, "status", UIStatus.ENGAGED),
      mock.patch.object(ui_state, "lat_status", UIStatus.ENGAGED),
      mock.patch.object(ui_state, "long_status", UIStatus.ENGAGED),
    ):
      for fade in fades:
        fade.weight(UIStatus.ENGAGED)

    with (
      mock.patch.object(ui_state, "started", False),
      mock.patch.object(arv.rl, "draw_rectangle_rec") as mock_rect,
    ):
      view._render(view._rect)

    self.assertEqual(view._side_panel, 0)
    self.assertEqual(view._side_panel_filter.x, 0.0)
    self.assertTrue(view._confidence_ball._hidden)
    self.assertEqual(view._confidence_ball._alpha_filter.x, 0.0)
    self.assertEqual(view._confidence_ball._confidence_filter.x, 0.0)
    self.assertEqual(view._hud_renderer._wheel_critical_filter.x, 0.0)
    self.assertEqual(view._hud_renderer._wheel_angle_filter.x, 0.0)
    self.assertEqual(view._hud_renderer._torque_bar._torque_filter.x, 0.0)
    self.assertEqual(view._hud_renderer._torque_bar._torque_line_alpha_filter.x, 0.0)
    np.testing.assert_array_equal(view._long_indicator._alpha_filter.x, np.zeros(2))
    self.assertTrue(all(f.x == 0.0 for f in view._long_indicator._lit_filters))
    self.assertEqual(view._driver_state_renderer._fade_filter.x, 0.0)
    self.assertEqual(view._driver_state_renderer._color_fade_filter.x, 1.0)
    self.assertEqual(view._driver_state_renderer._warning_filter.x, 0.0)
    view._hud_renderer.set_wheel_critical_icon.assert_called_once_with(False)
    view._driver_state_renderer.set_warning.assert_called_once_with(False)

    for fade in fades:
      self.assertFalse(fade._weights.initialized)
      self.assertEqual(fade._frame, -1)

    _assert_rect_equal(self, mock_rect.call_args[0][0], (0, 0, 536, 240))
    self.assertIs(mock_rect.call_args[0][1], arv.rl.BLACK)
    view._driver_state_renderer.render.assert_not_called()
    view._long_indicator.render.assert_not_called()
    view._hud_renderer.render_steering_wheel.assert_not_called()
    _assert_rect_equal(self, view._offroad_label.render.call_args[0][0], (8, 8, 520, 46))
    _assert_rect_equal(self, view._offroad_sublabel.render.call_args[0][0], (8, 62, 520, 40))

    # Empty sublabel path renders label across full inner rect
    view._offroad_sublabel.text = ""
    view._offroad_label.render.reset_mock()
    with mock.patch.object(ui_state, "started", False), mock.patch.object(arv.rl, "draw_rectangle_rec"):
      view._render(view._rect)
    _assert_rect_equal(self, view._offroad_label.render.call_args[0][0], (8, 8, 520, 224))

  def test_smooth_sidebar_slide_fade_overlay_and_alerts(self):
    view = _make_view()
    received = {"carState", "selfdriveState", "selfdriveStateSP"}
    scissors: list[tuple[str, tuple[int, int, int, int] | None]] = []
    ball_draws: list[tuple] = []
    frame_counter = 0

    def _begin_scissor(x: int, y: int, w: int, h: int) -> None:
      scissors.append(("begin", (x, y, w, h)))

    def _end_scissor() -> None:
      scissors.append(("end", None))

    def _step(cruise_avail: bool, status: UIStatus = UIStatus.DISENGAGED, nav: bool = False, alert=None, always_on_dm: bool = False):
      nonlocal frame_counter
      frame_counter += 1
      sm = _FakeSM(
        cruise_available=cruise_avail,
        enabled=(status == UIStatus.ENGAGED),
        mads_enabled=(status in (UIStatus.LAT_ONLY, UIStatus.ENGAGED)),
        frame=frame_counter,
      )
      view._alert_renderer.will_render.return_value = (alert, alert is None)
      scissors.clear()
      ball_draws.clear()
      lat_status = UIStatus.ENGAGED if status in (UIStatus.LAT_ONLY, UIStatus.ENGAGED) else UIStatus.DISENGAGED
      long_status = UIStatus.ENGAGED if status in (UIStatus.LONG_ONLY, UIStatus.ENGAGED) else UIStatus.DISENGAGED
      with (
        mock.patch.object(ui_state, "started", True),
        mock.patch.object(ui_state, "status", status),
        mock.patch.object(ui_state, "lat_status", lat_status),
        mock.patch.object(ui_state, "long_status", long_status),
        mock.patch.object(ui_state, "sm", sm),
        mock.patch.object(ui_state, "always_on_dm", always_on_dm),
        mock.patch.object(ui_state, "navigation_enabled", nav),
        mock.patch.object(ui_state, "nav_destination_set", nav),
        mock.patch.object(ui_state, "received_since_started", side_effect=lambda svc: svc in received),
        mock.patch.object(CameraView, "_render", return_value=None),
        mock.patch.object(cb_mod, "draw_circle_gradient", side_effect=lambda *args: ball_draws.append(args)),
        mock.patch.object(arv.rl, "begin_scissor_mode", side_effect=_begin_scissor),
        mock.patch.object(arv.rl, "end_scissor_mode", side_effect=_end_scissor),
        mock.patch.object(arv.rl, "draw_texture_ex") as mock_tex_ex,
        mock.patch.object(arv.rl, "draw_texture_pro") as mock_tex_pro,
        mock.patch.object(arv.rl, "draw_rectangle_rounded_lines_ex"),
        mock.patch.object(arv.rl, "draw_rectangle_rec") as mock_draw_rect,
      ):
        view._render(view._rect)
      self.assertEqual(sum(1 for op, _ in scissors if op == "begin"), sum(1 for op, _ in scissors if op == "end"))
      return mock_tex_ex, mock_tex_pro, mock_draw_rect, list(scissors), list(ball_draws)

    # Start in OFF: full width 536x240, centered 1:1 draw_texture_ex (fade_x == 0), no left panel, no ball draw
    tex_ex, tex_pro, draw_rect, sc, draws = _step(False)
    self.assertEqual(view._side_panel, 0)
    _assert_rect_equal(self, view._content_rect, (0, 0, 536, 240))
    self.assertEqual(draws, [])
    tex_pro.assert_not_called()
    self.assertIs(tex_ex.call_args[0][0], view._fade_texture)
    self.assertEqual((tex_ex.call_args[0][1].x, tex_ex.call_args[0][1].y), (0, 0))
    self.assertEqual(tex_ex.call_args[0][2], 0.0)
    self.assertEqual(tex_ex.call_args[0][3], 1.0)
    self.assertIs(tex_ex.call_args[0][4], arv.rl.WHITE)
    draw_rect.assert_not_called()
    view._driver_state_renderer.render.assert_not_called()
    view._hud_renderer.render_steering_wheel.assert_not_called()
    self.assertEqual(len(sc), 2)

    # Transition OFF -> ARMED: monotonic non-decreasing widths, scissor clip, black backing, sliding widget rects
    widths = []
    saw_mid_clip = False
    for _ in range(60):
      tex_ex, tex_pro, draw_rect, sc, draws = _step(True)
      widths.append(view._side_panel)
      tex_pro.assert_not_called()
      expected_fade_x = round(view._side_panel + ((536 - view._side_panel) - 536) / 2)
      self.assertEqual((tex_ex.call_args[0][1].x, tex_ex.call_args[0][1].y), (expected_fade_x, 0))
      if 0 < view._side_panel < SIDE_PANEL_WIDTH:
        self.assertEqual(len(sc), 4)
        self.assertEqual(sc[2][1], (0, 0, view._side_panel, 240))
        _assert_rect_equal(self, draw_rect.call_args[0][0], (0, 0, view._side_panel, 240))
        self.assertIs(draw_rect.call_args[0][1], arv.rl.BLACK)
        expected_left_x = view._side_panel - SIDE_PANEL_WIDTH
        wheel_rect = view._hud_renderer.render_steering_wheel.call_args[0][0]
        long_rect = view._long_indicator.render.call_args[0][0]
        _assert_rect_equal(self, wheel_rect, (expected_left_x, 0, SIDE_PANEL_WIDTH, 240))
        _assert_rect_equal(self, long_rect, (expected_left_x, 0, SIDE_PANEL_WIDTH, 240))
        dm_x, dm_y = view._driver_state_renderer.set_position.call_args[0]
        self.assertEqual((dm_x, dm_y), (expected_left_x + (SIDE_PANEL_WIDTH - 60) / 2, 6))
        saw_mid_clip = True

    self.assertTrue(saw_mid_clip)
    self.assertEqual(widths, sorted(widths))
    self.assertEqual(widths[-1], SIDE_PANEL_WIDTH)
    self.assertEqual(view._side_panel_filter.x, 1.0)
    _assert_rect_equal(self, view._content_rect, (72, 0, 464, 240))
    self.assertEqual((tex_ex.call_args[0][1].x, tex_ex.call_args[0][1].y), (36, 0))
    self.assertGreater(len(draws), 0)
    self.assertGreater(draws[0][5], 0.99)
    _, _, _, sc, _ = _step(True)
    self.assertEqual(len(sc), 2)

    # Alert in ARMED hides ConfidenceBall while keeping sidebar visible
    alert = SimpleNamespace(
      status=arv.log.SelfdriveState.AlertStatus.userPrompt,
      alert_type="steerRequired/warning",
      visual_alert=arv.VisualAlert.steerRequired,
    )
    _, _, _, _, draws = _step(True, alert=alert)
    self.assertEqual(view._side_panel, SIDE_PANEL_WIDTH)
    self.assertTrue(view._confidence_ball._hidden)

    # Transition ARMED -> OFF: monotonic non-increasing widths, ball hides
    down_widths = []
    for _ in range(60):
      _step(False)
      down_widths.append(view._side_panel)
    self.assertEqual(down_widths, sorted(down_widths, reverse=True))
    self.assertTrue(any(0 < w < SIDE_PANEL_WIDTH for w in down_widths))
    self.assertEqual(down_widths[-1], 0)
    self.assertEqual(view._side_panel_filter.x, 0.0)
    self.assertTrue(view._confidence_ball._hidden)

    # Fallback: when _fade_texture is narrower than _content_rect, draw_texture_pro stretches it
    view._fade_texture = SimpleNamespace(width=476, height=240)
    tex_ex, tex_pro, _, _, _ = _step(False)
    tex_ex.assert_not_called()
    self.assertIs(tex_pro.call_args[0][0], view._fade_texture)
    _assert_rect_equal(self, tex_pro.call_args[0][1], (0, 0, 476, 240))
    _assert_rect_equal(self, tex_pro.call_args[0][2], (0, 0, 536, 240))
    self.assertEqual((tex_pro.call_args[0][3].x, tex_pro.call_args[0][3].y), (0, 0))
    self.assertEqual(tex_pro.call_args[0][4], 0.0)
    self.assertIs(tex_pro.call_args[0][5], arv.rl.WHITE)
    view._fade_texture = SimpleNamespace(width=536, height=240)

    # Alert in OFF suppresses navigation, keeps full 536px width and hidden ball
    tex_ex, tex_pro, _, _, draws = _step(False, nav=True, alert=alert)
    self.assertFalse(view._show_navigation)
    _assert_rect_equal(self, view._content_rect, (0, 0, 536, 240))
    tex_pro.assert_not_called()
    self.assertEqual((tex_ex.call_args[0][1].x, tex_ex.call_args[0][1].y), (0, 0))
    self.assertEqual(draws, [])

    # Direct LAT_ONLY -> OFF and ENGAGED -> OFF decay real StatusFade & child warning/critical filters cleanly
    for engaged_status in (UIStatus.LAT_ONLY, UIStatus.ENGAGED):
      with self.subTest(disarm_from=engaged_status):
        def _hud_step(_rect):
          view._hud_renderer._status.weight(UIStatus.DISENGAGED)
          view._hud_renderer._lat_status.weight(UIStatus.DISENGAGED)
          view._hud_renderer._wheel_critical_filter.update(0.0)

        def _dm_step():
          view._driver_state_renderer._warning_filter.update(view._driver_state_renderer._warning)
          view._driver_state_renderer._color_fade_filter.update(
            0.0 if view._driver_state_renderer._awareness_unfull or view._driver_state_renderer._warning else 1.0
          )

        view._hud_renderer.render_steering_wheel.side_effect = _hud_step
        view._long_indicator.render.side_effect = lambda _rect: view._long_indicator._status.weight(UIStatus.DISENGAGED)
        view._driver_state_renderer.render.side_effect = _dm_step
        for _ in range(60):
          _step(True, status=engaged_status)
        self.assertEqual(view._side_panel, SIDE_PANEL_WIDTH)
        engaged_idx = list(UIStatus).index(engaged_status)
        axis_engaged_idx = list(UIStatus).index(UIStatus.ENGAGED)
        lat_only_idx = list(UIStatus).index(UIStatus.LAT_ONLY)
        disengaged_idx = list(UIStatus).index(UIStatus.DISENGAGED)
        self.assertGreater(view._status._weights.x[engaged_idx], 0.99)
        self.assertGreater(view._hud_renderer._status._weights.x[engaged_idx], 0.99)
        self.assertGreater(view._hud_renderer._lat_status._weights.x[axis_engaged_idx], 0.99)
        if engaged_status == UIStatus.LAT_ONLY:
          self.assertGreater(view._long_indicator._status._weights.x[disengaged_idx], 0.99)
        else:
          self.assertGreater(view._long_indicator._status._weights.x[axis_engaged_idx], 0.99)
        view._hud_renderer._wheel_critical_filter.x = 1.0
        view._driver_state_renderer._warning_filter.x = 1.0
        view._driver_state_renderer._color_fade_filter.x = 0.0
        view._driver_state_renderer._warning = False

        for _ in range(60):
          _step(False, status=UIStatus.DISENGAGED)

        view._hud_renderer.render_steering_wheel.side_effect = None
        view._long_indicator.render.side_effect = None
        view._driver_state_renderer.render.side_effect = None
        self.assertEqual(view._side_panel, 0)
        for fade in (
          view._status,
          view._confidence_ball._status,
          view._hud_renderer._status,
          view._hud_renderer._lat_status,
          view._long_indicator._status,
        ):
          self.assertLess(fade._weights.x[axis_engaged_idx], 0.01)
          self.assertLess(fade._weights.x[lat_only_idx], 0.01)
          self.assertGreater(fade._weights.x[disengaged_idx], 0.99)
        self.assertLess(view._hud_renderer._wheel_critical_filter.x, 0.01)
        self.assertLess(view._driver_state_renderer._warning_filter.x, 0.01)
        self.assertGreater(view._driver_state_renderer._color_fade_filter.x, 0.99)

    # Navigation mode toggling mid-slide (False -> True and True -> False while 0 < panel_progress < 1)
    view._side_panel_filter.x = 0.5
    tex_ex, tex_pro, draw_rect, sc, _ = _step(True, nav=True)
    self.assertEqual(view._side_panel, 0)
    _assert_rect_equal(self, view._content_rect, (0, 0, 536 - PANEL_WIDTH, 240))
    tex_pro.assert_not_called()
    self.assertEqual((tex_ex.call_args[0][1].x, tex_ex.call_args[0][1].y), (round((275 - 536) / 2), 0))
    draw_rect.assert_not_called()
    expected_nav_w = round(LEFT_COLUMN_WIDTH * view._side_panel_filter.x)
    self.assertEqual(sc[2][1], (0, 0, expected_nav_w, 240))
    wheel_rect = view._hud_renderer.render_steering_wheel.call_args[0][0]
    _assert_rect_equal(self, wheel_rect, (expected_nav_w - LEFT_COLUMN_WIDTH, 0, LEFT_COLUMN_WIDTH, 240))

    # Flip back nav=False mid-slide
    _, _, draw_rect, sc, _ = _step(True, nav=False)
    self.assertGreater(view._side_panel, 0)
    self.assertLess(view._side_panel, SIDE_PANEL_WIDTH)
    self.assertEqual(sc[2][1], (0, 0, view._side_panel, 240))
    draw_rect.assert_called_once()

  def test_scissor_pairing_on_exceptions_negative_x_and_zero_width(self):
    view = _make_view()
    received = {"carState", "selfdriveState", "selfdriveStateSP"}
    sm = _FakeSM(cruise_available=True)
    scissors: list[tuple[str, tuple[int, int, int, int] | None]] = []

    def _begin(x: int, y: int, w: int, h: int) -> None:
      scissors.append(("begin", (x, y, w, h)))

    def _end() -> None:
      scissors.append(("end", None))

    # Exception inside main _render scissor still calls end_scissor_mode
    view._model_renderer.render.side_effect = RuntimeError("boom")
    with (
      mock.patch.object(ui_state, "started", True),
      mock.patch.object(ui_state, "status", UIStatus.DISENGAGED),
      mock.patch.object(ui_state, "sm", sm),
      mock.patch.object(ui_state, "received_since_started", side_effect=lambda svc: svc in received),
      mock.patch.object(CameraView, "_render", return_value=None),
      mock.patch.object(arv.rl, "begin_scissor_mode", side_effect=_begin),
      mock.patch.object(arv.rl, "end_scissor_mode", side_effect=_end),
    ):
      with self.assertRaisesRegex(RuntimeError, "boom"):
        view._render(view._rect)
    self.assertEqual(scissors, [("begin", (10, 0, 526, 240)), ("end", None)])

    # Exception inside _render_left_panel scissor still calls end_scissor_mode
    scissors.clear()
    view._driver_state_renderer.render.side_effect = RuntimeError("panel boom")
    with (
      mock.patch.object(arv.rl, "begin_scissor_mode", side_effect=_begin),
      mock.patch.object(arv.rl, "end_scissor_mode", side_effect=_end),
      mock.patch.object(arv.rl, "draw_rectangle_rec"),
    ):
      with self.assertRaisesRegex(RuntimeError, "panel boom"):
        view._render_left_panel(False, 0.5)
    self.assertEqual(scissors, [("begin", (0, 0, 36, 240)), ("end", None)])

    # Negative rect.x during Scroller overscroll clamps scissor origin non-negative
    scissors.clear()
    view._model_renderer.render.side_effect = None
    view._driver_state_renderer.render.side_effect = None
    view._rect = rl.Rectangle(-20, 0, 536, 240)
    view._side_panel_filter.x = 0.5
    with (
      mock.patch.object(ui_state, "started", True),
      mock.patch.object(ui_state, "status", UIStatus.DISENGAGED),
      mock.patch.object(ui_state, "sm", sm),
      mock.patch.object(ui_state, "received_since_started", side_effect=lambda svc: svc in received),
      mock.patch.object(CameraView, "_render", return_value=None),
      mock.patch.object(cb_mod, "draw_circle_gradient"),
      mock.patch.object(arv.rl, "begin_scissor_mode", side_effect=_begin),
      mock.patch.object(arv.rl, "end_scissor_mode", side_effect=_end),
      mock.patch.object(arv.rl, "draw_texture_ex"),
      mock.patch.object(arv.rl, "draw_texture_pro"),
      mock.patch.object(arv.rl, "draw_rectangle_rounded_lines_ex"),
      mock.patch.object(arv.rl, "draw_rectangle_rec"),
    ):
      view._render(view._rect)
    for op, rect_args in scissors:
      if op == "begin":
        assert rect_args is not None
        self.assertGreaterEqual(rect_args[0], 0)
        self.assertGreater(rect_args[2], 0)
    self.assertEqual(sum(1 for op, _ in scissors if op == "begin"), sum(1 for op, _ in scissors if op == "end"))

    # Degenerate zero-width rect returns early without ZeroDivisionError
    scissors.clear()
    view._rect = rl.Rectangle(0, 0, 0, 240)
    with (
      mock.patch.object(ui_state, "started", True),
      mock.patch.object(ui_state, "status", UIStatus.DISENGAGED),
      mock.patch.object(ui_state, "sm", sm),
      mock.patch.object(ui_state, "received_since_started", side_effect=lambda svc: svc in received),
      mock.patch.object(arv.rl, "begin_scissor_mode", side_effect=_begin),
    ):
      view._render(view._rect)
    self.assertEqual(scissors, [])

  def test_stationary_camera_and_model_projection_across_sensors_and_widths(self):
    view = _make_view()
    sensor_cases = [
      ("os04c10_narrow", DEVICE_CAMERAS["mici", "os04c10"], arv.NARROW_ROAD_CAM, 20.0),
      ("os04c10_wide", DEVICE_CAMERAS["mici", "os04c10"], arv.WIDE_CAM, 2.0),
      ("ar0231_default_fallback", None, arv.NARROW_ROAD_CAM, 20.0),
    ]
    calib_cases = [
      ("centered", 0.0, 0.0),
      ("moderate_yaw", 0.05, 0.02),
      ("extreme_left_clamp", -0.8, 0.0),
      ("extreme_right_clamp", 0.8, 0.0),
    ]
    sample_uv = np.array([
      [100.0, 0.0, 0.0],
      [50.0, -5.0, 0.0],
      [50.0, 5.0, 1.5],
    ])

    for sensor_name, dev_cam, stream_type, v_ego in sensor_cases:
      for name, yaw, pitch in calib_cases:
        with self.subTest(sensor=sensor_name, calib=name):
          view._rect = rl.Rectangle(0.0, 0.0, 536.0, 240.0)
          view._matrix_cache_key = None
          view._cached_matrix = None
          view.device_camera = dev_cam
          view._stream_type = stream_type
          calib = view_frame_from_device_frame @ rot_from_euler([0.0, pitch, yaw])
          view.view_from_calib = calib
          view.view_from_wide_calib = calib
          sm = _FakeSM(cruise_available=True, v_ego=v_ego, calib_frame=1)
          dst_rects = []
          screen_pts_list = []

          with mock.patch.object(ui_state, "sm", sm):
            for side_panel in (0, 1, 18, 36, 54, 71, 72):
              view._show_navigation = False
              view._side_panel = side_panel
              view._content_rect = rl.Rectangle(side_panel, 0, 536 - side_panel, 240)
              mat = view._calc_frame_matrix(view._content_rect)
              dst_rect = _compute_camera_dst_rect(view._content_rect, mat)
              dst_rects.append(dst_rect)

              self.assertLessEqual(dst_rect[0], view._content_rect.x - 5.0 + 1e-6)
              self.assertGreaterEqual(dst_rect[0] + dst_rect[2], view._content_rect.x + view._content_rect.width + 5.0 - 1e-6)

              model_xform = view._model_renderer.set_transform.call_args[0][0]
              projected = (model_xform @ sample_uv.T).T
              screen_pts = projected[:, :2] / projected[:, 2:3] + np.array([view._content_rect.x, view._content_rect.y])
              screen_pts_list.append(screen_pts)

          for dst in dst_rects[1:]:
            np.testing.assert_allclose(dst, dst_rects[0], atol=1e-6)
          for pts in screen_pts_list[1:]:
            np.testing.assert_allclose(pts, screen_pts_list[0], atol=1e-6)

          # Cache stays hot during horizontal Scroller swipes in BOTH directions (+215 and -215)
          with mock.patch.object(ui_state, "sm", sm):
            view._model_renderer.set_transform.reset_mock()
            for swipe_x in (215.0, -215.0):
              view._rect = rl.Rectangle(swipe_x, 0.0, 536.0, 240.0)
              view._content_rect = rl.Rectangle(swipe_x + 72.0, 0.0, 464.0, 240.0)
              view._side_panel = 72
              view._calc_frame_matrix(view._content_rect)
            view._model_renderer.set_transform.assert_not_called()

  def test_navigation_mode_uses_stock_centering_and_zero_kep_fallback(self):
    view = _make_view()

    # Zero kep[2] fallback stays stationary across side_panel=0 and 72
    view.view_from_calib = view_frame_from_device_frame @ rot_from_euler([0.0, 0.0, np.pi / 2])
    sm = _FakeSM(cruise_available=True, v_ego=0.0, calib_frame=2)
    with mock.patch.object(ui_state, "sm", sm):
      view._show_navigation = False
      view._side_panel = 0
      view._content_rect = rl.Rectangle(0, 0, 536, 240)
      dst_0 = _compute_camera_dst_rect(view._content_rect, view._calc_frame_matrix(view._content_rect))
      view._side_panel = 72
      view._content_rect = rl.Rectangle(72, 0, 464, 240)
      dst_72 = _compute_camera_dst_rect(view._content_rect, view._calc_frame_matrix(view._content_rect))
      np.testing.assert_allclose(dst_0, dst_72, atol=1e-6)

    # Navigation mode with non-zero yaw uses stock symmetric centering around content_rect midpoint
    yaw = 0.05
    view.view_from_calib = view_frame_from_device_frame @ rot_from_euler([0.0, 0.0, yaw])
    sm_nav = _FakeSM(cruise_available=True, v_ego=0.0, calib_frame=3)
    with mock.patch.object(ui_state, "sm", sm_nav):
      view._show_navigation = True
      view._side_panel = 0
      view._content_rect = rl.Rectangle(0, 0, 536 - PANEL_WIDTH, 240)
      dst_nav = _compute_camera_dst_rect(view._content_rect, view._calc_frame_matrix(view._content_rect))
      intrinsic = view.device_camera.narrow_road.intrinsics
      kep = intrinsic @ view.view_from_calib @ np.array([1000.0, 0.0, 0.0])
      zoom = max(0.8, view._content_rect.width / (2 * intrinsic[0, 2]), 240.0 / (2 * intrinsic[1, 2]))
      expected_raw_x = (kep[0] / kep[2] - intrinsic[0, 2]) * zoom
      self.assertNotAlmostEqual(expected_raw_x, 0.0, places=2)
      self.assertAlmostEqual(dst_nav[0] + dst_nav[2] / 2.0, view._content_rect.width / 2.0 - expected_raw_x, places=5)
