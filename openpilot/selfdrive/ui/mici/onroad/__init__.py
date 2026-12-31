from importlib.resources import as_file
import numpy as np
import raylib_nb as rl
from openpilot.system.ui.lib.application import gui_app, ASSETS_DIR

SIDE_PANEL_WIDTH = 72
DIMMED_ICON_ALPHA = 0.32  # side panel icons while disengaged
ICON_WHITE = rl.Color(255, 255, 255, 255)
ENGAGED_GREEN = rl.Color(0, 255, 64, 255)


def blend_colors(a: rl.Color, b: rl.Color, f: float) -> rl.Color:
  h0, s0, v0 = (hsv0 := rl.color_to_hsv(a)).x, hsv0.y, hsv0.z
  h1, s1, v1 = (hsv1 := rl.color_to_hsv(b)).x, hsv1.y, hsv1.z
  dh = ((h1 - h0 + 180) % 360) - 180  # shortest hue delta
  color = rl.color_from_hsv((h0 + f * dh) % 360,
                            s0 + f * (s1 - s0),
                            v0 + f * (v1 - v0))
  color.a = round(a.a + f * (b.a - a.a))
  return color


def glow_highlight_texture(asset: str, size: int | tuple[int, int], center: tuple[float, float] = (0.5, 0.5),
                           radius: tuple[float, float] = (0.5, 0.5), keep_aspect_ratio: bool = True) -> rl.Texture:
  width, height = (round(size), round(size)) if isinstance(size, int) else (round(size[0]), round(size[1]))
  cache_key = f"glow_{asset}_{width}_{height}_{center}_{radius}_{keep_aspect_ratio}"
  if cache_key in gui_app._textures:
    return gui_app._textures[cache_key]

  with as_file(ASSETS_DIR.joinpath(asset)) as fspath:
    image = gui_app._load_image_from_path(fspath.as_posix(), width, height, keep_aspect_ratio=keep_aspect_ratio)
  w, h = image.width, image.height
  if w <= 0 or h <= 0:
    rl.unload_image(image)
    raise ValueError(f"Failed to load glow highlight image: {asset}")
  if image.format != rl.PixelFormat.PIXELFORMAT_UNCOMPRESSED_R8G8B8A8:
    image_format = getattr(rl, "image_format", None)
    if image_format is None:
      rl.unload_image(image)
      raise ValueError(f"Unsupported pixel format {image.format} for glow highlight asset: {asset}")
    image_format(image, rl.PixelFormat.PIXELFORMAT_UNCOMPRESSED_R8G8B8A8)
  alpha = np.frombuffer(image.to_bytes(w * h * 4), dtype=np.uint8).reshape(h, w, 4)[..., 3] / 255.0
  rl.unload_image(image)

  yy, xx = np.mgrid[:h, :w]
  r = np.hypot(((xx + 0.5) / w - center[0]) / radius[0], ((yy + 0.5) / h - center[1]) / radius[1])
  rgba = np.full((h, w, 4), 255, dtype=np.uint8)
  rgba[..., 3] = np.clip(alpha * 128 * (1 - r), 0, 255)

  texture = rl.load_texture_from_image(rl.Image(None, w, h, 1, rl.PixelFormat.PIXELFORMAT_UNCOMPRESSED_R8G8B8A8))
  rl.update_texture(texture, np.ascontiguousarray(rgba))
  rl.set_texture_filter(texture, rl.TextureFilter.TEXTURE_FILTER_BILINEAR)
  rl.set_texture_wrap(texture, rl.TextureWrap.TEXTURE_WRAP_CLAMP)
  texture.width, texture.height = (width, height) if gui_app._scale != 1.0 else (w, h)
  gui_app._textures[cache_key] = texture
  return texture
