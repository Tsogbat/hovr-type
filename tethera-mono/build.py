"""Build the hovr.type Tethera Mono family from the bundled OFL variable masters."""
import subprocess
import sys
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

from text_shapes import DRAWINGS, draw_text

from fontTools import subset  # Registers the GSUB pruning methods.
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables.TupleVariation import TupleVariation
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "fonts"
STYLES = ("Thin", "ExtraLight", "Light", "Regular", "Medium", "SemiBold", "Bold", "ExtraBold")
GLYPHS = ("I", "L", "E", "F", "uni276F", "uni276E")


def outlines(name, stem):
    """Clockwise filled contours with counter-clockwise holes on the 600-unit cell."""
    bar = round(stem * .90)
    cut = max(12, bar * .52)
    if name == "I":
        a, b = 300-stem/2, 300+stem/2
        return [[(99,0),(99,bar),(a,bar),(a,730-bar),(99,730-bar),
                 (99,730-cut),(99+cut,730),(501,730),(501,730-bar),(b,730-bar),
                 (b,bar),(501,bar),(501,cut),(501-cut,0)]]
    if name == "L":
        return [[(114,0),(114,730),(114+stem,730),(114+stem,bar),(540,bar),
                 (540,cut),(540-cut,0)]]
    if name in ("E", "F"):
        x = 103 + stem
        top = [(103,0),(103,730),(526,730),(526,730-bar+cut),
               (526-cut,730-bar),(x,730-bar),(x,390+bar/2),(478,390+bar/2),
               (478,390-bar/2+cut),(478-cut,390-bar/2),(x,390-bar/2)]
        return [top + ([(x,bar),(526,bar),(526,cut),(526-cut,0)] if name=="E" else [(x,0)])]
    # Shell prompt cuts off the tip vertically so it holds a pixel at text sizes.
    t = 42 + .82*stem
    pts = [(110,43),(344,365),(110,687),(110+t,687),(474,391),
           (474,339),(110+t,43)]
    return [pts if name == "uni276F" else [(600-x,y) for x,y in reversed(pts)]]


def draw(name, stem, italic):
    if name in DRAWINGS:
        return draw_text(name, stem, italic)
    pen = TTGlyphPen(None)
    for contour in outlines(name, stem):
        points = [(round(x + (.1584*(y-278) if italic and not name.startswith('uni276') else 0)),
                   round(y)) for x,y in contour]
        pen.moveTo(points[0])
        for point in points[1:]:
            pen.lineTo(point)
        pen.closePath()
    return pen.glyph()


def customize(font, italic):
    for name in sorted(set(GLYPHS) | DRAWINGS):
        thin, regular, heavy = [draw(name, thickness, italic) for thickness in (49,90,153)]
        regular.recalcBounds(font['glyf'])
        font['glyf'][name] = regular
        font['hmtx'][name] = (600, regular.xMin)
        variations = []
        for peak, master in [(-1,thin),(1,heavy)]:
            deltas = list(master.coordinates - regular.coordinates) + [(0,0)]*4
            variations.append(TupleVariation({'wght':(min(peak,0),peak,max(peak,0))}, deltas))
        font['gvar'].variations[name] = variations
    font['OS/2'].achVendID = 'HOVR'
    font['head'].fontRevision = 1.1


def sync_composite_metrics(font):
    # Accented Latin and Cyrillic letters can reuse a redrawn base outline.
    # Their left bearings must follow its new bounds in each exported face.
    glyf = font['glyf']
    for name in font.getGlyphOrder():
        glyph = glyf[name]
        if glyph.isComposite():
            glyph.recalcBounds(glyf)
            advance, _ = font['hmtx'][name]
            font['hmtx'][name] = (advance, glyph.xMin)


def identify(font, family, style, variable):
    names = font['name']
    ps = family.replace(' ','') + '-' + style.replace(' ','')
    base = style.removesuffix(' Italic')
    legacy_family = family if base in ('Regular','Bold','Italic') else family+' '+base
    legacy_style = style if legacy_family == family else ('Italic' if 'Italic' in style else 'Regular')
    meta = {0:names.getDebugName(0).split('\n')[0]+'\nCopyright 2026 hovr.type (Tethera Mono modifications)',
            1:legacy_family, 2:legacy_style, 3:'1.100;HOVR;'+ps+(';VF' if variable else ''),
            4:family+' '+style, 5:'Version 1.100', 6:ps, 8:'hovr.type',
            9:'Philipp Nurullin, Konstantin Bulenkov; Tethera Mono adaptations by hovr.type',
            10:'A terminal typeface by hovr.type adapted from JetBrains Mono 2.304.',
            16:family,17:style}
    if variable:
        meta[25] = family.replace(' ','') + ('Italic' if 'Italic' in style else '')
    for id_ in set(meta) | {7,11,12,25}:
        names.removeNames(nameID=id_)
    for id_, value in meta.items():
        names.setName(value,id_,3,1,0x409)


def emit(font, folder, stem, flavor=None):
    path = OUT / folder / (stem + ('.woff2' if flavor else '.ttf'))
    path.parent.mkdir(parents=True,exist_ok=True)
    font.flavor = flavor
    font.save(path)
    font.flavor = None


def build():
    for no_ligatures in (False, True):
        family = 'Tethera Mono NL' if no_ligatures else 'Tethera Mono'
        prefix = family.replace(' ','')
        for italic in (False,True):
            source = 'JetBrainsMono' + ('-Italic' if italic else '') + '[wght].ttf'
            font = TTFont(ROOT/'upstream'/source, recalcTimestamp=False)
            customize(font,italic)
            sync_composite_metrics(font)
            if no_ligatures:
                layout = font['GSUB']
                tags = {f.FeatureTag for f in layout.table.FeatureList.FeatureRecord}
                layout.subset_feature_tags(tags - {'calt','liga','dlig'})
                layout.prune_lookups()
            style = 'Italic' if italic else 'Regular'
            identify(font,family,style,True)
            stem = prefix + ('-Italic' if italic else '') + '[wght]'
            emit(font,'variable',stem)
            emit(font,'web',stem,'woff2')
            for weight, base in enumerate(STYLES,1):
                style = ('' if base=='Regular' else base+' ')+'Italic' if italic else base
                static = instantiateVariableFont(font,{'wght':100*weight})
                sync_composite_metrics(static)
                identify(static,family,style,False)
                # Match platform RIBBI flags to the style-linked legacy family.
                bold = base == 'Bold'
                static['head'].macStyle = int(bold) | (int(italic)<<1)
                os2 = static['OS/2']
                os2.fsSelection &= ~0x61
                os2.fsSelection |= int(italic) | (int(bold)<<5) | (int(not italic and not bold)<<6)
                emit(static,'static-nl' if no_ligatures else 'static',prefix+'-'+style.replace(' ',''))
    subprocess.run([sys.executable, str(ROOT / 'specimen.py')], check=True)
    with ZipFile(ROOT/'Tethera-Mono-1.100.zip','w',ZIP_DEFLATED) as z:
        for path in sorted(OUT.rglob('*')):
            if path.is_file():
                z.write(path,path.relative_to(ROOT))
        for name in ('OFL.txt', 'README.md', 'Specimen.png', 'Text-proof.png', 'build.py', 'specimen.py', 'text_shapes.py', 'reference/TetheraMono-1.000-Regular.ttf', 'requirements.txt'):
            z.write(ROOT / name, name)
        for path in sorted((ROOT / 'upstream').iterdir()):
            z.write(path, path.relative_to(ROOT))


if __name__ == '__main__':
    build()
