"""Render compact comparison sheets with Pillow and HarfBuzz through RAQM."""

from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import Image,ImageDraw,ImageFont,features
from build import MONGOL, WEIGHTS

ROOT=Path(__file__).resolve().parents[1]
HOUSE=ROOT/'tethera-mono/fonts/static/TetheraMono-Regular.ttf'
PAPER='#F4EFE1'
INK='#141512'
assert features.check('raqm'), 'Install Pillow built with RAQM to render OpenType samples.'

def proof(family,serial,accent):
    folder=ROOT/family.lower().replace(' ','-')
    (folder/'proof').mkdir(exist_ok=True)
    draw=None

    def type_line(text,y,size,style='Regular',color=INK,x=70,max_width=1460,flags=None):
        file=folder/'fonts'/(family.replace(' ','')+'-'+style+'.ttf') if style else HOUSE
        font=ImageFont.truetype(str(file),size)
        while draw.textlength(text,font=font,features=flags)>max_width:
            font=font.font_variant(size=font.size-1)
        draw.text((x,y),text,fill=color,font=font,anchor='ls',features=flags)

    def setup(title):
        nonlocal draw
        sheet=Image.new('RGB',(1600,2000),PAPER)
        draw=ImageDraw.Draw(sheet)
        draw.rectangle((71,62,81,103),fill='#ba8c36')
        type_line('hovr.type',95,30,None,x=105)
        type_line('hovr / '+serial,95,30,None,x=620)
        type_line(title,95,30,None,x=1145)
        draw.line((70,131,1530,131),fill=INK,width=2)
        return sheet

    for style in ('Thin','Regular','Black'):
        sheet=setup(family+' '+style)
        def sample(s,y,size=96,flags=None): type_line(s,y,size,style,flags=flags)
        type_line(family,414,300,style,accent)
        sample('ABCDEFGHIJKLMNOPQRSTUVWXYZ',584,109)
        sample('abcdefghijklmnopqrstuvwxyz',708,108)
        sample(MONGOL[:18]+' '+MONGOL[18:],854,96)
        sample(MONGOL.lower()[:18]+' '+MONGOL.lower()[18:],965,100)
        sample('Өглөөний үүл  —  Өндөр уулс',1105,118)
        sample('0123456789   ¼  ½  ¾  ⅞  ⁸  ₂   ₮  €  $  ¥  ₹  ₽  £  №',1242,88)
        sample('! ? . , : ; … « » “ ” © ® ™ @ # % & * / + − ÷ = ± ≤ ≥ ≠ →',1358,81)
        sample('ÀÁÄÆ Ç Ð Ñ Ô Ö Ø Œ Ü ß Š č ě ð ł ď ő ş ž ŵ ÿ',1472,86)
        draw.line((70,1522,1530,1522),fill=INK,width=2)
        type_line('liga',1580,29,None,accent)
        sample('ffi ffl ffj ff fi fl ft fj tt',1678,92)
        type_line('dlig',1757,29,None,accent)
        sample('st ct fb fh fk oo sp sk rt ri ll ss th ch ck ti tr ſt Th ST OO ОО',1848,81,['dlig'])
        sample('ӨӨ ҮҮ ТТ ЛЛ ст от пр тр тт лл оо өө үү уу аа ээ нг',1940,78,['dlig'])
        sheet.save(folder/'proof'/(style+'.png'))

    if family=='Rekha':
        sheet=Image.new('RGB',(1910,980),'#F7EDDB')
        draw=ImageDraw.Draw(sheet)
        for words,y in [('арван хоёр толгойт',228),('мангасын орон',443),
                        ('хятад',660),('шарай голын орон',877)]:
            type_line(words,y,205,'Regular','#562C1D',x=100,max_width=1710)
        sheet.save(folder/'proof'/'Map.png')
    sheet=setup(family+'  '+TTFont(folder/'fonts'/(family+'-Regular.ttf'))['name'].getDebugName(5).split()[-1])
    type_line(family,423,321,'Regular',accent)
    for i,(weight,style) in enumerate(WEIGHTS.items()):
        y=599+i*162
        type_line(str(weight),y,33,None,accent)
        type_line('Өглөөний үүл   Office   27',y,128,style,x=222,max_width=1300)
    draw.line((70,1938,1530,1938),fill=INK,width=2)
    sheet.save(folder/'proof'/'Weights.png')

if __name__=='__main__':
    proof('Rekha','010','#643522')
    proof('Ritsa','011','#243582')
