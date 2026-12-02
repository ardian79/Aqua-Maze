import os
import math
import cairo
from settings import ZONES, SCREEN_WIDTH, SCREEN_HEIGHT

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "assets", "cairo")
os.makedirs(OUTPUT_DIR, exist_ok=True)


def create_canvas(width, height):
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, height)
    ctx = cairo.Context(surface)
    return surface, ctx


def draw_rounded_rect(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()


# =========================================================
# 1. IKAN
# =========================================================
def generate_fish(filename, mode="normal"):
    size = 64
    surface, ctx = create_canvas(size, size)
    ctx.translate(size / 2, size / 2)

    if mode == "shield":
        aura = cairo.RadialGradient(0, 0, 12, 0, 0, 31)
        aura.add_color_stop_rgba(0.0, 0.2, 0.95, 1.0, 0.55)
        aura.add_color_stop_rgba(0.7, 0.1, 0.75, 1.0, 0.25)
        aura.add_color_stop_rgba(1.0, 0.1, 0.75, 1.0, 0.0)
        ctx.set_source(aura)
        ctx.arc(0, 0, 31, 0, 2 * math.pi)
        ctx.fill()

    if mode == "slow":
        c_top, c_bot, c_fin = (0.65, 0.78, 0.35), (0.35, 0.52, 0.25), (0.45, 0.62, 0.28)
    elif mode == "shield":
        c_top, c_bot, c_fin = (1.0, 0.92, 0.35), (0.95, 0.62, 0.10), (0.3, 0.95, 1.0)
    else:
        c_top, c_bot, c_fin = (1.0, 0.68, 0.18), (0.92, 0.32, 0.08), (1.0, 0.45, 0.12)

    ctx.set_source_rgb(*c_fin)
    ctx.move_to(-11, 0)
    ctx.line_to(-26, -13)
    ctx.curve_to(-21, -2, -21, 2, -26, 13)
    ctx.close_path()
    ctx.fill()

    ctx.move_to(-4, -11)
    ctx.curve_to(-1, -22, 7, -20, 8, -10)
    ctx.close_path()
    ctx.fill()

    ctx.move_to(-3, 11)
    ctx.curve_to(0, 19, 6, 18, 7, 10)
    ctx.close_path()
    ctx.fill()

    ctx.save()
    ctx.scale(1.25, 0.85)
    ctx.arc(2, 0, 15, 0, 2 * math.pi)
    ctx.restore()

    ctx.save()
    ctx.clip_preserve()

    body_grad = cairo.LinearGradient(0, -15, 0, 15)
    body_grad.add_color_stop_rgb(0.0, *c_top)
    body_grad.add_color_stop_rgb(1.0, *c_bot)
    ctx.set_source(body_grad)
    ctx.fill()

    ctx.set_source_rgba(1, 1, 1, 0.85)
    ctx.set_line_width(4.5)
    ctx.move_to(-2, -16)
    ctx.curve_to(2, -4, 2, 4, -2, 16)
    ctx.stroke()
    ctx.restore()

    ctx.save()
    ctx.scale(1.25, 0.85)
    ctx.arc(2, 0, 15, 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgba(0.2, 0.1, 0.05, 0.45)
    ctx.set_line_width(1.4)
    ctx.stroke()

    ctx.set_source_rgb(1, 1, 1)
    ctx.arc(11, -3.5, 4.2, 0, 2 * math.pi)
    ctx.fill()

    ctx.set_source_rgb(0.08, 0.08, 0.12)
    ctx.arc(12.3, -3.5, 2.2, 0, 2 * math.pi)
    ctx.fill()

    ctx.set_source_rgb(1, 1, 1)
    ctx.arc(13.0, -4.5, 0.9, 0, 2 * math.pi)
    ctx.fill()

    surface.write_to_png(os.path.join(OUTPUT_DIR, filename))


# =========================================================
# 2. UBUR-UBU
# =========================================================
def generate_jellyfish(filename, color_rgb, phase=0, scared=False):
    size = 64
    surface, ctx = create_canvas(size, size)
    ctx.translate(size / 2, size / 2)

    r, g, b = color_rgb
    wave = 5 if phase == 0 else -5
    
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(3.2)
    ctx.set_source_rgba(r, g, b, 0.8)

    for tx in (-10, 0, 10):
        ctx.move_to(tx, 2)
        ctx.curve_to(tx + wave, 10, tx - wave, 18, tx + (wave * 0.5), 26)
        ctx.stroke()

    ctx.arc(0, 1, 19, math.pi, 2 * math.pi)
    ctx.curve_to(14, 7, 6, 7, 0, 2)
    ctx.curve_to(-6, 7, -14, 7, -19, 1)
    ctx.close_path()

    dome_grad = cairo.RadialGradient(-5, -8, 2, 0, 0, 22)
    dome_grad.add_color_stop_rgba(0.0, min(r + 0.35, 1), min(g + 0.35, 1), min(b + 0.35, 1), 0.95)
    dome_grad.add_color_stop_rgba(1.0, r, g, b, 0.82)
    ctx.set_source(dome_grad)
    ctx.fill_preserve()

    ctx.set_source_rgba(1, 1, 1, 0.4)
    ctx.set_line_width(1.5)
    ctx.stroke()

    for ex in (-6.5, 6.5):
        ctx.set_source_rgb(1, 1, 1)
        ctx.arc(ex, -4, 3.8, 0, 2 * math.pi)
        ctx.fill()

        ctx.set_source_rgb(0.08, 0.08, 0.15)
        ctx.arc(ex, -3.5, 1.9, 0, 2 * math.pi)
        ctx.fill()

    if scared:
        ctx.set_source_rgb(1, 1, 1)
        ctx.set_line_width(1.8)
        ctx.move_to(-8, 1)
        ctx.curve_to(-4, -2, 4, 4, 8, 1)
        ctx.stroke()

    surface.write_to_png(os.path.join(OUTPUT_DIR, filename))


# =========================================================
# 3. PLANKTON
# =========================================================
def generate_plankton():
    size = 64
    surface, ctx = create_canvas(size, size)
    cx, cy = size / 2, size / 2

    glow = cairo.RadialGradient(cx, cy, 3, cx, cy, 22)
    glow.add_color_stop_rgba(0.0, 0.75, 1.0, 0.55, 1.0)
    glow.add_color_stop_rgba(0.45, 0.25, 0.95, 0.45, 0.8)
    glow.add_color_stop_rgba(1.0, 0.1, 0.85, 0.4, 0.0)

    ctx.set_source(glow)
    ctx.arc(cx, cy, 22, 0, 2 * math.pi)
    ctx.fill()

    ctx.set_source_rgb(0.9, 1.0, 0.8)
    ctx.arc(cx, cy, 6, 0, 2 * math.pi)
    ctx.fill()

    surface.write_to_png(os.path.join(OUTPUT_DIR, "plankton.png"))


# =========================================================
# 4. MIKROPLASTIK
# =========================================================
def generate_microplastic():
    size = 64
    surface, ctx = create_canvas(size, size)
    ctx.translate(size / 2, size / 2)
    ctx.rotate(0.4)

    points = [
        (-5, -17), (5, -17), (5, -13), (11, -5),
        (11, 20), (-11, 20), (-11, -5), (-5, -13),
    ]
    ctx.move_to(*points[0])
    for px, py in points[1:]:
        ctx.line_to(px, py)
    ctx.close_path()

    grad = cairo.LinearGradient(-11, 0, 11, 0)
    grad.add_color_stop_rgba(0.0, 0.88, 0.94, 0.98, 0.95)
    grad.add_color_stop_rgba(1.0, 0.62, 0.74, 0.84, 0.95)
    ctx.set_source(grad)
    ctx.fill_preserve()

    ctx.set_source_rgb(0.95, 0.24, 0.34)
    ctx.set_line_width(2.4)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.stroke()

    ctx.set_source_rgb(0.95, 0.24, 0.34)
    ctx.rectangle(-9.8, 2, 19.6, 9)
    ctx.rectangle(-6, -23, 12, 6)
    ctx.fill()

    ctx.set_source_rgba(1.0, 1.0, 1.0, 0.8)
    ctx.set_line_width(2.2)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(-6.5, -3)
    ctx.line_to(-6.5, 15)
    ctx.stroke()

    surface.write_to_png(os.path.join(OUTPUT_DIR, "microplastic.png"))


# =========================================================
# 5. GELEMBUNG FILTER
# =========================================================
def generate_bubble():
    size = 64
    surface, ctx = create_canvas(size, size)
    cx, cy = size / 2, size / 2

    grad = cairo.RadialGradient(cx - 6, cy - 6, 2, cx, cy, 24)
    grad.add_color_stop_rgba(0.0, 1.0, 1.0, 1.0, 0.85)
    grad.add_color_stop_rgba(0.45, 0.35, 0.9, 1.0, 0.38)
    grad.add_color_stop_rgba(0.85, 0.1, 0.75, 1.0, 0.65)
    grad.add_color_stop_rgba(1.0, 0.85, 0.98, 1.0, 0.9)

    ctx.set_source(grad)
    ctx.arc(cx, cy, 24, 0, 2 * math.pi)
    ctx.fill()

    ctx.set_source_rgba(1, 1, 1, 0.9)
    ctx.set_line_width(3.2)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.arc(cx, cy, 16, math.pi * 1.15, math.pi * 1.48)
    ctx.stroke()

    ctx.arc(cx + 9, cy + 9, 2.5, 0, 2 * math.pi)
    ctx.fill()

    surface.write_to_png(os.path.join(OUTPUT_DIR, "bubble.png"))


# =========================================================
# 6. DINDING KARANG
# =========================================================
def generate_walls():
    size = 60
    for level, data in ZONES.items():
        surface, ctx = create_canvas(size, size)
        r, g, b = data["wall_color"]
        br, bg, bb = data["wall_border"]

        draw_rounded_rect(ctx, 3, 3, size - 6, size - 6, 12)

        grad = cairo.LinearGradient(0, 0, size, size)
        grad.add_color_stop_rgb(0.0, min(r + 0.12, 1), min(g + 0.12, 1), min(b + 0.12, 1))
        grad.add_color_stop_rgb(1.0, max(r - 0.08, 0), max(g - 0.08, 0), max(b - 0.08, 0))
        ctx.set_source(grad)
        ctx.fill_preserve()

        ctx.set_source_rgba(br, bg, bb, 0.9)
        ctx.set_line_width(3.0)
        ctx.stroke()

        ctx.set_source_rgba(1, 1, 1, 0.14)
        ctx.arc(19, 19, 6, 0, 2 * math.pi)
        ctx.fill()
        ctx.arc(38, 39, 9, 0, 2 * math.pi)
        ctx.fill()

        surface.write_to_png(os.path.join(OUTPUT_DIR, f"wall_level_{level}.png"))


# =========================================================
# 7. EFEK SPOTLIGHT ZONA ABISAL
# =========================================================
def generate_spotlight():
    w = SCREEN_WIDTH * 2
    h = SCREEN_HEIGHT * 2
    cx, cy = w / 2, h / 2

    surface, ctx = create_canvas(w, h)
    grad = cairo.RadialGradient(cx, cy, 85, cx, cy, 240)
    grad.add_color_stop_rgba(0.0, 0.01, 0.03, 0.09, 0.0)
    grad.add_color_stop_rgba(0.6, 0.01, 0.03, 0.09, 0.65)
    grad.add_color_stop_rgba(1.0, 0.01, 0.03, 0.09, 0.95)

    ctx.set_source(grad)
    ctx.rectangle(0, 0, w, h)
    ctx.fill()

    surface.write_to_png(os.path.join(OUTPUT_DIR, "spotlight.png"))


def generate_all():
    print("Memulai generate aset PyCairo...")
    generate_fish("fish.png", mode="normal")
    generate_fish("fish_shield.png", mode="shield")
    generate_fish("fish_slow.png", mode="slow")

    jelly_types = {
        "red": (0.95, 0.25, 0.35),
        "purple": (0.72, 0.35, 0.95),
        "orange": (1.0, 0.58, 0.18),
        "scared": (0.25, 0.55, 0.98),
    }
    for name, rgb in jelly_types.items():
        is_scared = (name == "scared")
        generate_jellyfish(f"jelly_{name}_1.png", rgb, phase=0, scared=is_scared)
        generate_jellyfish(f"jelly_{name}_2.png", rgb, phase=1, scared=is_scared)

    generate_plankton()
    generate_microplastic()
    generate_bubble()
    generate_walls()
    generate_spotlight()
    print(f"Selesai! Semua aset berhasil disimpan di: {OUTPUT_DIR}")


if __name__ == "__main__":
    generate_all()