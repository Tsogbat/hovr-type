"""Render the family specimen and package the built fonts. Requires Pillow with Raqm."""
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from PIL import Image, ImageDraw, ImageFont, features

from build import FONTS, PROOFS, ROOT, SOURCE, SYMBOLS, TEXT, WEIGHTS


def style_id(weight, italic):
    if italic:
        return "Italic" if weight == "Regular" else weight + "Italic"
    return weight


def specimen():
    if not features.check("raqm"):
        raise RuntimeError("OpenType proofing requires Pillow with Raqm.")
    paper, dark = "#F3F3ED", "#17181B"
    accent = "#C5D0FF"
    width = 1200
    sheet = Image.new("RGB", (width, 1470), paper)
    pen = ImageDraw.Draw(sheet)
    annotations = Path("/System/Library/Fonts/Supplemental/Arial.ttf")
    label = ImageFont.truetype(str(annotations) if annotations.exists() else "DejaVuSans.ttf", 20)

    def face(style, size):
        return ImageFont.truetype(FONTS / f"DenseDisplay-{style}.ttf", size)

    def fitted(text, style, max_width, max_size):
        size = max_size
        while size > 20:
            font = face(style, size)
            x0, _, x1, _ = font.getbbox(text, anchor="ls")
            if x1-x0 <= max_width:
                return font
            size -= 1
        return face(style, size)

    def caption(x, baseline, text, color=dark, right=False):
        pen.text((x,baseline),text,font=label,fill=color,anchor="rs" if right else "ls")

    # Same type settings as an upright caption, shown directly from the desktop font.
    pen.rectangle((0,0,width,411),fill=dark)
    caption(46,51,"Dense Display Black",paper)
    caption(width-46,51,"900   /   0.700",paper,True)
    hero = "What’s your style?"
    headline = fitted(hero,"Black",width-92,230)
    left,top,right,bottom = headline.getbbox(hero,anchor="ls")
    baseline = 91-top
    pen.text(((width-right-left)/2,baseline),hero,font=headline,fill=paper,anchor="ls")
    sheet.crop((0,0,width,412)).save(PROOFS/"DenseDisplay-Caption.png",optimize=True)

    pen.rectangle((0,412,width,589),fill=accent)
    caption(46,456,"Caption size",dark)
    short = "you had to be there."
    pen.text((44,542),short,font=face("Black",75),fill=dark,anchor="ls")
    pen.text((width-47,542),"Өглөөний үүл.",font=face("Black",75),fill=dark,anchor="rs")
    caption(46,645,"Weight")
    caption(268,645,"Upright")
    caption(760,645,"Italic")
    for i,(weight,number,_) in enumerate(WEIGHTS):
        y = 667 + 123*i
        pen.line((46,y,width-46,y),fill="#B4B5AC")
        caption(46,y+62,f"{weight}  {number}")
        for x,italic in ((264,False),(754,True)):
            font = fitted("Camera roll",style_id(weight,italic),385,84)
            pen.text((x,y+99),"Camera roll",font=font,fill=dark,anchor="ls")

    foot = 1176
    pen.rectangle((0,foot,width,sheet.height),fill=dark)
    caption(46,foot+46,"Standard ligatures",paper)
    caption(622,foot+46,"Discretionary ligatures",paper)
    pen.text((44,foot+138),"ff   fi   fl   ffi   ffl",font=face("Bold",74),fill=paper,anchor="ls",features=["liga"])
    pen.text((619,foot+131),"<-   ->   !=   <=>   +/-",font=face("Bold",63),fill=paper,anchor="ls",features=["dlig"])
    pen.line((46,foot+168,width-46,foot+168),fill="#525355")
    caption(46,foot+229,"Latin  /  Mongolian Cyrillic",paper)
    pen.text((width-46,foot+242),"0123456789",font=face("Medium",55),fill=paper,anchor="rs")
    target = PROOFS/"DenseDisplay-Specimen.png"
    sheet.crop((0,0,width,foot+274)).save(target,optimize=True)
    return target


def package(proof):
    target = ROOT / "DenseDisplay-Family.zip"
    css = []
    with ZipFile(target,"w",compression=ZIP_DEFLATED,compresslevel=8) as archive:
        for weight, number, _ in WEIGHTS:
            for italic in (False,True):
                stem = "DenseDisplay-" + style_id(weight,italic)
                archive.write(FONTS/(stem+".ttf"), "Desktop/"+stem+".ttf")
                archive.write(FONTS/(stem+".woff2"), "Web/"+stem+".woff2")
                ufo = SOURCE/(stem+".ufo")
                for source in sorted(ufo.rglob("*")):
                    if source.is_file() and not source.name.startswith("."):
                        archive.write(source,"Sources/"+source.relative_to(SOURCE).as_posix())
                css.append(
                    '@font-face {\n  font-family: "Dense Display";\n'
                    f'  src: url("{stem}.woff2") format("woff2");\n'
                    f'  font-weight: {number};\n  font-style: {"italic" if italic else "normal"};\n'
                    '  font-display: swap;\n}\n'
                )
        archive.writestr("Web/DenseDisplay.css","\n".join(css))
        for name in ("build.py","family_design.py","release.py"):
            archive.write(ROOT/name,"Sources/"+name)
        archive.write(proof,proof.name)
        archive.write(PROOFS/"DenseDisplay-Caption.png","DenseDisplay-Caption.png")
        archive.write(ROOT/"OFL.txt","OFL.txt")
        symbols = "\n".join(f"  {seq:<5} {char}" for seq,char in SYMBOLS.items())
        guide = (
            "Dense Display 0.700\n\n"
            "For the heavy, tightly packed caption style, select Dense Display Black, upright.\n"
            "Install the eight TTFs in Desktop. In your font menu, choose Dense Display.\n"
            "Regular, Medium, Bold and Black have matching italics.\n\n"
            "Standard ligatures (liga)\n"
            f"  {', '.join(TEXT)}. They appear automatically in apps that support standard ligatures.\n\n"
            "Discretionary ligatures (dlig)\n"
            "  Enable Discretionary Ligatures in the app's OpenType controls for the following substitutions.\n"
            f"{symbols}\n  You can also type or paste the symbol itself.\n\n"
            "Web\n"
            "  Keep the WOFF2 files alongside DenseDisplay.css and import the stylesheet.\n"
            '  Use font-family: "Dense Display"; with font-weight: 400, 500, 700 or 900 and\n'
            "  font-style: normal or italic. Enable symbol substitutions on selected text with\n"
            "  font-variant-ligatures: common-ligatures discretionary-ligatures;\n\n"
            "Editable sources\n"
            "  Open any of the eight UFOs in a UFO-capable font editor. To regenerate all UFOs and\n"
            "  fonts from the Python designs, run build.py with fonttools, brotli and skia-pathops.\n"
            "  Run release.py with Pillow (Raqm enabled) to regenerate the specimen and ZIP.\n"
            "\nLicense\n"
            "  SIL Open Font License 1.1, with Reserved Font Name \"Dense Display\". See OFL.txt.\n"
        )
        archive.writestr("Read me.txt",guide)
    return target


if __name__ == "__main__":
    print(package(specimen()))
