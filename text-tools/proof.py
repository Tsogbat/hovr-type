"""Typeset every cut from disk in its own family. Requires Pillow with Raqm."""
from PIL import Image,ImageDraw,ImageFont
from build import ROOT,FACES,WEIGHTS,RELEASE
from test import MN,BASE,EXTRA

for d in FACES:
    path=ROOT/d
    paper,ink,accent={
        'relay':('#ee592e','#14140f','#fff0de'),
        'datum':('#cad8f1','#0c1a2a','#2148cd'),
        'folio':('#f5ecdf','#191514','#a01c3d')
    }[d]
    im=Image.new('RGB',(1920,2360),paper)
    draw=ImageDraw.Draw(im)
    def line(text,x,y,size,width,style='Regular',color=ink,features=None):
        def font(size):
            return ImageFont.truetype(str(path/'fonts'/(d.title()+'-'+style+'.ttf')),size)
        f=font(size)
        w=draw.textlength(text,font=f,features=features)
        if w>width:f=font(int(size*width/w))
        draw.text((x,y),text,font=f,anchor='ls',fill=color,features=features)
    def rule(y):draw.line((90,y,1830,y),fill=ink,width=2)
    line('hovr.type',90,100,52,370,'Medium')
    line(RELEASE[d],792,100,52,510,'Medium')
    line('0.100   /   PROOF',1430,100,40,400)
    rule(142)
    line('Hovr '+d.title(),76,416,283,1730,'SemiBold')
    rule(496)
    line('ROMAN',265,565,36,450,'Medium')
    line('ITALIC',1080,565,36,450,'Medium')
    for j,name in enumerate(WEIGHTS):
        y=674+j*100
        line(str(100*(j+1)),90,y,44,155,'Medium',accent)
        it=name+'Italic' if name!='Regular' else 'Italic'
        line('Өглөө  Үүл  01',260,y,92,760,name)
        line('Quarter  78',1075,y,92,740,it)
    rule(1536)
    line(MN,90,1642,72,1740)
    line(MN.lower(),90,1733,72,1740)
    line('ABCDEFGHIJKLMNOPQRSTUVWXYZ  abcdefghijklmnopqrstuvwxyz',90,1826,67,1740)
    line('0123456789   ₮ € $ £ ¥ ₽   © ® ™   — № % & @ #   → ↘   × ± ≈ ≠ ∞',90,1922,68,1740)
    rule(1990)
    line('liga',90,2113,48,210,'Medium',accent)
    line('   '.join(BASE),345,2113,90,1440,features=['liga'])
    line('dlig',90,2230,48,210,'Medium',accent)
    line('   '.join(EXTRA),345,2230,66,1440,features=['dlig'])
    im.save(path/'proof.png')
