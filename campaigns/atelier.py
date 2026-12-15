"""Six sequences composed from individually shaped type, image plates and original line art."""
from pathlib import Path
from functools import lru_cache
from math import sin,cos,pi,tau
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageOps,ImageFilter,ImageChops
from fontTools.ttLib import TTFont
from catalogue import ROOT,rows
P=Path(__file__).resolve().parent/'plates'
W,H=1080,1350
AA=Image.Resampling.LANCZOS
WEIGHTS='Thin ExtraLight Light Regular Medium SemiBold Bold ExtraBold Black'.split()
WHITE='#fffdf3'
BLACK='#09090a'
def paper(c):
    return Image.new('RGB',(W,H),c)
def plate(name):
    return ImageOps.fit(Image.open(P/(name+'.png')).convert('RGB'),(W,H),AA)
@lru_cache(40)
def font(style,sz):
    path=src.with_name(src.name.replace('-Regular','-'+style))
    return ImageFont.truetype(str(path),sz),TTFont(path).getBestCmap()
@lru_cache(95)
def shape(t,s='Regular',ft=()):
    f,cmap=font(s,720 if len(t)<4 else 290)
    assert all(ord(c) in cmap or c in '᠌' for c in t),(src,t)
    opt=dict(features=list(ft))
    if 0x1800<=ord(t[0])<=0x18af:opt.update(direction='ltr',language='mn')
    l,u,r,b=f.getbbox(t,**opt)
    m=Image.new('L',(r-l+70,b-u+70))
    ImageDraw.Draw(m).text((35-l,35-u),t,font=f,fill=255,**opt)
    return m.crop(m.getbbox())
def stamp(p,m,x,y,c):
    a,b=round(x-m.width/2),round(y-m.height/2)
    p.paste(c,(a,b,a+m.width,b+m.height),m)
def typeon(p,t,x,y,w,h,c,s='Regular',a=0,ft=(),edge=0):
    m=shape(t,s,ft)
    z=min(w/m.width,h/m.height)
    m=m.resize((max(1,round(m.width*z)),max(1,round(m.height*z))),AA)
    if a:m=m.rotate(a,expand=True,resample=Image.Resampling.BICUBIC)
    if edge:
        u=ImageOps.expand(m,edge+3)
        outer=u.filter(ImageFilter.MaxFilter(2*edge+1))
        stamp(p,outer,x,y,BLACK)
    stamp(p,m,x,y,c)
def inked(p,rng,noise=6):
    a=np.array(p,dtype='int16')
    a+=rng.normal(0,noise,(H,W,1)).astype('int16')
    return Image.fromarray(a.clip(0,255).astype('uint8'))
def circle(p,x,y,r,c):
    ImageDraw.Draw(p).ellipse((x-r,y-r,x+r,y+r),fill=c)
def ring(p,t,x,y,r,sz,c,s='Regular',phase=0):
    for k,g in enumerate(t):
        if g==' ':continue
        a=k*tau/len(t)+phase
        typeon(p,g,x+r*sin(a),y-r*cos(a),sz,sz,c,s,-a*180/pi)
def spiral(p,t,x,y,start,end,turns,c,style):
    for j,g in enumerate(t):
        a=tau*turns*j/len(t)
        r=start+(end-start)*j/len(t)
        d=r*tau*turns/len(t)
        if g!=' ':typeon(p,g,x+r*sin(a),y-r*cos(a),d*.83,d,c,style,-a*180/pi)
def paintbrush(p,points,c,width):
    dr=ImageDraw.Draw(p)
    for n,((x,y),(a,b)) in enumerate(zip(points,points[1:])):
        dr.line((x,y,a,b),fill=c,width=max(1,round(width*(sin(n*pi/len(points))**1.8))))
def selvedge(send):
    blue='#211d5e';milk='#f5f2ff';iris='#b7bdf4'
    p=plate('silk')
    typeon(p,'Selvedge',531,298,1030,417,blue,'Italic')
    typeon(p,'Хөвөө',841,1173,329,216,milk,'Regular')
    send(p,'Цайвар нил ягаан торгоны сэмэрсэн ирмэгийн дээр Selvedge, доор Хөвөө гэж өрөв.',0)
    p=paper(blue)
    for j in range(19):
        typeon(p,'S',210+j*36,649+180*sin(.24*j),760,1130,[iris,milk,blue][j%3],'Italic')
    send(p,'Торгоны хуниас мэт ар араасаа хөврөх налуу S үсэг.')
    p=paper(milk)
    for j,(t,s) in enumerate([('Торго','Regular'),('салхинд','Italic'),('намирах','BoldItalic'),('чимээ','Regular')]):
        typeon(p,t,[343,565,530,360][j],275+j*255,[617,905,977,659][j],226,blue,s)
    send(p,'Торго салхинд намирах чимээ гэсэн дөрвөн мөрийг дөрвөн өөр бичлэгээр өрөв.')
    p=paper('#d7d9f7')
    for j,t in enumerate(['a','e','o','ө']):
        typeon(p,t,320+j%2*443,397+j//2*534,567,620,blue,['Italic','Regular','BoldItalic','Bold'][j])
    for j in range(55):
        y=512+j*5
        ImageDraw.Draw(p).line([(x,y+round(111*sin(x/191+j/45))) for x in range(-3,1090,4)],milk,2)
    send(p,'a, e, o, ө үсгийн дундуур олон нарийн утас татав.')
    p=paper(blue)
    for j in range(50):
        a=tau*j/50
        typeon(p,'&',540+335*sin(a),670-335*cos(a),218,288,milk if j%5==0 else iris,'Italic',-j*7.2+27)
    typeon(p,'Хээ',540,665,381,222,milk,'Italic')
    send(p,'Амперсандын нумыг сүлжиж дугуй хээ бүтээв.')
def rekha(send):
    soot='#281b1b'; paperwhite='#ffe5b9'; red='#b6341a'; jade='#10604f'
    # The map opens with the two lines that supplied the lowercase drawings.
    p=plate('palace')
    typeon(p,'арван хоёр толгойт',540,191,937,165,'#592714','Regular')
    typeon(p,'мангасын орон',540,345,734,157,'#592714','Regular')
    send(p,'Арван хоёр толгойт мангасын орон. Шовх уулсын орой дээрх ордноос ногоон гол тахиралдан урсана.',0)

    # The two pen turns in м form a pair of chambers in a carved red seal.
    p=paper('#c23117')
    m=shape('м','Medium')
    m=m.resize((914,round(914*m.height/m.width)),AA)
    m=ImageOps.expand(m,340)
    a=np.array(m)
    from scipy.ndimage import distance_transform_edt
    dist=distance_transform_edt(a<128)
    contour=Image.fromarray(np.uint8((dist>0)&(dist%24<2.3))*255)
    stamp(p,contour,542,676,'#f68a42')
    stamp(p,m,542,676,'#3a140f')
    typeon(p,'мангас',538,1122,510,153,paperwhite,'Medium')
    send(p,'Улаан тамганы төвд зүрхэн хэлбэртэй м үсэг, доор нь мангас гэх үг. Улбар зураасууд үсгийн хүрээг дагана.',10)

    # A midnight dial with a lunar disc at the centre.
    p=paper('#062838')
    rng=np.random.default_rng(6610)
    d=ImageDraw.Draw(p)
    for i in range(1750):
        x,y=rng.random(2)*[1080,1350]
        r=rng.exponential(.9)
        d.ellipse((x-r,y-r,x+r,y+r),fill=['#30535b','#2c4853','#bd9b65'][i%3])
    for rad in (313,323,456,465):
        d.ellipse((540-rad,675-rad,540+rad,675+rad),outline='#dfb05e',width=2)
    for k in range(144):
        t=k*tau/144
        r=497 if k%12==0 else 477
        d.line((540+466*cos(t),675+466*sin(t),540+r*cos(t),675+r*sin(t)),fill='#dfa66e',width=2)
    ring(p,'абвгдеёжзийклмноөпрстуүфхцчшщъыьэюя',540,675,386,61,paperwhite,'Regular')
    circle(p,540,675,245,'#eda94a')
    circle(p,572,639,212,'#ffe7ae')
    typeon(p,'ё',547,668,276,362,'#0b3541','Light')
    typeon(p,'шөнийн тэнгэр',540,1244,423,87,paperwhite,'Light')
    send(p,'Одтой тэнгэрт кирилл цагаан толгойн гучин таван үсгийг тойруулан өрж, сарны голд ё үсэг бичив.',7)

    # The same river turns into the curves of the type.
    p=paper('#063d3e')
    for k in range(-5,28):
        y=k*56
        pts=[(x,y+94*sin(x/209+y/540)+63*cos(x/124-y/250)) for x in range(-2,W+5,4)]
        for dy in (0,7,16):
            ImageDraw.Draw(p).line([(x,z+dy) for x,z in pts],fill=('#287967','#45997e','#43a78a')[dy%3],width=3)
    for line,x,y,width,style in [('гол',365,273,634,'Thin'),('мөрөн',537,684,980,'Medium'),('урсана',598,1082,887,'Black')]:
        typeon(p,line,x+7,y+9,width,347,'#03282e',style,5)
        typeon(p,line,x,y,width,347,paperwhite,style,5)
    send(p,'Усны ногоон долгион дундуур гол мөрөн урсана гэсэн гурван үг улам бүдүүрч тахирлана.',8)

    # A vermilion sun behind a screen of ink ridges.
    p=paper('#f6dfb3')
    circle(p,544,835,373,'#ca3716')
    typeon(p,'Rekha',540,238,970,340,soot,'Regular')
    for j,(base,color) in enumerate(((966,'#de8956'),(1034,'#96402a'),(1120,'#582221'),(1225,'#241b1a'))):
        t=np.arange(W+1)
        line=base+77*np.sin(t/170+j*3.8)+95*np.cos(t/222+j*4.9)+44*np.sin(t/61-j*.4)+22*np.cos(t/27+j*.9)
        for n in range(4):
            line+=np.interp(t,np.arange(0,W+25,24//(n+1)),rng.normal(0,11/(n+1),len(np.arange(0,W+25,24//(n+1)))))
        d=ImageDraw.Draw(p)
        d.polygon([(0,H),*zip(t.tolist(),line.tolist()),(W,H)],fill=color)
        for x in range(0,W,4):
            a=line[x]
            d.line((x,a,x-24,a+int(rng.uniform(30,119))),fill=('#bb5330','#802f22','#44201b','#191414')[j],width=2)
    typeon(p,'үүр цайв',540,682,419,129,paperwhite,'Medium')
    send(p,'Rekha нэрийн доор улаан нар мандаж, уулсын цаана үүр цайв гэсэн хоёр үг тодорно.',10)

def ritsa(send):
    blue='#07154c';ice='#d6e7ff';sky='#375ae8'
    p=plate('snow')
    typeon(p,'Ritsa',536,225,930,372,WHITE,'Medium')
    typeon(p,'Цагаан морь',532,534,491,115,ice,'Light')
    send(p,'Цас бударсан хөх уулсын өмнүүр давхих цагаан морь. Тэнгэр дээр Ritsa, Цагаан морь гэж бичив.',0)
    p=paper(ice)
    # Wind scours the paper around the angled runs.
    d=ImageDraw.Draw(p)
    rng=np.random.default_rng(901)
    for k in range(850):
        x=rng.integers(-300,1080)
        y=rng.integers(0,1550)
        l=rng.integers(25,338)
        d.line((int(x),int(y),int(x+l),int(y-l*.23)),WHITE if k%3 else '#abbfef',int(rng.integers(1,4)))
    for k in range(6):
        typeon(p,'Салхи',372+k*62,208+183*k,705,165,blue if k<3 else sky,WEIGHTS[8-k],13)
    send(p,'Хөх өнгийн Салхи гэдэг үг ташуу чиглэлд алсарна.')
    p=paper(blue)
    for j in range(18):
        pts=[(x,720+291*sin(.006*x+.064*j)+115*sin(.01*x-.06*j)+12*j) for x in range(-10,1100,5)]
        paintbrush(p,pts,sky if j%5 else ice,5+j%3)
    typeon(p,'Дэл',330,300,550,303,WHITE,'Bold')
    typeon(p,'сүүл',738,1161,569,273,ice,'Light')
    send(p,'Дэл, сүүл гэсэн хоёр үгийн завсраар бийрийн хөх татлага долгиолно.')
    p=paper('#082592')
    # A field of fine engraved snow crystals, each with sixfold branching.
    d=ImageDraw.Draw(p)
    rng=np.random.default_rng(23)
    for n in range(315):
        x,y=rng.uniform(0,1080),rng.uniform(0,1350)
        r=rng.exponential(12)
        if n<3:x,y,r=[(888,160,144),(115,603,101),(268,1214,213)][n]
        t=rng.uniform(0,tau)
        for j in range(6):
            a=t+j*pi/3
            d.line((x,y,x+r*cos(a),y+r*sin(a)),'#4267dd',2)
            if r>30:
                for k in (.29,.56,.78):
                    u,v=x+k*r*cos(a),y+k*r*sin(a)
                    for b in (a-1,a+1):d.line((u,v,u+.22*r*cos(b),v+.22*r*sin(b)),'#4267dd',2)
    for n,t in enumerate(['123','456','789','0']):
        typeon(p,t,[353,604,438,884][n],[259,584,922,1164][n],[614,728,690,245][n],306,WHITE if n!=1 else '#8ec0ff',['Light','Regular','Bold','Thin'][n])
    send(p,'Цагаан тоонуудыг жингээр нь ээлжлэн хөх талбайд өрөв.')
    p=paper(ice)
    d=ImageDraw.Draw(p)
    for k in range(1,152):
        pts=[(x,903+75*sin(x*.004+k*.007)+47*sin(x*.012)-.12*x+k*1.94) for x in range(0,1085,4)]
        d.line(pts,fill='#829ee0' if k%4 else WHITE,width=1)
    typeon(p,'Ү',524,538,1130,1210,blue,'Thin')
    typeon(p,'Үүрийн жавар',549,1221,721,149,blue,'Medium')
    send(p,'Нимгэн Ү үсгийн төгсгөл Үүрийн жавар гэсэн мөр лүү шувтарна.')
def bichig(send):
    rub='#ce160c';cream='#f6f0df';blk='#161612'
    m='ᠮᠣᠩᠭᠣᠯ';b='ᠪᠢᠴᠢᠭ᠌'
    p=plate('ink')
    typeon(p,m,382,617,1107,381,rub,'Black',-90)
    typeon(p,b,705,762,973,304,rub,'SemiBold',-90)
    send(p,'Усанд сарних хар бэхэн дээр монгол бичиг гэсэн хоёр үгийг улаанаар босоо бичив.',0)
    p=paper(blk)
    for k in range(9):
        typeon(p,m+' '+b,90+112*k,398+70*k,713,104,cream,WEIGHTS[k],-90)
    send(p,'Зүүнээс баруун тийш даралт нь нэмэгдэх есөн багана монгол бичиг.')
    p=paper(cream)
    for k,c in enumerate('᠐᠑᠒᠓᠔᠕᠖᠗᠘᠙'):
        x=137+k//3*263;y=268+(k%3)*370
        if k==9:y=1010
        typeon(p,c,x,y,303,205,rub if k==9 else blk,'Regular',-90)
    send(p,'Монгол тоо тэгээс ес хүртэл. Сүүлийн есийн тоо улаан өнгөтэй.')
    p=paper(rub)
    typeon(p,'ᠮᠥᠩᠬᠡ',360,665,1148,649,cream,'ExtraBold',-90)
    typeon(p,'ᠲᠩᠷᠢ',834,493,737,357,cream,'Thin',-90)
    send(p,'Мөнх тэнгэр хэмээх үгийг улаан талбайд өөр өөр даралтаар бичив.')
    p=paper(cream)
    for k in range(120):
        u=k/119
        pts=[(520+(334+45*sin(u*4))*cos(a*.013+u*.002)+u*112,619+(415+47*sin(u*5))*sin(a*.013)+u*135) for a in range(11+int(16*u),442+int(47*u))]
        paintbrush(p,pts,blk,2)
    typeon(p,b,523,645,659,266,rub,'Regular',-90)
    send(p,'Тойрог татлагын дунд бичиг хэмээх үг улаанаар үзэгдэнэ.')
def folio(send):
    red='#e02b19';dust='#ffeed7';black='#110e0c'
    p=plate('poppy')
    typeon(p,'Folio',527,244,994,471,dust,'Light')
    typeon(p,'Цэцэг',371,1117,609,295,dust,'Italic')
    typeon(p,'№ 1',908,1169,197,106,dust,'Regular')
    send(p,'Тод улаан намуу цэцгийн дэлбээн дээр цайвар өнгөөр Folio, Цэцэг гэж өрөв.',0)
    p=paper(dust)
    typeon(p,'fi',477,759,1230,1491,black,'BlackItalic')
    typeon(p,'Folio',553,660,835,310,red,'Regular')
    send(p,'Том хар fi холбоосыг улаан Folio гэсэн үгээр хөндлөн огтлов.')
    p=paper(black)
    for k in range(16):
        a=k*tau/16
        typeon(p,'о',531+257*sin(a),513-255*cos(a),196,488,red,'Italic',-a*180/pi+36)
    rng=np.random.default_rng(1503)
    d=ImageDraw.Draw(p)
    for j in range(222):
        a=j*tau/222
        r=rng.uniform(99,202)
        x,y=531+r*sin(a),513-r*cos(a)
        d.line((531,513,x,y),'#ff6b30',2)
        circle(p,x,y,rng.uniform(2,6),dust)
    circle(p,531,513,63,red)
    for j,t in enumerate(('Дэлбээ','нэг нэгээр','унана.')):
        typeon(p,t,[205,600,875][j],989+130*j,[342,467,314][j],117,dust,'Italic')
    send(p,'Налуу о үсгээр бүтээсэн улаан цэцгийн дор Дэлбээ нэг нэгээр унана хэмээн гурван мөр өрөв.')
    p=paper(red)
    for j,t in enumerate(['ÀÁÂ','Бб','Өө','Œœ']):
        typeon(p,t,[423,851,393,606][j],180+j*319,[816,376,658,887][j],309,black if j%2 else dust,['Thin','Bold','Regular','LightItalic'][j])
    send(p,'Улаан цаасан дээр латин, кирилл үсгийн жижиг, том хэлбэрийг хослуулав.')
    p=paper(dust)
    for k in range(9):
        typeon(p,'Навч',229+k*77,137+k*133,398,139,black if k!=4 else red,WEIGHTS[k],-11)
    send(p,'Навч гэдэг үг есөн янзын зузаанаар доош хөвнө.')
def kit(send):
    yellow='#c3ff00';coal='#111112';rose='#ff7ca7'
    glow=('ss01',)
    p=plate('chrome')
    typeon(p,'Kitblock',530,1149,982,318,WHITE,'Black',8,glow,12)
    send(p,'Ногоон дэвсгэр дээрх гялалзсан хром муурын доор цагаан гялбаатай Kitblock нэрийг өрөв.',0)
    p=paper(coal)
    for j,t in enumerate(['abcd','efghi','jklm','nopq','rstu','vwxyz']):
        typeon(p,t,541,149+211*j,925,204,yellow if j!=2 else WHITE,'Black',0,('ss01',))
    send(p,'Ногоон жижиг латин үсгийг дөрвөлжин хэлбэрт шахаж, дундах мөрийг цагаанаар ялгав.')
    p=paper(rose)
    for t,x,y,ww,r,s in [('МЯУ',417,282,719,13,'Medium'),('мяу',659,654,674,-12,'ExtraBold'),('МЯУ!',512,1037,908,9,'Black')]:
        typeon(p,t,x+22,y+27,ww,381,coal,s,r,glow,12)
        typeon(p,t,x,y,ww,381,yellow if t=='мяу' else WHITE,s,r,glow,10)
    send(p,'Ягаан цаасан дээр наасан гурван Мяу бичиг өөр өөр чигт хэлтийнэ.')
    p=paper(yellow)
    spiral(p,'1234567890'*6,540,653,35,596,3.04,coal,'Black')
    send(p,'Бүдүүн хар тоонууд төвөөс гадагш хуйлран томорно.')
    p=paper('#171719')
    rng=np.random.default_rng(333)
    d=ImageDraw.Draw(p)
    for _ in range(12058):
        t=rng.uniform(0,tau)
        r=rng.normal(440,54)
        a=556+r*cos(t);b=692+r*sin(t)*.93+79*cos(t)
        rr=rng.exponential(1.65)
        d.ellipse((a-rr,b-rr,a+rr,b+rr),fill=rose)
    typeon(p,'KIT',458,470,773,439,WHITE,'Black',11,glow)
    typeon(p,'BLOCK',527,827,974,360,yellow,'Black',11,('ss01','swsh'))
    send(p,'Ягаан будгийн цацлага дунд KIT, BLOCK үгийг цагаан, ногоон хоёр мөрөөр бичив.')
def render(i,save):
    global src
    src=ROOT/rows[i-1]['source']
    font.cache_clear()
    shape.cache_clear()
    rng=np.random.default_rng(2026+i)
    def send(p,alt,texture=5):
        save(inked(p,rng,texture) if texture else p,alt)
    {2:selvedge,10:rekha,11:ritsa,12:bichig,15:folio,16:kit}[i](send)
