"""Art direction and neutral proof for the TOOS type study."""
from base64 import b64encode

from specimens import BICHIG, JOIN, MONGOL, PROOFS, Typesetter, header, label, line, picture, rect
from toos_symbols import MONGOLIAN_DIGITS, MONGOLIAN_PUNCTUATION

TOOS = "ᠲᠣᠭᠤᠰᠤ"

def cover(regular, bold):
    blue, paper, sand, copper = "#091728", "#fff3dc", "#e4cdad", "#ffbf72"
    image = b64encode((PROOFS / "art/toos-gobi-dust.png").read_bytes()).decode("ascii")
    elements = [
        rect(0,0,720,900,blue),
        f'<image width="720" height="900" preserveAspectRatio="xMidYMid slice" href="data:image/png;base64,{image}"/>',
        *header(paper,sand,copper),
        line(49,82,671,82,"#aa9c89",.53),
        bold.set("TOOS",46,422,159,paper,width=447),
        regular.set("ТООС",49,493,69,copper,script="cyrl"),
        regular.set(TOOS,572,192,143,paper,script="mong"),
        line(49,525,374,525,"#aa9c89",.53),
        label("TRADITIONAL MONGOLIAN · CYRILLIC · LATIN",51,552,paper,size=11,letter=1.18),
        rect(50,833,620,36,"#091728"),
        label("32-UNIT PIXEL GRID",62,855,sand,size=11),
        label("REGULAR / BOLD",658,855,sand,size=11,anchor="end"),
    ]
    return picture("TOOS. Stepped trilingual lettering over a Gobi landscape at blue hour.",elements)


def neutral(regular, bold):
    paper, ink, blue, orange, rule = "#f2efe8", "#141615", "#102340", "#875714", "#c8bfae"
    elements = [
        rect(0,0,720,900,paper),
        *header(ink,ink,"#a37614"),
        line(49,83,671,83,ink),
        label("TOOS / TYPE SPECIMEN",49,128,orange,size=12,letter=1.7),
        bold.set("TOOS",46,273,150,ink,width=389),
        regular.set("ТООС",49,347,65,blue,script="cyrl"),
        line(49,382,437,382,ink),
        label("REGULAR",49,414,orange,size=10),
        regular.set("PRESS START",49,466,48,ink,width=385),
        label("BOLD",49,500,orange,size=10),
        bold.set("ШИНЭ ТОГЛООМ",49,550,46,ink,script="cyrl",width=385),
        regular.set("ОӨ оө УҮ уү",49,608,42,blue,script="cyrl",width=385),
        bold.set("0123456789",49,654,35,ink,width=385),
        rect(464,114,207,540,blue),
        label("МОНГОЛ БИЧИГ",481,148,paper,size=12,letter=1.1),
        line(481,166,653,166,"#9eabbc"),
        label("REGULAR",481,195,paper,size=10,letter=.8),
        label("BOLD",587,195,paper,size=10,letter=.8),
        regular.set(TOOS,522,218,113,paper,script="mong"),
        bold.set(TOOS,616,218,113,paper,script="mong"),
        line(481,603,653,603,"#9eabbc"),
        label("TOOS",481,629,paper,size=11,letter=1.4),
        line(49,690,671,690,ink),
        label("LIGATURES",49,724,orange,size=10),
        regular.set("fi",49,815,75,ink),
        regular.set("ст",152,815,75,ink,script="cyrl",features="dlig=1"),
        regular.set(JOIN,309,752,71,ink,script="mong"),
        line(390,710,390,867,rule),
        label("JOINING STEM",416,725,orange,size=10),
        regular.set(MONGOL,478,744,51,ink,script="mong"),
        regular.set(BICHIG,571,744,51,ink,script="mong"),
        label("LATIN",49,851,ink,size=10),
        label("CYRILLIC",152,851,ink,size=10),
        label("MONGOLIAN",277,851,ink,size=10),
    ]
    return picture("Neutral TOOS proof. Two weights, three scripts, figures and ligatures.", elements)

def symbols(regular, bold):
    paper, ink, blue, copper, rule = "#f2efe8", "#141615", "#102340", "#875714", "#c8bfae"
    elements = [
        rect(0,0,720,900,paper),
        *header(ink,ink,"#a37614"),
        line(49,83,671,83,ink),
        bold.set("Figures & symbols",47,150,64,ink,width=622),
        label("WESTERN DIGITS",49,193,copper,size=11),
        regular.set("0123456789",49,241,49,ink,width=414),
        label("MONGOLIAN DIGITS / U+1810–U+1819",49,274,copper,size=11),
        bold.set(MONGOLIAN_DIGITS,49,328,53,blue,script="mong",vertical=False,width=420),
        label("MONGOLIAN PUNCTUATION",49,366,copper,size=11),
        regular.set(" ".join(MONGOLIAN_PUNCTUATION),49,399,41,blue,script="mong",vertical=False,width=395),
        rect(484,171,187,257,blue),
        label("VERTICAL SAMPLE",499,197,paper,size=10,letter=.85),
        regular.set("᠀"+TOOS+"᠃",536,215,48,paper,script="mong"),
        bold.set("᠒᠐᠐᠒",626,215,42,paper,script="mong"),
    ]
    rows = [
        ("PUNCTUATION", "“ ” ‘ ’ « » [ ] { } … – — @ # & © ® ™", regular),
        ("CURRENCIES", "₮ $ ¢ £ € ¥ ₩ ₽ ₹", bold),
        ("MATHEMATICS", "− ± × ÷ ≠ ≤ ≥ ≈ ∞ √ ∑ ∫ ° ‰", regular),
        ("ARROWS & KEYS", "← ↑ → ↓ ↔ ↕ ↗ ↘ ↵ ↻ ⌘ ⌥ ⇧ ⌃", bold),
        ("INTERFACE", "✓ ✕ ☰ ■ □ ● ○ ◆ ◇ ▲ △ ▶ ▷ ★ ☆", regular),
    ]
    for index, (title, text, face) in enumerate(rows):
        y = 449 + index * 78
        elements.extend([
            line(49,y,671,y,rule),
            label(title,49,y+19,copper,size=10),
            face.set(text,49,y+58,35,ink,width=622),
        ])
    elements.extend([
        line(49,842,671,842,ink),
        label("TOOS  /  REGULAR & BOLD",49,869,ink,size=11),
    ])
    return picture("TOOS figures and symbols. Mongolian figures and punctuation in horizontal and vertical samples.", elements)

if __name__ == "__main__":
    regular, bold = (Typesetter("toos", weight) for weight in ("Regular", "Bold"))
    (PROOFS / "toos-cover.svg").write_text(cover(regular, bold) + "\n")
    (PROOFS / "toos-proof.svg").write_text(neutral(regular, bold) + "\n")
    (PROOFS / "toos-symbols.svg").write_text(symbols(regular, bold) + "\n")
