"""Colour maths shared by every script. Python stdlib only.

OKLCH <-> sRGB (Ottosson), WCAG 2.x contrast, colour-vision-deficiency
simulation (Machado, Oliveira & Fernandes 2009, severity 1.0) and OKLab distance.
"""
import math
import re


def _to_gamma(c):
    return 12.92 * c if c <= 0.0031308 else 1.055 * (c ** (1 / 2.4)) - 0.055


def _to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def oklch_to_linear(l, c, h):
    a, b = c * math.cos(math.radians(h)), c * math.sin(math.radians(h))
    l_ = (l + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m_ = (l - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s_ = (l - 0.0894841775 * a - 1.2914855480 * b) ** 3
    return (4.0767416621 * l_ - 3.3077115913 * m_ + 0.2309699292 * s_,
            -1.2684380046 * l_ + 2.6097574011 * m_ - 0.3413193965 * s_,
            -0.0041960863 * l_ - 0.7034186147 * m_ + 1.7076147010 * s_)


def in_gamut(lch, eps=1e-4):
    return all(-eps <= v <= 1 + eps for v in oklch_to_linear(*lch))


def fit_gamut(lch):
    """Lower chroma until the colour fits sRGB. Lightness and hue are kept."""
    l, c, h = lch
    if in_gamut(lch):
        return (l, c, h)
    lo, hi = 0.0, c
    for _ in range(40):
        mid = (lo + hi) / 2
        if in_gamut((l, mid, h)):
            lo = mid
        else:
            hi = mid
    return (l, lo, h)


def oklch_to_rgb8(lch):
    out = []
    for v in oklch_to_linear(*fit_gamut(lch)):
        out.append(round(255 * _to_gamma(min(1, max(0, v)))))
    return tuple(out)


def rgb8_to_hex(rgb):
    return "#%02x%02x%02x" % tuple(rgb)


def hex_to_rgb8(h):
    h = h.strip().lstrip("#")
    if len(h) in (3, 4):
        h = "".join(ch * 2 for ch in h[:3])
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgb8_to_oklab(rgb):
    r, g, b = (_to_linear(v / 255) for v in rgb)
    return linear_to_oklab((r, g, b))


def linear_to_oklab(rgb):
    r, g, b = rgb
    l = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l, m, s = (math.copysign(abs(v) ** (1 / 3), v) for v in (l, m, s))
    return (0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
            1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
            0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s)


def rgb8_to_oklch(rgb):
    l, a, b = rgb8_to_oklab(rgb)
    return (l, math.hypot(a, b), math.degrees(math.atan2(b, a)) % 360)


def luminance(rgb):
    r, g, b = (_to_linear(v / 255) for v in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(rgb1, rgb2):
    a, b = luminance(rgb1), luminance(rgb2)
    return (max(a, b) + 0.05) / (min(a, b) + 0.05)


CVD = {
    "protanopia": ((0.152286, 1.052583, -0.204868), (0.114503, 0.786281, 0.099216), (-0.003882, -0.048116, 1.051998)),
    "deuteranopia": ((0.367322, 0.860646, -0.227968), (0.280085, 0.672501, 0.047413), (-0.011820, 0.042940, 0.968881)),
    "tritanopia": ((1.255528, -0.076749, -0.178779), (-0.078411, 0.930809, 0.147602), (0.004733, 0.691367, 0.303900)),
}


def simulate(rgb, kind):
    lin = [_to_linear(v / 255) for v in rgb]
    return tuple(min(1, max(0, sum(k * v for k, v in zip(row, lin)))) for row in CVD[kind])


def distance(rgb1, rgb2, kind=None):
    """OKLab distance x100. About 2 is just noticeable; status colours need far more."""
    if kind:
        a, b = linear_to_oklab(simulate(rgb1, kind)), linear_to_oklab(simulate(rgb2, kind))
    else:
        a, b = rgb8_to_oklab(rgb1), rgb8_to_oklab(rgb2)
    return 100 * math.dist(a, b)


_NUM = r"([-+]?\d*\.?\d+)(%?)"


def parse_css_color(text):
    """Return an rgb8 tuple for #hex, rgb(), hsl() or oklch(); None if unsupported."""
    t = text.strip().lower()
    if re.fullmatch(r"#(?:[0-9a-f]{3,4}|[0-9a-f]{6}|[0-9a-f]{8})", t):
        return hex_to_rgb8(t)
    m = re.match(r"(rgba?|hsla?|oklch)\((.*)\)", t)
    if not m:
        return {"white": (255, 255, 255), "black": (0, 0, 0)}.get(t)
    nums = re.findall(_NUM, m.group(2))
    if len(nums) < 3:
        return None
    vals = [(float(n), p == "%") for n, p in nums[:3]]
    if m.group(1).startswith("rgb"):
        return tuple(round(v * 2.55) if p else round(v) for v, p in vals)
    if m.group(1).startswith("hsl"):
        import colorsys
        r, g, b = colorsys.hls_to_rgb(vals[0][0] / 360, vals[2][0] / 100, vals[1][0] / 100)
        return tuple(round(255 * v) for v in (r, g, b))
    l = vals[0][0] / 100 if vals[0][1] else vals[0][0]
    c = vals[1][0] * 0.004 if vals[1][1] else vals[1][0]
    return oklch_to_rgb8((l, c, vals[2][0]))
