"""Render the two-page Novelette specimen with the generated TrueType font and HarfBuzz."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, features

ROOT = Path(__file__).resolve().parents[1]
FONT = ROOT / "fonts/HovrNovelette-Regular.ttf"
SIZE = (1560, 1910)
MARGIN = 128
PAPER = "#f4ecdc"
INK = "#222023"
MUTED = "#684b34"
GOLD = "#936c43"


def typography(size):
    return ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)


def label_font(size):
    for path in ("/System/Library/Fonts/Menlo.ttc", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"):
        if Path(path).is_file():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default(size=size)


class Specimen:
    def __init__(self, title, folio):
        self.image = Image.new("RGB", SIZE, PAPER)
        self.page = ImageDraw.Draw(self.image)
        self.label(title, 110)
        self.label(folio, SIZE[1] - 87)
        self.rule(152, width=2)
        self.rule(SIZE[1] - 124, width=1)

    def label(self, string, y, x=MARGIN, size=21, color=MUTED):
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


def cover():
    proof = Specimen("hovr.type    /    гар бичмэл", "Hovr Novelette Regular    /    0.900")
    proof.set("Novelette", 469, 269, language="en")
    proof.set("Гар бичмэл", 616, 132, color=MUTED)
    proof.rule(725, width=2)
    proof.set("Өглөөний цас", 945, 166)
    proof.set("дэвтрийн захад", 1118, 161)
    proof.set("чимээгүй хайлна.", 1289, 158)
    proof.set("Чиний нэрийг бичээд цонхоо нээлээ.", 1433, 87)
    proof.rule(1520)
    proof.set("The first snow melted on the edge of the page.", 1642, 69, language="en")
    proof.set("I wrote your name, then opened the window.", 1735, 66, language="en")
    return proof.image


def detail():
    proof = Specimen("hovr.type    /    repertoire and connections", "Hovr Novelette Regular    /    0.900")
    proof.label("Монгол кирилл", 221)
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
    proof.set("Өвлийн өгүүллэг · хүсэл мөрөөдөл", 1260, 88)
    proof.set("an unfinished letter · official · offline", 1360, 81, language="en")
    proof.set("Үүрийн өмнө", 1505, 105, feature_tags=("ss01",), limit=755)
    proof.label("ss01  long endings", 1495, x=1050)
    proof.rule(1564)
    proof.set("0123456789   ₮ € $ ₽   №   ¼ ½ ¾", 1665, 77)
    proof.set("«‹›»  “…” —  † ‡ § ¶  © ® ™  +−×÷  →", 1743, 74)
    return proof.image


def render():
    if not features.check_feature("raqm"):
        raise RuntimeError("Pillow needs libraqm to proof the OpenType joins.")
    output = ROOT / "proof"
    output.mkdir(exist_ok=True)
    first, second = cover(), detail()
    first.save(output / "Novelette-specimen.webp", quality=91, method=6)
    second.save(output / "Novelette-characters.webp", quality=91, method=6)
    first.save(output / "Novelette-specimen.pdf", save_all=True, append_images=[second], resolution=180,
               title="Hovr Novelette — manuscript proof", author="hovr.type",
               creationDate="D:20261214000000Z", modDate="D:20261214000000Z")


if __name__ == "__main__":
    render()
