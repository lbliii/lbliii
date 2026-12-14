"""Typeset share cards using the same local fonts and artwork as Orbit."""

from io import BytesIO

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

INK = "#24211e"
RUST = "#aa3817"


def typeface(path, weight):
    # FreeType builds vary in WOFF2 support. Decode once with the locked Brotli codec.
    with TTFont(path) as face:
        face.flavor = None
        data = BytesIO()
        face.save(data)
    data.seek(0)
    font = ImageFont.truetype(data, size=32)
    font.set_variation_by_axes([weight])
    return font


def headline(title, face):
    for size in range(94, 35, -2):
        font = face.font_variant(size=size)
        font.set_variation_by_axes([560])
        lines = []
        for word in title.split():
            if lines and font.getlength(lines[-1] + " " + word) <= 556:
                lines[-1] += " " + word
            else:
                lines.append(word)
        if (
            lines
            and len(lines) * size <= 380
            and all(font.getlength(s) <= 556 for s in lines)
        ):
            if len(lines) > 1 and " " not in lines[-1]:
                rest, _, word = lines[-2].rpartition(" ")
                pair = word + " " + lines[-1]
                if rest and font.getlength(pair) <= 556:
                    lines[-2:] = [rest, pair]
            return lines, font
    raise ValueError(
        f"Share card title does not fit. Shorten the page title {title!r}."
    )


class ShareCards:
    def __init__(self, assets):
        self.serif = typeface(assets / "newsreader.woff2", 560)
        self.sans = typeface(assets / "outfit-600.woff2", 600)
        with Image.open(assets / "orbit.png") as cat:
            self.art = cat.resize((510, 340), Image.Resampling.LANCZOS)
            self.hero = cat.resize((660, 440), Image.Resampling.LANCZOS)

    def render(self, slug, title, dest):
        card = Image.new("RGB", (1200, 627), "#faf7ef")
        draw = ImageDraw.Draw(card)
        art = self.art if slug else self.hero
        card.paste(art, (1170 - art.width, (627 - art.height) // 2), art)
        if slug:
            section = "Field notes" if slug.startswith("posts/") else "Portfolio"
            if slug.startswith("tags/"):
                section = "Topics"
            draw.text(
                (58, 54), f"Lawrence Lane   /   {section}", RUST, self.sans, anchor="lt"
            )
            draw.line((58, 112, 624, 112), INK, 2)
            lines, font = headline(title, self.serif)
            top = 350 - len(lines) * font.size // 2
            for i, line in enumerate(lines):
                draw.text((55, top + i * font.size), line, INK, font, anchor="la")
        else:
            name, _, work = title.partition(" — ")
            if not work:
                raise ValueError("Use Name — Specialty for the homepage title.")
            font = self.serif.font_variant(size=111)
            font.set_variation_by_axes([560])
            draw.text(
                (54, 148), name.replace(" ", "\n"), INK, font, spacing=16, anchor="la"
            )
            draw.text(
                (60, 389), work.replace(" & ", "\n& "), RUST, self.sans, spacing=6
            )
        card.save(dest, quality=91, optimize=True, subsampling=0)
