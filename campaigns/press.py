"""Four type studies for hand-pulled editions. All ink starts with the local fonts."""
from pathlib import Path
from functools import lru_cache
from math import sin,cos,pi,sqrt
from contextvars import ContextVar
import json
import numpy as np
from PIL import Image as I, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageChops
from fontTools.ttLib import TTFont

ROOT=Path(__file__).resolve().parents[1]
FAMILIES=json.loads((ROOT/'catalogue.json').read_text())['families']
W,H=1080,1350
Y,X=np.ogrid[:H,:W]
Y=Y.astype('f');X=X.astype('f')
S=(W,H)
LA=I.Resampling.LANCZOS
BI=I.Resampling.BICUBIC
TAU=2*pi
SOURCE=ContextVar('source')


def paper(c):
    return I.new('RGB',S,c)


def mask():
    return I.new('L',S)


def tone(a):
    return I.fromarray(np.clip(a,0,255).astype('uint8'))


def over(p,m,c):
    p.paste(c,(0,0,W,H),m)


def dab(p,m,x,y,c=255,center=True):
    x=round(x-m.width/2 if center else x)
    y=round(y-m.height/2 if center else y)
    p.paste(c,(x,y,x+m.width,y+m.height),m)


def scale(m,w=None,h=None):
    return m.resize((max(1,round(w or h*m.width/m.height)),max(1,round(h or w*m.height/m.width))),LA)


def spin(m,a):
    return m.rotate(a,BI,expand=True)


def samples(m,x,y,outside=0):
    # Output paper coordinates → sampling coordinates. Bilinear interpolation
    # retains the fine cuts in white strokes during the nonlinear projections.
    a=np.asarray(m)
    xx=np.broadcast_to(x,(H,W)).astype(np.float32)
    yy=np.broadcast_to(y,(H,W)).astype(np.float32)
    ix=np.floor(xx).astype(np.int32);iy=np.floor(yy).astype(np.int32)
    valid=(ix>=0)&(iy>=0)&(ix<m.width-1)&(iy<m.height-1)
    u=xx-ix;v=yy-iy
    ix=np.clip(ix,0,m.width-2);iy=np.clip(iy,0,m.height-2)
    low=a[iy,ix]*(1-u)+a[iy,ix+1]*u
    high=a[iy+1,ix]*(1-u)+a[iy+1,ix+1]*u
    return tone(np.where(valid,low*(1-v)+high*v,outside))


def screen(level,pitch=8,a=.27):
    # Two crossed drum screens. Compare to a local density, rather than
    # overlaying a uniform grid of dots on the highlights and shadows.
    t=TAU/pitch
    u=(X*cos(a)+Y*sin(a))*t;v=(Y*cos(a)-X*sin(a))*t
    return tone(((np.cos(u)+np.cos(v))*.25-.5+level)*880+125)


@lru_cache(30)
def cm(path):
    return TTFont(path).getBestCmap()


@lru_cache(80)
def face(path,size):
    return ImageFont.truetype(str(path),size)


def txt(t,s='Regular',w=None,h=None,sz=360,dlig=False):
    m=letters(t,s,sz,dlig)
    return scale(m,w,h) if w or h else m


@lru_cache(110)
def typeset(path,t,sz,dlig):
    f=face(path,sz)
    assert not set(t)-{chr(k) for k in cm(path)},(path,t)
    opts={'features':['dlig']} if dlig else {}
    l,b,r,tb=f.getbbox(t,**opts)
    m=I.new('L',(r-l+30,tb-b+30))
    ImageDraw.Draw(m).text((15-l,15-b),t,font=f,fill=255,**opts)
    return m.crop(m.getbbox())


def letters(t,s,sz,dlig):
    src=SOURCE.get()
    return typeset(src.with_name(src.name.replace('-Regular','-'+s)),t,sz,dlig)


def field(rng,k):
    v=rng.standard_normal((H//k+2,W//k+2),dtype='f')
    return np.asarray(I.fromarray(v).resize(S,BI))


def press(p,seed,grain,wear=0):
    rng=np.random.default_rng(seed)
    n=rng.standard_normal((H,W),dtype='f')
    rgb=np.asarray(p).astype('f')
    if wear:
        fiber=field(rng,3)
        density=field(rng,39)*.42+fiber*.61+n*.71
        rubbed=np.clip((density-2.08)*.6,0,1)*wear
        rgb+=rubbed[:,:,None]*([229,225,204]-rgb)
        rgb*=1-np.clip((-density-2.29)*.5,0,.84)[:,:,None]*wear
    signal=(n*.71+field(rng,2)*.52+field(rng,14)*.24+field(rng,93)*.18)*grain
    return I.fromarray(np.clip(rgb+signal[:,:,None],0,255).astype('uint8'))


def tethera(send):
    # A radio signal opens in a cascade of stretched magnetic tape.
    coal='#0c1019';ion='#b1ffe9';blue='#1654ef'
    p=paper(coal)
    strip=I.new('L',(1280,2000))
    for j in range(23):
        style=['Thin','Light','Medium','Bold','ExtraBold'][min(4,abs(j-11)//2)]
        m=txt('Tethera',style,w=956,h=72)
        dab(strip,m,640,j*89+20)
    t=(X-528)/625
    v=Y-677
    wave=np.cos(t*3.12+.56)*85+37*np.sin(t*7.5-.7)
    ky=v-wave
    ramp=np.sign(ky)*(np.abs(ky)*.83+.00013*ky**2)
    s=samples(strip,X+100+20*np.sin(ky/129),1002+ramp+np.sign(ky)*72)
    over(p,s,ion)
    # The inverse band once belonged to the same sheet of type.
    center=samples(txt('Mono','ExtraBold',w=1018,h=340),X-29,ky+175)
    cut=tone((194-np.abs(ky))*216)
    over(p,cut,blue)
    over(p,center,'#ecff82')
    send(p,'Tethera гэсэн цайвар ногоон үг долгиолон давтагдана. Дунд нь хөх туузан дээр Mono гэсэн шар үг тодорно.',7,.15)

    # An ASCII moon printed one character at a time. The terminator follows
    # the surface normal, with less reflected light in the craters.
    p=paper('#071619')
    rng=np.random.default_rng(133)
    x0,y0,r=573,558,501
    symbols='.,:;i!|/vx*oQ@'
    cells=[txt(c,'Bold',sz=24) for c in symbols]
    craters=[]
    for j in range(39):
        phi=rng.uniform(0,TAU);k=rng.uniform(0,.96)
        craters.append((cos(phi)*k,sin(phi)*k,rng.uniform(.022,.175)))
    for py in range(2,H,15):
        for px in range(1,W,12):
            x=(px-x0)/r;y=(py-y0)/r;z2=1-x*x-y*y
            if z2<0:
                if rng.random()<.023:dab(p,cells[0],px,py,'#60c4aa')
                continue
            z=sqrt(z2)
            light=.2+.84*max(0,-x*.76-y*.45+z*.31)
            for cx,cy,rr in craters:
                d=(x-cx)**2+(y-cy)**2
                if d<rr**2:light*=.62+.24*(x-cx)/rr
                elif d<(rr+.018)**2:light+=.08
            j=max(0,min(len(cells)-1,int((light+rng.normal(0,.045))*len(cells))))
            dab(p,cells[j],px,py,['#234c42','#41c2ad','#ceffd5'][0 if j<3 else (1 if j<9 else 2)])
    dab(p,txt('Сар','ExtraLight',w=569),357,1138,'#daff74')
    send(p,'Цэг, таслал, үсэг тэмдэгтээр сарны гэрэл сүүдэр, тогоонуудыг урлажээ. Харанхуйд Сар гэсэн үг гэрэлтэнэ.',6,.04)

    # A folded recording of a phrase. Each line has a different duration.
    p=paper('#d5ff68')
    t=X/W;v=Y/H
    bell=np.exp(-((t-.53)/.31)**2)
    phase=Y+260*np.cos(2.7*t+1)*np.sin(4.3*v+.9)+np.sin(14*t+5*v)*bell*43
    over(p,tone((np.cos(phase*.53)+.02)*595),coal)
    for y,s in [(317,'чимээг'),(651,'чагна')]:
        m=txt(s,'ExtraBoldItalic',w=968,h=270)
        lay=mask();dab(lay,m,527,y+150)
        outline=lay.filter(ImageFilter.MaxFilter(19))
        over(p,outline,'#d5ff68')
        over(p,lay,coal)
    send(p,'Шар ногоон дэвсгэр дээгүүр дууны нарийн долгио нугаларч, чимээг чагна гэсэн үгс тодорно.',7,.13)

    # An at-sign made with opposing dot screens, slightly out of register.
    p=paper('#eee9d9')
    a=txt('@','ExtraBold',w=1139,h=1288)
    plate=mask();dab(plate,a,532,666)
    sig=np.asarray(plate.filter(ImageFilter.GaussianBlur(14)))/255
    a1=screen(sig*.83,18,.56);a2=screen(sig*.87,18,-.57)
    over(p,ImageChops.offset(a1,-16,11),'#ff4938')
    over(p,a2,'#1034ad')
    over(p,ImageChops.multiply(a2,ImageChops.offset(a1,-16,11)),coal)
    m=txt('хаанаас','Regular',w=652)
    plate=mask();dab(plate,m,529,679)
    over(p,plate.filter(ImageFilter.MaxFilter(21)), '#eee9d9')
    over(p,plate,coal)
    send(p,'Улаан, хөх цэгэн хэвлэлээр аварга @ тэмдэг бүтээж, дундуур нь хаанаас гэж бичжээ.',10,.48)

    # An inward-spiralling voice, the spaces closing to a single point.
    p=paper('#091a28')
    seq='сонсогдоно    сонсогдоно    '
    a=-1.4;r=832.
    j=0
    while r>21:
        em=r*.24
        adv=em*.64
        c=seq[j%len(seq)]
        if c!=' ':
            t=txt(c,'Regular' if r>250 else 'Bold',sz=220)
            m=scale(t,w=max(3,t.width*em/220))
            rot=spin(m,-a*180/pi-90)
            dab(p,rot,601+cos(a)*r,634+sin(a)*r,'#a7faee' if j%len(seq)<14 else '#3f80f8')
        j+=1
        a+=adv/r
        r-=adv*.047
    dab(p,txt('*','Thin',w=49),601,634,'#f9fc63')
    send(p,'Сонсогдоно гэсэн үг оюу, хөх өнгөөр мушгиралдан нарийссаар голын жижиг одонд хүрнэ.',6,.05)


def dense(send):
    china='#f2eddc';black='#181719';red='#ed2c1d';gold='#f5c642'
    # An accordion-folded broadside. A single relief impression carries
    # both words across its ridge, with a different exposure on each face.
    p=paper(china)
    m=I.new('L',(1040,1140))
    dab(m,txt('DENSE','Black',w=1027,h=562),520,288)
    dab(m,txt('DISPLAY','Black',w=1027,h=554),520,854)
    folds=np.array([-10,191,317,573,718,975,1100])
    rises=np.array([122,-89,77,-121,64,-131,-48])
    projected=np.array([-10,170,338,528,718,903,1100])
    x=np.interp(X,folds,projected)
    z=np.interp(X,folds,rises)
    y=(Y-665+z)*(1-z*.0003)+570
    a=samples(m,x-21,y)
    b=samples(m,x-24,y+2.7)
    over(p,a,red)
    over(p,b,black)
    shade=np.interp(X,folds,np.array([0,.1,.4,.1,.31,.07,0]))
    reverse=np.isin(np.searchsorted(folds,X),[2,4,6])
    over(p,tone(reverse*np.asarray(a)),red)
    over(p,screen((shade*.62+reverse*.12)*np.clip((660-abs(y-570))/34,0,1),5.1,.2),black)
    send(p,'Хуучин цаасны нугалаа даган DENSE DISPLAY гэсэн аварга үсгүүд хар, улаанаар ээлжилнэ.',11,.48)

    # Cut a shouting mouth out of a granular stock, allowing the raised
    # letters to break across the lip. Its shape is drawn as smooth fields.
    p=paper(red)
    u=(X-591)*.00161;v=(Y-656+X*.27)*.0024
    cheek=np.sqrt(np.maximum(0,1-u**2))
    crest=cheek*(.97+.18*np.exp(-((u-.17)/.14)**2)+.17*np.exp(-((u+.21)/.19)**2)-.11*np.exp(-(u/.153)**2))
    lip=(v>-crest)&(v<cheek*1.22)
    blackness=.64+.19*np.cos(v*8+u*2)+.13*np.sin(37*u+np.cos(v*7))
    over(p,screen(blackness*lip-.1,6.8,-.34),black)
    inner=(v>-.61*cheek**1.5)&(v<.73*cheek**1.2)
    over(p,tone(inner*255),black)
    teeth=inner&(v<-.29)&(np.abs(u)<.75)
    bite=.96-.22*np.abs(np.cos(20*u))**18
    over(p,screen(teeth*bite,6.8,.4),china)
    tongue=inner&(v>.52-.29*np.exp(-((u+.11)/.47)**2))
    over(p,screen((.55+np.cos(u*20)*.17)*tongue,5.7,-.36),red)
    dab(p,spin(txt('ХАШХИР','BlackItalic',w=1004,h=245),14),541,1089,china)
    send(p,'Хар, улаан цэгээр зурсан ангайсан амны доор ХАШХИР гэж цагаанаар ташуу бичжээ.',14,.84)

    # Narrow concrete poetry. The large Ө is knocked out across the grain.
    p=paper(black)
    a=mask()
    rows=['ҮҮЛ','СҮҮДЭР','ҮҮЛ','СҮҮДЭР','ҮҮЛ','СҮҮДЭР']
    for j,v in enumerate(rows):
        m=txt(v,('Medium','Bold')[j%2],w=1031,h=212)
        dab(a,m,540,122+j*221)
    over(p,a,gold)
    knock=mask();dab(knock,txt('Ө','Black',w=849,h=1030),540,673)
    over(p,knock,china)
    over(p,ImageChops.multiply(a,knock),black)
    send(p,'Үүл, сүүдэр гэсэн үгсийн наана аварга Ө үсэг цагаарч, огтлол бүрт өнгө нь солигдоно.',9,.28)

    # Red echoes on the space between typography and sound. Off-centre
    # accumulation makes a monolithic fan, bounded only by the page.
    p=paper(china)
    for j in range(30,-1,-1):
        a=j/30
        m=txt('Чимээ','BlackItalic',w=957*(1-.69*a),h=482*(1-.76*a))
        shape=spin(m,(a-.12)*89)
        cx=540+327*a-441*sin(a*pi)
        cy=1036-791*a
        edge=shape.filter(ImageFilter.MaxFilter(5))
        dab(p,edge,cx,cy,china)
        dab(p,shape,cx,cy,red if j else black)
    send(p,'Чимээ гэсэн үг улаан цуурайгаар дэвүүр мэт дэлгэгдэж, наад захын мөр нь хараар тодорно.',12,.57)

    # Spacing made visible as windows of dusk between tall silhouettes.
    p=paper('#ede4c9')
    rng=np.random.default_rng(4)
    sun=((X-747)**2+(Y-431)**2)<366**2
    over(p,tone(255*sun),red)
    over(p,screen(sun*(.68*(Y/H)**1.81),5,-.56),black)
    for i in range(15):
        x,y=rng.uniform(64,495),rng.uniform(162,572)
        m=spin(txt('v','BoldItalic',sz=72,w=rng.uniform(20,51),h=rng.uniform(7,18)),rng.uniform(-33,32))
        dab(p,m,x,y,black)
    m=txt('ХОТ','Black',w=1086,h=758)
    a=mask();dab(a,m,531,973)
    over(p,a,black)
    layer=mask();draw=ImageDraw.Draw(layer)
    for x in range(4,W,17):
        for y in range(639,H,23):
            if rng.random()>(1.31-y*.00078):draw.rectangle((x,y,x+7,y+12),fill=255)
    over(p,ImageChops.multiply(a,layer),gold)
    send(p,'ХОТ гэсэн өндөр хар үсгүүдийн цонхонд шар гэрэл асаж, жаргаж буй нарны наагуур шувууд ниснэ.',12,.43)


def relay(send):
    # Afterimages. Overprinting the slanted type cuts it back into racing
    # lines. The main impression stays clean above the distressed field.
    purple='#31205d';green='#ccff37';orange='#ff552e'
    ink='#111321';white='#faf6de'
    p=paper(purple)
    plate=mask()
    f=txt('RELAY','BlackItalic',w=970,h=519,sz=670)
    a=spin(f,13)
    for j in range(60):
        cx=278+j*3.5;cy=1410-j*8.48
        dab(plate,a,cx,cy)
    over(p,plate,orange)
    over(p,tone(np.asarray(plate)*(np.cos(Y*.462-X*.107)>(.45-Y/H))),purple)
    for z,c in enumerate([purple,orange,purple,white,purple,green]):
        dab(p,a,492+z*10,904-28*z,c)
    # Ink raked across the top edge in the shape of the italic slash.
    for j in range(19):
        m=spin(txt('/','BlackItalic',w=192,h=345),13)
        dab(p,m,-72+78*j,220-19*j,green)
    send(p,'RELAY гэсэн налуу үг ногоон, цагаан, улбар шар мөр үлдээн нил ягаан дэвсгэр дээр урагшилна.',10,.26)

    # Run an orange ribbon past an extreme wide-angle lens. Set the nearer
    # and farther words off-axis to make the depth legible.
    p=paper('#f3ecdb')
    for j in range(22):
        z=(j/21)**2.55
        k=.052+z
        x=866-328*z
        y=114+900*z
        w=954*k;h=564*k
        m=txt('ЭРЧ','Black',w=w,h=h)
        if j%3==0:color=ink
        else:color=orange
        dab(p,m,x,y,color)
        if j==21:
            inner=ImageOps.invert(m).filter(ImageFilter.MaxFilter(21))
            inner=ImageOps.invert(inner)
            dab(p,inner,x,y,'#f3ecdb')
    send(p,'Баруун дээд булангийн жижиг ЭРЧ үсгүүд ойртох тусам томорч, улаан, хар зурвас болон нийлнэ.',13,.62)

    # Running type, slashed through with its own counters. Each slice
    # catches a different moment in a rotary scanner.
    p=paper(ink)
    b=mask()
    for i,s in enumerate(['УРАГШ','УРАГШ','УРАГШ']):
        m=txt(s,['Thin','Black','Thin'][i],w=1006,h=402)
        dab(b,m,540,226+i*445)
    pitch=Y+X*.84
    offset=np.where(pitch%118<18,93,0)+np.where(pitch%332<5,-73,0)
    s=samples(b,(X-offset)%W,Y)
    over(p,s,'#f4efe1')
    stripe=tone((pitch%118<18)*255)
    over(p,ImageChops.multiply(stripe,s),orange)
    wear=screen(np.exp(-((pitch-1250)/82)**2)*.73,9,-.48)
    over(p,wear,orange)
    send(p,'УРАГШ гэсэн үгийг нарийн, бүдүүн үсгээр гурван мөр давтан өрж, улбар шар зурвасаар ташуу зүсжээ.',14,.53)

    # A rotor built only of the same bevelled R. The near side and the far
    # side trade inks halfway through a turn.
    p=paper(green)
    for j in range(32):
        a=j*TAU/32
        c=ink if j%8 not in [0,1] else '#6548ce'
        w=142+97*(1+sin(a+.4))
        m=spin(txt('R','ExtraBold',w=w,h=365),-a*180/pi+90)
        x=498+427*cos(a);y=715+427*sin(a)
        dab(p,m.filter(ImageFilter.MaxFilter(9)),x,y,green)
        dab(p,m,x,y,c)
    m=spin(txt('эргэх','BoldItalic',w=308),-23)
    dab(p,m,504,694,ink)
    send(p,'Хар, нил ягаан R үсгүүд ногоон дэвсгэр дээр сэнс мэт эргэлдэнэ. Голд нь эргэх хэмээн бичжээ.',8,.21)

    # Under a grainy sky the type becomes the last ridge of a landscape.
    p=paper('#eac7db')
    sky='#4126c2'
    over(p,screen(.6-.38*np.cos(X*.0013+Y*.0046)-Y/H*.2,7.4,.06),sky)
    rng=np.random.default_rng(42)
    heights=[]
    for i in range(8):
        ridge=666+94*i+106*np.cos(.0055*X+i*1.9)+61*np.sin(.0021*X+i*3.4)
        for j in range(4):
            ridge+=np.sin((.038*2**j)*X+rng.random()*5)*(7/(j+1))
        heights.append(ridge)
    for i,ridge in enumerate(heights):
        shape=tone((Y>ridge)*255)
        over(p,shape,'#f1c8cb')
        over(p,screen((.24+i*.095)*(Y>ridge),5.75,.56),sky if i<4 else ink)
        if i==7:
            ridge=622+67*np.cos(.0055*X)+30*np.sin(.0021*X)
            m=txt('Салхи','SemiBoldItalic',w=1008,h=324)
            sub=samples(m,X-37,Y-ridge+330)
            over(p,sub,ink)
    send(p,'Нил ягаан тэнгэрийн доор Салхи хэмээх налуу үг уулсын хяр даган нумарчээ.',13,.56)


def datum(send):
    src=SOURCE.get()
    # A stepped alphabet typeset on two overlapping measures. The spaces
    # create a third, invisible column where the two cases meet.
    cobalt='#2c12e9';pearl='#e6e9fd';berry='#8d1752';petal='#ffc5cb'
    p=paper(cobalt)
    f=face(src.with_name('Datum-Medium.ttf'),81)
    d=ImageDraw.Draw(p)
    flow=[
        (497,'a'),(696,'bcd'),
        (571,'e'),(696,'fgh'),
        (431,'ij'),(572,'kl'),(696,'mn'),
        (347,'o'),(490,'pqr'),
        (268,'s'),(402,'t'),(488,'uv'),
        (347,'wxyz')]
    for (x,s),row in zip(flow,[0,0,1,1,2,2,2,3,3,4,4,4,5]):
        d.text((x+111,92+row*87),s,font=f,fill=pearl,anchor='ls')
    d.text((459,651),'datum',font=face(src.with_name('Datum-Medium.ttf'),151),fill=pearl,anchor='ls')
    # A second rhythm. The two alphabets converge on the same baseline.
    lines=[
        [(52,'А'),(174,'БВ')],
        [(53,'ГД'),(266,'ЕЁЖ')],
        [(49,'З'),(157,'ИЙ'),(327,'К'),(469,'ЛМН')],
        [(43,'О'),(153,'Ө'),(326,'ПР'),(471,'СТ')],
        [(151,'УҮ'),(320,'ФХЦ'),(558,'Ч')],
        [(143,'ШЩ'),(400,'ЪЫ')],
        [(318,'Ь'),(431,'ЭЮЯ')]]
    for row,line in enumerate(lines):
        for x,s in line:d.text((x+(46 if x>300 else 0),651+row*108),s,font=f,fill=pearl,anchor='ls')
    send(p,'Кобальт хөх талбайд жижиг латин, том кирилл үсгүүд шатлан бууж, завсраар нь datum хэмээх үг уншигдана.',5,.04)

    # Polished optical blocks, built by nesting the Q back into itself
    # until its rounded-square counter is the size of a dot.
    p=paper(petal)
    for j in range(14):
        r=1530*(.759**j)
        m=txt('Q','SemiBold',w=r,h=r*1.13)
        a=spin(m,11.8*j-20)
        dab(p,a,545+sin(.12-j*.23)*r*.1,675+r*.054,berry if j%3 else '#fa3d3f')
    send(p,'Ягаан цаасан дээр хүрэн улаан Q үсэг үе үеэрээ эргэлдэн багасаж, дотогш хөтөлнө.',8,.23)

    # Slow the widths down to near zero at the join, like a conversation
    # held through the crack of a door.
    p=paper('#d2d3cd')
    m=mask()
    dab(m,txt('ӨРӨӨ','Black',w=1030,h=578),540,333)
    dab(m,txt('өрөө','Thin',w=1030,h=564),540,994)
    f=(Y-678)/675
    v=np.abs(f)
    xx=(X-541)/(1-.61*np.exp(-(v/.257)**2))+541
    yy=675+np.sign(f)*675*(v**1.52)
    a=samples(m,xx,yy)
    over(p,a,'#15251f')
    slit=screen(np.exp(-(f/.112)**2)*.996,8,.75)
    over(p,slit,cobalt)
    send(p,'ӨРӨӨ хэмээх зузаан үг доорх нарийн өрөө үгтэйгээ цэнхэр цэгэн зааг дээр хумигдана.',7,.21)

    # A poem comes into focus through a field of individual letters.
    p=paper('#eef0dc')
    source=mask();dab(source,txt('нам','Black',w=995,h=555),540,335)
    dab(source,txt('гүм','Black',w=995,h=638),540,960)
    depth=np.asarray(source.filter(ImageFilter.GaussianBlur(11)))
    for j in range(-3,86):
        for i in range(-5,78):
            x=15*i+9+13*sin(j*.12)
            y=j*16+28*cos(i*.081)
            z=depth[min(H-1,max(0,int(y))),min(W-1,max(0,int(x)))]/255
            if z<.03:
                if (i-j)%3:continue
                c='#d5aca9'
            else:c='#724872' if z<.46 else '#1a1435'
            m=txt('ө','Black' if z>.5 else 'Regular',sz=23)
            dab(p,m,x,y,c)
    send(p,'Нам гүм гэсэн хоёр үг олон зуун жижиг ө үсгийн өнгө, жингийн ялгаанаас тодрон гарна.',7,.14)

    # Only one word crosses this horizon. The floor is its own length
    # reflected through a field of narrow horizontal ripples.
    p=paper('#d9cffb')
    c=mask()
    dab(c,txt('ЗАЙ','Regular',w=967,h=418),540,644)
    over(p,c,cobalt)
    wave=(Y-862)/489
    xx=X+wave*(10*np.sin(Y*.43)+41*np.cos(.141*Y)+58*np.sin(2.65*Y))
    yy=862-546*np.sign(wave)*abs(wave)**1.36+4*np.sin(1.2*Y)
    r=samples(c,xx,yy)
    ripples=tone((Y>864)*np.asarray(r)*np.clip(np.sin(Y*1.35)+.74,0,1))
    over(p,ripples,cobalt)
    send(p,'Нил ягаан тэнгэрт ЗАЙ гэсэн хөх үг тодорч, усан дээрх тусгал нь жирэлзэнэ.',7,.12)


def render(i,save):
    """Hand off five RGB plates and their Mongolian image descriptions."""
    renderer={3:tethera,4:dense,13:relay,14:datum}[i]
    source=ROOT/FAMILIES[i-1]['source']
    token=SOURCE.set(source)
    n=0
    def send(p,alt,grain,wear):
        nonlocal n
        n+=1
        assert p.mode=='RGB' and p.size==S and alt.strip()
        save(press(p,i*100+n,grain,wear),alt)
    try:
        renderer(send)
        assert n==5
    finally:
        SOURCE.reset(token)
        typeset.cache_clear()
