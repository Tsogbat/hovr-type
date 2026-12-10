"""Render a two-column specimen using the shipped static fonts and HarfBuzz via Pillow."""
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
S = 2
W, H = 1160, 1156
PAPER, INK, GOLD, RULE = '#f2efe8', '#171913', '#dda93b', '#aea999'
im = Image.new('RGB', (W*S,H*S), PAPER)
d = ImageDraw.Draw(im)


@lru_cache
def face(style, size):
    return ImageFont.truetype(str(ROOT/'fonts/static'/f'TetheraMono-{style}.ttf'), size*S)


def line(x,y,s,size,style='Regular',color=INK,features=None):
    d.text((x*S,y*S),s,font=face(style,size),fill=color,anchor='ls',features=features)


def box(x,y,w,h,col):
    d.rectangle((x*S,y*S,(x+w)*S-1,(y+h)*S-1),fill=col)


box(42,35,10,27,GOLD)
line(65,56,'hovr.type',22,'SemiBold')
line(830,55,'TERMINAL FAMILY   /   1.100',17)
box(42,78,1076,1,INK)
line(36,219,'Tethera Mono',142,'Medium')
line(44,276,'A typeface for the Tethera terminal.',27)
line(761,275,'100–800   UPRIGHT + ITALIC',21,'Italic')
box(0,319,W,292,INK)
line(43,364,'Tethera Terminal',18,'Medium',GOLD)
line(43,410,'❯ rg -n "return config"',27,'Regular',PAPER,['-calt'])
line(43,450,'42:    return config',27,'Regular',PAPER)
line(43,509,'Өгөгдөл  Үсэг  Ёс',27,'Medium',PAPER)
line(43,560,'0OӨ  1Il  rn/m  [02:17]',22,'Regular','#cbcbbd')
box(581,353,1,219,'#646859')
line(627,364,'Lowercase / Regular',18,'Regular',GOLD)
line(618,468,'render',114,'Regular',PAPER)
line(620,550,'config',79,'Italic',PAPER)
line(43,674,'Weight',28,'Medium')
line(338,674,'Upright',28,'Medium')
line(746,674,'Italic',28,'Medium')
styles = ('Thin','ExtraLight','Light','Regular','Medium','SemiBold','Bold','ExtraBold')
for i,style in enumerate(styles):
    y=725+i*47
    box(42,y-34,1076,1,RULE)
    line(44,y,str((i+1)*100),19)
    line(109,y,style,18)
    line(337,y,'return config;',25,style)
    line(746,y,'Өө Үү  // name',25,'Italic' if style=='Regular' else style+'Italic')
box(42,1083,1076,1,INK)
line(43,1120,'hovr.type  /  Adapted from JetBrains Mono 2.304',17)
line(898,1120,'SIL OFL 1.1',17)
im.save(ROOT/'Specimen.png',optimize=True)

# Keep both cuts at identical size, contrast, advance and line spacing.
from io import BytesIO

def comparison():
    plate = Image.new('RGB', (1160*S, 610*S), INK)
    canvas = ImageDraw.Draw(plate)
    canvas.line((580*S, 27*S, 580*S, 583*S), fill='#66685e', width=S)
    previous = (ROOT / 'reference/TetheraMono-1.000-Regular.ttf').read_bytes()
    for x, color, version in ((34, PAPER, '1.000'), (614, PAPER, '1.100')):
        def sample(y, words, size):
            chosen = (ImageFont.truetype(BytesIO(previous), size*S) if version == '1.000'
                      else face('Regular', size))
            canvas.text((x*S, y*S), words, font=chosen, fill=color, anchor='ls',
                        features=['-calt'])
        sample(50, f'Tethera Mono  /  {version}', 19)
        sample(167, 'render', 105)
        sample(272, 'aegr 01', 94)
        sample(349, '13 pt', 16)
        sample(383, '❯ rg -n "return config" src/', 17)
        sample(410, 'src/main.py:42:    return config', 17)
        sample(437, '0062  0072  0OӨ  1Il  rn/m  [2:17]', 17)
        sample(505, '16 pt', 16)
        sample(546, 'Өгөгдөл  Үсэг  Ёс', 21)
        sample(580, 'session_name = "tethera"', 21)
    plate.save(ROOT / 'Text-proof.png', optimize=True)


comparison()
