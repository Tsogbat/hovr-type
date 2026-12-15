"""Render the four-page Novelette specimen with the generated TrueType font and HarfBuzz."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, features

from build import VERSION

ROOT = Path(__file__).resolve().parents[1]
FONT = ROOT / "fonts/HovrNovelette-Regular.ttf"
SIZE = (1560, 1910)
MARGIN = 128
PAPER = "#faf5e9"
INK = "#271b19"
MUTED = "#72453a"
GOLD = "#b79778"


def typography(size):
    return ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)


def label_font(size):
    for path in ("/System/Library/Fonts/Supplemental/Baskerville.ttc",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"):
        if Path(path).is_file():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default(size=size)


class Specimen:
    def __init__(self, title, folio):
        self.image = Image.new("RGB", SIZE, PAPER)
        self.page = ImageDraw.Draw(self.image)
        self.label("H O V R     T Y P E", 110)
        self.page.text((SIZE[0] - MARGIN, 110), title, font=label_font(25), fill=MUTED, anchor="rs")
        self.label(folio, SIZE[1] - 77)
        self.page.text((SIZE[0] - MARGIN, SIZE[1] - 77), f"Novelette     /     {VERSION}",
                       font=label_font(25), fill=MUTED, anchor="rs")
        self.rule(152, width=2)
        self.rule(SIZE[1] - 124, width=1)

    def label(self, string, y, x=MARGIN, size=25, color=MUTED):
        self.page.text((x, y), string, font=label_font(size), fill=color, anchor="ls")

    def set(self, string, y, size, x=MARGIN, limit=None, feature_tags=(), color=INK, language="mn"):
        font = typography(size)
        limit = limit if limit is not None else SIZE[0] - MARGIN - x
        bbox = font.getbbox(string, anchor="ls", language=language, features=list(feature_tags))
        if bbox[2] > limit:
            font = typography(int(size * limit / bbox[2]))
        self.page.text((x, y), string, font=font, anchor="ls", fill=color, features=list(feature_tags), language=language)

    def rule(self, y, width=1):
        self.page.line((MARGIN, y, SIZE[0] - MARGIN, y), fill=GOLD, width=width)

    def lines(self, lines, y, size, leading, language="mn", x=MARGIN, color=INK, tags=()):
        font = typography(size)
        bounds = [font.getbbox(line, anchor="ls", language=language, features=list(tags)) for line in lines]
        width = max(right for _, _, right, _ in bounds)
        size = min(size, int(size * (SIZE[0] - MARGIN - x) / width))
        for i, line in enumerate(lines):
            self.set(line, y + i * leading, size, x=x, language=language, color=color, feature_tags=tags)


def cover():
    proof = Specimen("M A N U S C R I P T     H A N D",
                     "I      /      Mongolian Cyrillic    &    Latin")
    proof.set("Novelette", 460, 340, x=207, feature_tags=("swsh", "ss01"), language="en")
    proof.rule(640)
    proof.set("Цонхны цаана", 849, 178, color="#842f29", feature_tags=("swsh",))
    proof.lines((
        "Шөнөжин цас оржээ. Өглөө цонхоо",
        "нээхэд гудамжинд ганц ч мөр байсангүй.",
        "Би чиний нэрийг бичээд, бэх хаттал",
        "цонхны дэргэд суулаа.",
    ), 1010, 87, 125)
    proof.rule(1470)
    proof.lines((
        "Snow had fallen all night. In the morning the street held",
        "no footprints. I wrote your name and sat by the window",
        "until the ink dried.",
    ), 1558, 62, 82, language="en")
    return proof.image


def mongolian():
    proof = Specimen("M O N G O L I A N     C Y R I L L I C",
                     "II      /      Swash capitals    &    long endings")
    proof.set("Өглөө", 451, 276, x=161, feature_tags=("swsh", "ss01"))
    proof.set("Үүрийн гэгээ", 752, 183, x=299, feature_tags=("swsh",), color="#842f29")
    proof.rule(905)
    proof.lines((
        "Ээжийн минь бичсэн захидал",
        "Нүүдлийн шувууд буцах цаг",
        "Зуны шөнө, оддын чимээ",
        "Хөх тэнгэрийн доор",
    ), 1060, 112, 148)
    proof.set("Монгол", 1682, 166, x=754, feature_tags=("swsh", "ss01"), color="#842f29")
    return proof.image


def manuscript():
    proof = Specimen("I N     T H E     M A R G I N S",
                     "III      /      Latin    ·    Long s    ·    Swash endings")
    proof.label("WILLIAM SHAKESPEARE     /     SONNET XVIII, LINES 1–2", 257)
    proof.lines((
        "Shall I compare thee to a summer’s day?",
        "Thou art more lovely and more temperate.",
    ), 407, 105, 135, language="en", tags=("hist",))
    proof.rule(636)
    proof.set("A letter in winter", 866, 164, color="#842f29", language="en")
    proof.lines((
        "My dear,",
        "I have left the lamp in the window.",
        "Across the river, another light has come",
        "on, so near the water that the slightest",
        "wind makes a long ribbon of it. I think",
        "of the evening you taught me to write",
        "my name in a single stroke.",
    ), 984, 73, 103, language="en")
    proof.set("Yours, Rose", 1693, 117, x=817, feature_tags=("swsh", "ss01"), language="en")
    return proof.image


def detail():
    proof = Specimen("C H A R A C T E R S",
                     "IV      /      Repertoire    &    connections")
    proof.label("Mongolian Cyrillic", 221)
    for line, y in zip(("А Б В Г Д Е Ё Ж З И Й К Л М Н О Ө", "П Р С Т У Ү Ф Х Ц Ч Ш Щ Ъ Ы Ь Э Ю Я",
                        "а б в г д е ё ж з и й к л м н о ө", "п р с т у ү ф х ц ч ш щ ъ ы ь э ю я"),
                       (325, 431, 543, 655)):
        proof.set(line, y, 75)
    proof.rule(709)
    proof.label("Latin and diacritics", 770)
    proof.set("A B C D E F G H I J K L M N O P Q R S T U V W X Y Z", 861, 62, language="en")
    proof.set("a b c d e f g h i j k l m n o p q r s t u v w x y z", 947, 67, language="en")
    proof.set("Écrit à Łódź · ơi người ở lại · Straße · Æ æ Œ œ Ŋ ŋ", 1040, 55, language="en")
    proof.rule(1092)
    proof.label("Word joins and ligatures", 1152)
    proof.set("Өвлийн өглөө · үүрийн гэгээнд", 1260, 88)
    proof.set("An unfinished letter · tweed · coffee", 1360, 81, language="en")
    proof.set("Үүрийн өмнө", 1494, 104, feature_tags=("swsh", "ss01"), limit=755)
    proof.label("swsh    /    ss01", 1486, x=1134)
    proof.rule(1564)
    proof.set("0123456789   ₮ € $ ₽   №   ¼ ½ ¾", 1665, 77)
    proof.set("«‹›»  “…” —  † ‡ § ¶  © ® ™  +−×÷  →", 1743, 74)
    return proof.image


def pen_strokes():
    image = Image.new("RGB", (1580, 1620), PAPER)
    page = ImageDraw.Draw(image)
    for line, x, baseline, size in (
        ("Өглөө", 151, 343, 292),
        ("Өвөл", 991, 343, 228),
        ("Yours, Rose", 286, 765, 252),
        ("Journey", 232, 1159, 177),
        ("Улаан", 1022, 1159, 177),
        ("Үүрийн гэгээ", 244, 1454, 208),
    ):
        page.text((x, baseline), line, font=typography(size), features=[] if line == "Өвөл" else ["swsh", "ss01"],
                  anchor="ls", fill=INK)
    for y in (460, 957):
        page.line((94, y, 1486, y), fill=GOLD, width=2)
    return image


def render():
    if not features.check_feature("raqm"):
        raise RuntimeError("Pillow needs libraqm to proof the OpenType joins.")
    output = ROOT / "proof"
    output.mkdir(exist_ok=True)
    pen_strokes().save(output / "Novelette-strokes.png")
    first, second, third, fourth = cover(), mongolian(), manuscript(), detail()
    first.save(output / "Novelette-specimen.webp", quality=91, method=6)
    second.save(output / "Novelette-mongolian.webp", quality=95, method=6)
    third.save(output / "Novelette-manuscript.webp", quality=93, method=6)
    fourth.save(output / "Novelette-characters.webp", quality=91, method=6)
    first.save(output / "Novelette-specimen.pdf", save_all=True, append_images=[second, third, fourth], quality=95, resolution=180,
               title="Hovr Novelette — manuscript proof", author="hovr.type",
               creationDate="D:20261215000000Z", modDate="D:20261215000000Z")


if __name__ == "__main__":
    render()
