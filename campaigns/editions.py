"""Illustrated private proofs. The letterpress drawings and fruit are generated here."""
from pathlib import Path
from functools import lru_cache
from random import Random
from math import cos,sin,pi
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageColor
from fontTools.ttLib import TTFont

ROOT=Path(__file__).resolve().parents[1]
NOV=ROOT/'novelette/fonts/HovrNovelette-Regular.ttf'
PICKS=ROOT/'picks-display/release/Desktop'
W,H=1080,1350
S=(W,H)
LA=Image.Resampling.LANCZOS
BI=Image.Resampling.BICUBIC
TAU=2*pi
X=np.arange(W,dtype='f')[None,:]
Y=np.arange(H,dtype='f')[:,None]

def rgb(c):return np.array(ImageColor.getrgb(c),dtype='f')
def pic(a):return Image.fromarray(np.clip(a,0,255).astype('uint8'))
def plane(c):return Image.new('RGB',S,c)
def mix(x,y,f):return x*(1-f)+y*f
def over(p,m,c,x=0,y=0):
    p.paste(c,(x,y,x+m.width,y+m.height),m)

def field(seed,n):
    a=np.random.default_rng(seed).standard_normal((H//n+1,W//n+1),dtype='f')
    return np.asarray(Image.fromarray(a).resize(S,BI))

def grain(im,seed,age=False):
    lum=field(seed,1)*6+field(seed*7,2)*3
    if age:
        lum+=field(seed*13,32)*3.8+field(seed*41,120)*5.7+field(seed*33,7)*2.7
        lum-=np.maximum(np.abs(X-540)/540,np.abs(Y-675)/675)**8*14
        lum-=np.maximum(field(seed+1,3)-2.05,0)*39
    return pic(np.asarray(im)+lum[...,None])

@lru_cache(None)
def cmap(path):return TTFont(path).getBestCmap()

def mask(t,style=None,opts=(),size=338):
    path=NOV if not style else PICKS/f'PicksDisplay-{style}.ttf'
    assert all(ord(c) in cmap(path) for c in t)
    f=ImageFont.truetype(str(path),size)
    a,b,c,d=f.getbbox(t,features=list(opts))
    m=Image.new('L',(c-a+40,d-b+40))
    ImageDraw.Draw(m).text((20-a,20-b),t,font=f,features=list(opts),fill=255)
    return m.crop(m.getbbox())

def place(p,m,x,y,w,h,color,angle=0):
    ratio=min(w/m.width,h/m.height)
    m=m.resize((round(m.width*ratio),round(m.height*ratio)),LA)
    if angle:m=m.rotate(angle,BI,expand=True)
    over(p,m,color,round(x-m.width/2),round(y-m.height/2))

def hand(p,t,x,y,w,h,c,angle=0,ornate=True):
    place(p,mask(t,opts=('swsh','ss01') if ornate else ()),x,y,w,h,c,angle)

def pop(p,t,x,y,w,h,c,angle=0,s='Black'):
    place(p,mask(t,s),x,y,w,h,c,angle)

def point(a,d):
    return complex(cos(a),sin(a))*d

def cubic(c,t):
    v=1-t
    return c[0]*v**3+3*c[1]*v*v*t+3*c[2]*v*t*t+c[3]*t**3

def bez(*c,n=30):return [cubic(c,i/n) for i in range(n+1)]

class Etching:
    def __init__(self,im,seed):
        self.img=im.resize((W*2,H*2),BI)
        self.d=ImageDraw.Draw(self.img)
        self.r=Random(seed)
    def show(self):return self.img.resize(S,LA)
    def stroke(self,path,ink,w=1,fill=None):
        pts=[(round(z.real*2),round(z.imag*2)) for z in path]
        if fill:self.d.polygon(pts,fill)
        if ink:self.d.line(pts,ink,width=max(1,round(w*2)),joint='curve')
    def circle(self,z,r,ink):
        a,b=z.real*2,z.imag*2
        self.d.ellipse((a-2*r,b-2*r,a+2*r,b+2*r),ink)
    def petal(self,o,d,ink,paper,leaf=False):
        # A bent copperplate stroke fans into scratched veins, with fine cross-hatching
        # towards the attachment of the petal.
        r=self.r
        curl=r.uniform(-.24,.24)
        span=r.uniform(.25,.44)
        def at(t,q):
            half=(sin(pi*t**(1.54 if not leaf else .89))**(.48 if not leaf else .82))*span
            tip=sin(t*pi)*curl
            return o+d*complex(t+.014*sin(q*8+curl*36)*t*t,tip+q*half*(1+.043*sin(8*t+7*q)))
        pts=[at(i/64,-1) for i in range(65)]+[at(i/64,1) for i in range(64,-1,-1)]
        self.stroke(pts,ink,1.4,paper)
        n=max(12,int(abs(d)*.16))
        if leaf:
            self.stroke([at(i/40,0) for i in range(41)],ink,2)
            for j in range(n):
                t=j/n*.83
                for q in [-1,1]:
                    self.stroke([at(t+.16*(k/20)**1.6,q*k/20) for k in range(21)],ink,.78)
        else:
            for j in range(n):
                q=-1+2*j/n
                y=r.uniform(.29,.87)*(1-.2*sin(q*5))
                self.stroke([at(j*y/46,q) for j in range(47)],ink,r.choice([.55,.65,.7,1]))
                if r.random()<.77:
                    t=r.uniform(.77,.99)
                    self.stroke([at(mix(t,.996,k/14),q) for k in range(15)],ink,.68)
        for j in range(max(5,int(abs(d)*.083))):
            t=.08+j/abs(d)*2.9
            self.stroke([at(t-.07*sin(i/16*pi),mix(.98,.12,i/16)) for i in range(17)],ink,.55)
    def bloom(self,o,radius,ink,bg,heart,phase=0):
        for n,v in [(12,1),(9,.72),(7,.46)]:
            for i in range(n):
                a=phase+(i+self.r.uniform(-.14,.14))*TAU/n
                d=point(a,v*radius*self.r.uniform(.78,1.11))
                self.petal(o,d,ink,bg)
        self.circle(o,radius*.175,heart)
        for i in range(int(radius*1.68)):
            d=point(i*2.39996,radius*.175*(i/(radius*1.68))**.5)
            self.circle(o+d,self.r.uniform(.45,1.74),ink)
    def branch(self,pts,ink,paper,scale=1):
        for j in range(-3,4):
            self.stroke(bez(*[a+j*(1+1j) for a in pts],n=80),ink,.8)
        for i in range(10):
            t=(i+1)*.078
            v=cubic(pts,t+.1)-cubic(pts,t)
            self.petal(cubic(pts,t),point(np.angle(v)+(-1)**i*self.r.uniform(.48,1.45),scale*self.r.uniform(100,218)),ink,paper,True)

    def swallow(self,o,size,angle,ink):
        d=point(angle,size)
        def line(a,b,c,e):return bez(*(o+d*q for q in (a,b,c,e)))
        for flip in (-1,1):
            edge=line(-.28,.12-.24j*flip,-.33-.65j*flip,-.56-1.13j*flip)
            rear=line(-.56-1.13j*flip,.07-.7j*flip,.43-.45j*flip,.12)
            self.stroke(edge+rear,None,1,ink)
            self.stroke(line(-.02,-.42,-.65+.19j*flip,-1.1+.27j*flip)+line(-1.1+.27j*flip,-.6+.28j*flip,-.25+.12j*flip,.02),None,1,ink)
        self.stroke(line(-.49,-.23-.12j,.25-.22j,.58)+line(.58,.36+.04j,.19+.22j,-.49),None,1,ink)
    def butterfly(self,o,r,angle,ink,bg,tint):
        # Each sector is a convex pair of curved wing veins, mirrored at the abdomen.
        for q in (-1,1):
            def z(x,y):return o+point(angle,r)*complex(q*x,y)
            for top in (False,True):
                root=z(.046,-.1 if top else .07)
                a,b,c,d=([z(.12,-.09),z(.53,-1.02),z(1.62,-1.31),z(.75,.12)] if top else
                         [z(.08,.02),z(1.13,-.38),z(1.04,.64),z(.25,.74)])
                def at(t,u):
                    tip=cubic([a,b,c,d],t)
                    return mix(root,tip,u)+point(angle,r)*complex(.07*q,.15)*sin(pi*u)
                pts=[root]+[at(i/110,1) for i in range(111)]+[root]
                self.stroke(pts,ink,3,ink)
                for i in range(11):
                    t=i/11
                    u=.82+self.r.random()*.09
                    cell=([at(t+.01,.19+(u-.19)*k/24) for k in range(25)]
                          +[at(t+.01+.069*k/24,u+.023*sin(k/24*pi)) for k in range(25)]
                          +[at(t+.079,u-(u-.16)*k/24) for k in range(25)])
                    self.stroke(cell,ink,1.2,bg if i%3 else tint)
                    for k in range(9):
                        f=t+.012+k*.0076
                        extent=self.r.uniform(.45,u)
                        self.stroke([at(f,mix(.22,extent,j/19)) for j in range(20)],ink,.58)
                        if k%2:
                            self.stroke([at(f,u-.09),at(f,u)],ink,.67)
                    self.circle(at(t+.04,.944),r*.008,bg)
                    if i in [2,7]:
                        p=at(t+.04,.68)
                        self.circle(p,r*.058,ink);self.circle(p,r*.046,tint);self.circle(p,r*.032,ink);self.circle(p,r*.016,bg)
            # Join the thorax to each wing under the first vein.
            self.stroke(bez(z(0,-.12),z(.042,-.09),z(.113,-.095),z(.2,-.08))+bez(z(.2,-.08),z(.06,-.04),z(.073,.139),z(.012,.16)),None,1,ink)
            self.stroke(bez(z(0,-.16),z(.03,-.25),z(.14,-.36),z(.21,-.42)),ink,1.7)
            self.circle(z(.21,-.42),r*.012,ink)
        for k in range(25):
            self.circle(z(0,-.19+.024*k),r*(.052-.0012*k),ink)
        for j in range(7):self.stroke([z(-.022,.05+j*.045),z(.022,.05+j*.045)],bg,.9)
        self.circle(o+point(angle,r)*complex(0,-.19),r*.051,ink)

def novelette(save):
    cream='#f1dfb8'; ink='#301b18'; navy='#102642'; red='#a62e21'
    et=Etching(plane(cream),113)
    et.branch([1140-172j,631+38j,737+91j,97+198j],red,cream,1.22)
    et.branch([-133+1401j,263+1120j,824+1320j,1015+978j],red,cream,1.25)
    for o,r in [(69+169j,375),(465+53j,206),(1031+1054j,355),(670+1315j,232)]:
        et.bloom(o,r,red,cream,'#db9f52')
    p=et.show()
    hand(p,'Novelette',531,668,1022,769,ink,11)
    save(grain(p,301,True),'Улаан цэцгийн сийлбэр дунд Novelette хэмээн хүрэн бэхээр ташуулдан бичжээ.')

    p=plane(navy)
    et=Etching(p,257)
    for _ in range(417):
        et.circle(complex(et.r.randrange(W),et.r.randrange(H)),et.r.uniform(.28,1.97),'#ebcf9e')
    # A full copper moon with burin-shaped craters.
    moon=complex(791,338)
    et.circle(moon,271,'#eeb365')
    for _ in range(15100):
        d=point(et.r.random()*TAU,266*et.r.random()**.5)
        s=sin(d.real*.033)+sin(d.imag*.058)+cos((d.real+d.imag)*.047)
        if et.r.random()<.11+.20*s+.45*abs(d)/270:
            et.stroke([moon+d,moon+d+et.r.random()*8],ink,et.r.choice([.5,.7,1]))
    for i in range(17):
        x=1184-i*75
        y=161+515*(i/17)**.8+et.r.uniform(-81,81)
        et.swallow(complex(x,y),et.r.uniform(18,65),-.55,navy if abs(complex(x,y)-moon)<275 else cream)
    p=et.show()
    hand(p,'Үүр',408,801,750,625,cream,5)
    hand(p,'цайхад…',656,1123,743,334,'#f3ae62',6,False)
    save(grain(p,302,True),'Бүтэн сарны наагуур хараацайнууд ниснэ. Доод талд «Үүр цайхад…» гэжээ.')

    p=plane('#3b1717')
    caps='ӨҮНӨҮ'
    for i in range(-2,9):
        for j in range(-2,6):
            x=j*294+(i%2)*130
            y=i*211-j*40+75
            hand(p,caps[(i+j)%5],x,y,288,215,'#77392c',9,False)
    hand(p,'Ө',539,528,955,942,'#ffcd7d',-6,False)
    hand(p,'Өглөө',541,1036,912,390,'#ffedd2',10)
    save(grain(p,303,True),'Хүрэн дэвсгэр дээрх алтлаг Ө үсгийн доор «Өглөө» хэмээн цайвар бэхээр бичсэн байна.')

    p=plane('#ab895f')
    letter=grain(plane('#f4e3bf'),506,True)
    # Every line shares a writing size and an invisible baseline.
    text=['Хайрт минь,','Өглөө сэрэхэд цонхон дээр','хоёр хараацай сууж байлаа.','Чиний цонхон дээр бас','хараацай ирсэн болов уу?','Удахгүй уулзъя.']
    sizes=[231,361,479,597,715,890]
    for j,t in enumerate(text):
        m=mask(t,opts=('swsh','ss01') if j in [0,5] else (),size=(156 if j in [0,5] else 107))
        bottom=sizes[j]
        x=99 if j<5 else 435
        if m.width>992-x:m=m.resize((992-x,round(m.height*(992-x)/m.width)),LA)
        over(letter,m,ink,x,bottom-m.height)
    # A thumb-worn crease across the folded page.
    tone=np.asarray(letter,dtype='f')
    wear=10*np.exp(-((Y-459)/5)**2)-13*np.exp(-((Y-451)/4)**2)
    wear=wear+14*np.exp(-((X-352)/7)**2)-8*np.exp(-((X-361)/9)**2)
    letter=pic(tone+wear[...,None]).rotate(6,BI,expand=True,fillcolor='#af916c')
    p.paste(letter,(-76,-58))
    env=ImageDraw.Draw(p)
    env.polygon([(0,918),(639,1350),(0,1350)],'#dac49a')
    env.polygon([(1080,819),(285,1350),(1080,1350)],'#d0b589')
    env.polygon([(0,1350),(517,1014),(1080,1350)],'#ecdab3')
    sealshadow=np.exp(-(((X-503)/133)**2+((Y-1127)/142)**2)**4)
    p=pic(np.asarray(p)*(1-.43*sealshadow[...,None]))
    et=Etching(p,923)
    centre=507+1110j
    for i in range(9):
        et.circle(centre+point(i*.69,24+et.r.random()*13),121,red)
    for j,c in enumerate(['#6e1917','#c55338','#8d2013','#ab341e']):
        et.circle(centre,119-j*6,c)
    et.bloom(centre,95,'#681913','#bd4029','#df9056')
    for i in range(140):
        a=i*TAU/140
        edge=centre+point(a,110)
        et.stroke([edge,edge+point(a,6)],'#650f12',1)
    for r in [115,128]:
        for j in range(36):
            a=3.4+j*.039
            et.circle(centre+point(a,r),1.3+1.2*sin(a*13),'#f18a63')
    save(grain(et.show(),304,True),'Хоёр хараацайн тухай захидлыг цэцгэн хээтэй улаан лац бүхий дугтуйнд хийжээ.')

    et=Etching(plane('#bad3cc'),740)
    et.butterfly(555+468j,425,-.19,navy,'#ddd9b9','#bd522f')
    p=et.show()
    hand(p,'Чамд.',540,1056,928,429,navy,6)
    save(grain(p,305,True),'Цэнхэр эрвээхэйн доор «Чамд.» хэмээн ганц үг үлдээжээ.')

# Fruit printed with two airbrushes, one for the body and one for the reflected sky.
def palette(v,colors):
    v=np.clip(v,0,.99999)*(len(colors)-1)
    stops=np.stack([rgb(c) for c in colors])
    j=v.astype(int)
    return pic(mix(stops[j],stops[j+1],(v-j)[...,None]))

def berry(p,x,y,r,colors,seed,shape='cherry',angle=0):
    q=int(1.31*r+2)
    v,u=np.ogrid[-q:q,-q:q]
    a=(u*cos(angle)+v*sin(angle)).astype('f')/r
    b=(v*cos(angle)-u*sin(angle)).astype('f')/r
    if shape=='cherry':
        b=b-.155*np.exp(-a*a*9)*np.exp(-(b+.9)**2*4)
    elif shape=='lemon':
        a=a*(.86-.074*np.exp(-((np.abs(a)-1.18)/.136)**2))
        b=b*(1.15+.19*(a**4))
    d=a*a+b*b
    z=np.sqrt(np.maximum(0,1-d))
    shade=.36-.26*a-.24*b+.32*z
    haze=np.exp(-((a+.39)**2+(b+.51)**2)*9)
    shade+=.09*haze
    shade+=.29*np.exp(-((1-d-.062)/.086)**2)*np.clip(.62+b,0,1)
    if shape=='cherry':
        shade-=.72*np.exp(-a*a*34-(b+.735)**2*118)
        shade-=.09*np.exp(-((a-.16)/.12)**2-((b+.63)/.15)**2)
        shade+=.07*np.exp(-((a-.25)/.15)**2-((b+.60)/.16)**2)
        shade+=.16*np.exp(-((a+.67)**2+(b+.45)**2)*37)
    rng=np.random.default_rng(seed)
    shade+=rng.normal(0,.039 if shape!='cherry' else .028,shade.shape)
    if shape=='lemon':
        shade-=np.maximum(rng.normal(size=shade.shape)-1.55,0)*.34
        shade+=.025*np.sin(34*a+19*b)*np.cos(69*a-13*b)
    air=palette(shade,colors)
    if shape=='cherry':
        white=np.maximum(np.exp(-((a+.46)*5.4)**4-((b+.47+.8*(a+.47)-.35*(a+.47)**2)*16)**2),np.exp(-((a+.7)*18)**2-((b+.19)*17)**2))
        white+=.15*np.exp(-((a-.27)*6)**2-((b+.58)*22)**2)
        white=np.maximum(white,.54*np.exp(-((a+.58)*6)**2-((b+.36)*9)**2))
        air.paste('#fff3d7',(0,0,2*q,2*q),pic(white*249))
    p.paste(air,(round(x-q),round(y-q)),pic(128+(1-d)*r*123))

def curve(p,points,w,color):
    layer=Image.new('L',(2*W,2*H))
    d=ImageDraw.Draw(layer)
    pts=bez(*points,n=94)
    d.line([(z.real*2,z.imag*2) for z in pts],255,width=int(w*2),joint='curve')
    over(p,layer.resize(S,LA),color)

def citrus(p,x,y,r,spin,seed,red=False):
    q=int(r+2)
    y0,x0=np.ogrid[-q:q,-q:q]
    a,b=x0.astype('f')/r,y0.astype('f')/r
    d=np.hypot(a,b)
    t=np.arctan2(a,b)+spin
    rng=np.random.default_rng(seed)
    grit=rng.normal(0,1,d.shape).astype('f')
    flesh=np.cos(111*t+3*np.sin(t*13)+d*4)*.085+np.sin(t*17+d)*.094
    v=(.63+flesh-.21*d+.08*grit)
    wedge=np.abs(np.sin(5*t+.37*np.sin(4*t+.5)+.067*np.sin(2*d)))
    white=(wedge*d<.027+.008*grit)|(d<.105+.018*grit)|(d>.855+.011*grit)
    c=['#90132f','#ed1544','#ff5650','#ff936f','#fff4b1'] if red else ['#c72502','#ff5500','#ff9413','#ffcd25','#fff7bc']
    fruit=palette(v,c)
    idx=pic((white*1.)*255)
    fruit.paste('#fffbdc',(0,0,2*q,2*q),idx)
    rind=palette(.49+.14*grit+.14*np.cos(t*3),c)
    fruit.paste(rind,(0,0),pic((d>.942+.004*grit)*255))
    # Pulp glints and pits sit within the cut surface.
    draw=ImageDraw.Draw(fruit)
    for _ in range(int(r*3)):
        u=rng.uniform(.15,.81)*r
        phi=rng.random()*TAU
        sx=np.cos(phi); sy=np.sin(phi)
        start=(q+u*sx,q+u*sy)
        end=(q+(u+min(.835*r-u,r*rng.uniform(.005,.047)))*sx,q+(u+min(.835*r-u,.03*r))*sy)
        draw.line([start,end],rng.choice(c[2:]),int(rng.integers(1,4)))
    for i in range(6):
        phi=i*TAU/6+.43*spin
        spot=complex(q,q)+point(phi,r*rng.uniform(.24,.44))
        pts=[spot+point(phi,r*.048)*complex(cos(j*TAU/20),.42*sin(j*TAU/20)) for j in range(20)]
        draw.polygon([(z.real,z.imag) for z in pts],'#fff2ac')
    p.paste(fruit,(round(x-q),round(y-q)),pic(127+(1-d)*r*231))

def picks(save):
    cobalt='#2425df'; gold='#fff03b'; hot='#fa2355'; plum='#380b28'; lime='#d2fc37'; ice='#aaf3fd'
    reds=['#20001a','#630025','#bf032e','#f7192d','#ff433b','#ff7569']
    yellow=['#b95100','#ed8400','#ffb516','#ffe132','#fff67d','#fffde0']
    # A pair hangs from the negative shape between words.
    p=plane(cobalt)
    tx=(X-480)/(Y+490)*12+1.5*np.sin(Y/170)
    ty=(Y-950-97*np.sin(X/153))/127
    table=np.where((np.floor(tx)+np.floor(ty))%2==0,0.,1.)
    gingham=pic(np.where(table[...,None],rgb('#141339'),rgb('#ffecce')))
    p.paste(gingham,(0,0),pic((ty>0)*255))
    pop(p,'Picks',516,227,970,420,gold,-5)
    pop(p,'Display',549,522,1010,352,'#ffd1e9',6,'BlackItalic')
    # Stems and a leaf drawn with paired curves.
    leaf=bez(856+237j,855+49j,1043+132j,1180+18j)+bez(1180+18j,1046+262j,934+178j,856+237j)
    ImageDraw.Draw(p).polygon([(z.real,z.imag) for z in leaf],lime)
    curve(p,[856+237j,962+164j,957+199j,1048+108j],5,plum)
    berry(p,327,965,318,reds,79,angle=.25)
    berry(p,829,1006,301,reds,80,angle=-.34)
    for pts in [[384+772j,444+510j,796+574j,855+239j],[755+828j,939+593j,708+524j,855+239j]]:
        curve(p,pts,24,plum)
        curve(p,[v-5 for v in pts],14,lime)
        stem=pts[0]
        curve(p,[stem-20,stem-12+10j,stem+6+10j,stem+23-3j],5,'#ec553f')
    ImageDraw.Draw(p).ellipse((836,214,874,266),lime,outline=plum,width=4)
    save(grain(p,410),'Цэнхэр дэвсгэр дээр Picks Display гэж бичжээ. Алаг ширээн дээгүүр гялалзсан хоёр интоор унжина.')

    # A sliced orange and a single fraction nested like a cut-out.
    p=plane('#f9a6ce')
    dr=ImageDraw.Draw(p)
    for j in range(24):
        a,b=(j+.08)*TAU/24,(j+.59)*TAU/24
        origin=complex(973,1053)
        tri=[origin,origin+point(a,1900),origin+point(b,1900)]
        dr.polygon([(v.real,v.imag) for v in tri],'#ffcae4')
    citrus(p,62,215,551,.63,14)
    citrus(p,1021,1127,493,-.45,44,True)
    pop(p,'½',544,653,1040,1040,plum,-9,'BlackItalic')
    save(grain(p,411),'Ягаан туяан дунд жүржийн хоёр зүсэм, Picks Display үсгийн том ½ тэмдэг харагдана.')

    # One bright lemon balances on a slanting letter stack.
    p=plane('#132412')
    for j,t in enumerate(['ИС','ГЭ','ЛЭН']):
        pop(p,t,404+j*92,275+j*407,690+j*84,376,[lime,'#f99bc1','#fa5020'][j],-7+j*8,
            ['Regular','ExtraBoldItalic','Black'][j])
    leaf=bez(805+433j,835+357j,1088+309j,1078+612j)+bez(1078+612j,917+595j,865+507j,805+433j)
    ImageDraw.Draw(p).polygon([(z.real,z.imag) for z in leaf],'#37a750')
    curve(p,[789+427j,913+398j,975+468j,1053+574j],7,'#cde943')
    berry(p,986,223,215,yellow,392,'lemon',-.69)
    berry(p,85,940,154,yellow,399,'lemon',.59)
    citrus(p,143,1288,181,-.23,12)
    save(grain(p,412),'«Исгэлэн» гэдэг үгийг гурван өөр жинтэй үсгээр өрж, завсраар нь нимбэг унагасан зураг.')

    # Watermelon pink lives inside the actual Mongolian Cyrillic glyph.
    sky=palette(np.broadcast_to((Y/1280)**.73,S[::-1]),['#7220a7','#fa4481','#ff954f','#ffcb40','#fdf1a8'])
    p=sky
    horizon=1018
    for n in range(128):
        y=horizon+n*2.9
        a=4*sin(n*.36)+5
        for j in range(5):
            u=(sin(n*7+j*3)*.53+.5)*W
            ImageDraw.Draw(p).ellipse((u-120,y,u+120,y+a*.64),['#e54447','#fa6855','#fcbe64'][j%3])
    m=mask('Ө','Black',size=1420)
    m=m.resize((875,round(875*m.height/m.width)),LA)
    master=Image.new('L',S)
    master.paste(m,((W-m.width)//2,round(589-m.height/2)))
    for r,c in [(93,'#123513'),(63,'#81cf38'),(37,'#f3efad')]:
        edge=master.resize((270,338),LA).filter(ImageFilter.MaxFilter(2*round(r/4)+1)).resize(S,BI)
        edge=edge.filter(ImageFilter.GaussianBlur(2.2))
        d=ImageDraw.Draw(edge)
        d.ellipse((344,395,741,755),255)
        over(p,edge,'#f3efad' if r==37 else c)
    flesh=palette(np.broadcast_to(Y/H,S[::-1])+.05*field(17,1),['#fd1955','#ff3648','#fc6c70'])
    rr=Random(137)
    for j in range(222):
        x,y=rr.randint(103,972),rr.randint(167,1000)
        if not master.getpixel((x,y)):continue
        z=complex(x,y);d=point(rr.uniform(-2.,-.7),rr.uniform(9,17))
        pts=[z+d*complex(cos(a/27*TAU),.34*sin(a/27*TAU)) for a in range(28)]
        ImageDraw.Draw(flesh).polygon([(v.real,v.imag) for v in pts],'#33122b')
    p.paste(flesh,(0,0),master)
    # A low reflection is broken into strips by the water.
    reflected=np.asarray(p)[::-1]
    array=np.array(p)
    for y in range(horizon,H):
        yy=y-horizon
        scan=reflected[min(H-1,H-horizon+int(yy*2.56))]
        array[y]=mix(array[y],np.roll(scan,int(12*sin(yy*.17)+rr.uniform(-19,19)),axis=0),.70-yy/501)
    save(grain(Image.fromarray(array),413),'Тарвасны хальс, үр бүхий Ө үсэг жаргаж буй нар мэт усанд тусна.')

    # Fruit and figures tumble down a spearmint field.
    p=plane('#83e8cf')
    for j,(x,y,r) in enumerate([(-20,91,188),(720,73,116),(1159,486,261),(23,679,167),(742,875,126),(87,1351,273),(1066,1370,277)]):
        citrus(p,x,y,r,j*.28,330+j,j in (2,3,4,5))
    for j,(x,y,sz,a) in enumerate([(245,208,265,23),(507,166,233,-15),(898,217,279,-12),(235,511,280,-13),(651,499,396,17),(397,827,279,19),(943,836,230,-31),(192,990,193,-13),(470,1170,266,-9),(755,1147,227,21)]):
        pop(p,str(j),x,y,sz*1.13,sz,plum if j%3 else cobalt,a,['Black','ExtraBoldItalic','Bold','BlackItalic'][j%4])
    save(grain(p,414),'Ногоон дэвсгэрээр 0-ээс 9 хүртэлх цифрүүд, зүссэн жүржнүүд өнхөрнө.')

def render(i,save):
    {9:novelette,5:picks}[int(i)](save)
