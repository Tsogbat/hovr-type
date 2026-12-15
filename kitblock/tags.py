"""Render the character sheets and Kitblock's optional glints and swashes."""
from PIL import Image,ImageFont,ImageDraw
from make import HERE,VERSION
from screen import proof,HOUSE,PAPER,INK

proof('Kitblock','016','#851245')
# Use the independent Kitblock release number on the type specimen.
page=HERE/'proof'/'Weights.png'
with Image.open(page) as sheet:
    draw=ImageDraw.Draw(sheet)
    draw.rectangle((1110,48,1550,114),fill=PAPER)
    draw.text((1145,95),'Kitblock  '+VERSION,font=ImageFont.truetype(str(HOUSE),30),fill=INK,anchor='ls')
    sheet.save(page)

image=Image.new('RGB',(1600,2000),'#260E25')
draw=ImageDraw.Draw(image)
gold,paper='#FFCB15','#F0EBDE'

def label(x,y,s):
    draw.text((x,y),s,font=ImageFont.truetype(str(HOUSE),35),fill=paper,anchor='ls')

draw.rectangle((77,63,89,107),fill='#ba8c36')
label(110,102,'hovr.type')
label(648,102,'hovr / 016')
label(1258,102,'Kitblock')
draw.line((76,143,1524,143),fill=paper,width=2)
for i,(text,flags) in enumerate([
    ('Kitblock',[]),('Kitblock',['ss01']),
    ('Өндөр',['ss01','swsh']),('KITBLOCK',['swsh'])]):
    font=ImageFont.truetype(str(HERE/'fonts'/'Kitblock-Black.ttf'),342)
    while draw.textlength(text,font=font,features=flags)>1430:
        font=font.font_variant(size=font.size-1)
    y=264+i*436
    label(75,y,' + '.join(flags) or 'Black')
    draw.text((74,y+286),text,font=font,fill=gold,anchor='ls',features=flags)
image.save(HERE/'proof'/'Marker.png')
