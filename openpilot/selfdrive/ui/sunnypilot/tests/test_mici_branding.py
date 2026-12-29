"""
Copyright (c) 2021-, sunnypilot, and a number of other contributors.

This file is part of sunnypilot and is licensed under the MIT License.
See the LICENSE.md file in the root directory for more details.
"""

import ast
import os
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import raylib_nb as rl

from openpilot.cereal import log
from openpilot.common.basedir import BASEDIR
from openpilot.common.params import Params
from openpilot.common.test import OpenpilotTestCase
from openpilot.selfdrive.ui.mici.onroad.augmented_road_view import AugmentedRoadView
from openpilot.selfdrive.ui.mici.onroad.cameraview import CameraView
from openpilot.selfdrive.ui.sunnypilot.mici.layouts.home import MiciHomeLayoutSP
from openpilot.selfdrive.ui.sunnypilot.mici.layouts.settings import SunnylinkBigButton
from openpilot.selfdrive.ui.ui_state import ui_state
from openpilot.system.ui.lib.application import FontWeight, gui_app
from openpilot.system.ui.sunnypilot.widgets import screen_saver
from openpilot.system.ui.widgets.label import UnifiedLabel


def _fake_texture(*_args, **_kwargs):
  return SimpleNamespace(id=0, width=64, height=64)


def _fake_measure(_font, text, font_size, _spacing=0):
  return rl.Vector2(len(text) * font_size * 0.5, font_size)


class TestMiciBranding(OpenpilotTestCase):
  def setUp(self):
    super().setUp()
    self._fake_font = SimpleNamespace(texture=SimpleNamespace(id=1))
    font_patcher = mock.patch.object(gui_app, "font", return_value=self._fake_font)
    self._mock_font = font_patcher.start()
    self.addCleanup(font_patcher.stop)
    patchers = (
      mock.patch.object(gui_app, "texture", side_effect=_fake_texture),
      mock.patch("openpilot.system.ui.lib.wrap_text.measure_text_cached", side_effect=_fake_measure),
      mock.patch("openpilot.system.ui.lib.text_measure.measure_text_cached", side_effect=_fake_measure),
      mock.patch("openpilot.system.ui.widgets.label.measure_text_cached", side_effect=_fake_measure),
      mock.patch("openpilot.system.ui.widgets.label.replace_emoji", side_effect=lambda text, _chars: (text, {})),
      mock.patch.object(screen_saver, "measure_text_cached", side_effect=_fake_measure),
      mock.patch.object(screen_saver.rl, "get_frame_time", return_value=0.016),
    )
    for patcher in patchers:
      patcher.start()
      self.addCleanup(patcher.stop)

  def test_mici_home_uses_display_font_and_sunnypilot_title(self):
    fake_params = mock.create_autospec(Params, instance=True)
    fake_params.get.return_value = None
    with mock.patch.object(ui_state, "params", fake_params):
      home = MiciHomeLayoutSP()

    self.assertEqual(home._openpilot_label.text, "sunnypilot")
    self.assertEqual(home._openpilot_label._font_weight, FontWeight.DISPLAY)
    self.assertEqual(home._openpilot_label.font_size, 88)

  def test_mici_sunnylink_button_uses_display_font_and_standard_size(self):
    # Note: FontWeight.DISPLAY currently aliases FontWeight.BOLD ("Inter-Bold.ttf").
    btn = SunnylinkBigButton("sunnylink", "")

    self.assertEqual(btn._label._font_weight, FontWeight.DISPLAY)
    self.assertEqual(btn._label.font_size, 64)

  def test_screensaver_uses_display_font(self):
    fake_params = mock.create_autospec(Params, instance=True)
    fake_params.get.return_value = 300
    saver = screen_saver.ScreenSaverSP(params=fake_params)
    saver.initialize()
    saver._update_state()

    self._mock_font.assert_called_once_with(FontWeight.DISPLAY)
    self.assertIs(saver.font, self._fake_font)

  def test_mici_offroad_boot_labels_respect_sunnypilot_branding(self):
    view = object.__new__(AugmentedRoadView)
    view._navigation = mock.Mock()
    view.frame = None
    view.available_streams = set()
    view.client = None
    view._target_client = None
    view._clients = {}
    view._offroad_label = UnifiedLabel("start the car", 46, FontWeight.DISPLAY)
    view._offroad_sublabel = UnifiedLabel("", 40, FontWeight.ROMAN)

    cases = (
      (log.PandaState.PandaType.unknown, False, False, "starting", "system booting"),
      (log.PandaState.PandaType.redPanda, True, False, "can't start", "check alerts"),
      (log.PandaState.PandaType.redPanda, False, False, None, None),
    )

    with mock.patch.object(CameraView, "_update_state", return_value=None):
      for is_sp, brand in ((True, "sunnypilot"), (False, "openpilot")):
        with mock.patch.object(gui_app, "sunnypilot_ui", return_value=is_sp):
          for panda_type, ignition, started, suffix, expected_sub in cases:
            with (
              mock.patch.object(ui_state, "panda_type", panda_type),
              mock.patch.object(ui_state, "ignition", ignition),
              mock.patch.object(ui_state, "started", started),
            ):
              view._update_state()

            if suffix is not None:
              self.assertEqual(view._offroad_label.text, f"{brand} {suffix}")
              self.assertEqual(view._offroad_sublabel.text, expected_sub)
            else:
              self.assertEqual(view._offroad_label.text, "start the car")
              self.assertEqual(view._offroad_sublabel.text, f"to use {brand}")

  def test_no_ui_widgets_use_audiowide(self):
    allowed = Path(BASEDIR) / "openpilot" / "system" / "ui" / "lib" / "application.py"
    roots = (
      Path(BASEDIR) / "openpilot" / "selfdrive" / "ui",
      Path(BASEDIR) / "openpilot" / "system" / "ui",
    )
    matches = []
    for root in roots:
      for path in root.rglob("*.py"):
        if "tests" in path.parts or path == allowed:
          continue
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
          if isinstance(node, ast.Attribute) and node.attr == "AUDIOWIDE":
            matches.append(os.path.relpath(path, BASEDIR))
            break
          if isinstance(node, ast.Constant) and node.value == "Audiowide-Regular.ttf":
            matches.append(os.path.relpath(path, BASEDIR))
            break

    self.assertEqual(matches, [], f"Unexpected AUDIOWIDE font usage in: {matches}")
