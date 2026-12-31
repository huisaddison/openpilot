"""
Engaged and override can flap every frame (gas taps, steer override on driver torque near the threshold),
so anything that looks different between them fades with a StatusFade instead of switching on ui_state.status.
Override holds until engaged for OVERRIDE_HOLD, so flapping shows a steady override.
"""
from collections.abc import Callable
import numpy as np
import raylib_nb as rl
from openpilot.common.filter_simple import FirstOrderFilter
from openpilot.selfdrive.ui.ui_state import ui_state, UIStatus
from openpilot.system.ui.lib.application import gui_app

OVERRIDE_HOLD = 0.3
STATUSES = tuple(UIStatus)


def lerp_color(a: rl.Color, b: rl.Color, t: float) -> rl.Color:
  return rl.Color(*(round(x + (y - x) * t) for x, y in zip((a.r, a.g, a.b, a.a), (b.r, b.g, b.b, b.a), strict=True)))


class StatusFade:
  """ui_state.status (or status_fn) as weights, faded with rc and stepped once per frame"""
  def __init__(self, rc: float, status_fn: Callable[[], UIStatus] | None = None, hold_fn: Callable[[], bool] | None = None):
    self._weights = FirstOrderFilter(np.zeros(len(STATUSES)), rc, 1 / gui_app.target_fps, initialized=False)
    self._frame = -1
    self._override_time = float('-inf')
    self._status_fn = status_fn
    self._hold_fn = hold_fn

  def _update(self) -> np.ndarray:
    if ui_state.sm.frame != self._frame:
      self._frame = ui_state.sm.frame
      now = rl.get_time()
      raw_status = ui_state.status if self._status_fn is None else self._status_fn()
      if raw_status == UIStatus.OVERRIDE:
        self._override_time = now
      elif raw_status == UIStatus.DISENGAGED or (self._hold_fn is not None and not self._hold_fn()):
        self._override_time = float('-inf')
      held = raw_status == UIStatus.ENGAGED and now - self._override_time < OVERRIDE_HOLD
      status = UIStatus.OVERRIDE if held else raw_status
      self._weights.update(np.array([status == s for s in STATUSES], dtype=float))
    return self._weights.x

  def reset(self) -> None:
    self._weights.x[:] = 0.0
    self._weights.initialized = False
    self._frame = -1
    self._override_time = float('-inf')

  def weight(self, status: UIStatus) -> float:
    return float(self._update()[STATUSES.index(status)])

  def color(self, colors: dict[UIStatus, rl.Color]) -> rl.Color:
    # sunnypilot: MADS statuses a caller leaves out take the engaged (lateral only) or disengaged (longitudinal only) color
    colors = {UIStatus.LAT_ONLY: colors[UIStatus.ENGAGED], UIStatus.LONG_ONLY: colors[UIStatus.DISENGAGED], **colors}
    rgba = sum(w * np.array([c.r, c.g, c.b, c.a], dtype=float) for w, c in zip(self._update(), (colors[s] for s in STATUSES), strict=True))
    return rl.Color(*np.round(rgba).astype(int).tolist())
