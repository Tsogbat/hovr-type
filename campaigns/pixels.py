"""Twenty pixel illustrations. The buildings, sky, pond and textile share only a grid."""
from pathlib import Path
from functools import lru_cache
import json
import math
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageFont, ImageColor
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
FAMILIES = json.loads((ROOT/'catalogue.json').read_text())['families']
W,H = 360,450
Y,X = np.mgrid[:H,:W]
Q = Image.Resampling.NEAREST
pi=math.pi
sin,cos=np.sin,np.cos

def rgb(c):
    return ImageColor.getrgb(c) if isinstance(c,str) else c

def raw(a):
    return Image.fromarray(np.clip(a,0,255).astype(np.uint8))

def paper(c):
    return Image.new('RGB',(W,H),c)

def texture(randomness, scale=12):
    a=randomness.random((math.ceil(H/scale),math.ceil(W/scale))).astype('float32')
    return np.asarray(Image.fromarray(a).resize((W,H),Image.Resampling.BICUBIC))

def field(rng):
    return sum(texture(rng,k)*a for k,a in [(70,.52),(23,.29),(9,.12),(3,.07)])

@lru_cache(30)
def font(n,w):
    p=ROOT/FAMILIES[n-1]['source'].replace('-Regular', '-'+w)
    return ImageFont.truetype(str(p),128),TTFont(p).getBestCmap()

def text(n,t,width,w='Regular',height=500,angle=0):
    f,cmap=font(n,w)
    assert all(ord(g) in cmap for g in t),t
    x,y,a,b=f.getbbox(t)
    m=Image.new('L',(a-x+16,b-y+16))
    ImageDraw.Draw(m).text((8-x,8-y),t,font=f,fill=255)
    m=m.crop(m.getbbox())
    k=min(width/m.width,height/m.height)
    m=m.resize((max(1,round(m.width*k)),max(1,round(m.height*k))),Q)
    if angle:m=m.rotate(angle,expand=True)
    return m

def layer(m,x=180,y=225):
    frame=Image.new('L',(W,H))
    frame.paste(m,(round(x-m.width/2),round(y-m.height/2)))
    return frame

def ink(im,m,color,x=180,y=225):
    if m.size!=(W,H) or (x,y)!=(180,225):
        m=layer(m,x,y)
    im.paste(color,(0,0,W,H),m)
    return m

def shift(m,dx,dy):
    out=Image.new('L',(W,H))
    out.paste(m,(dx,dy))
    return out

def outline(m,n=1):
    return m.filter(ImageFilter.MaxFilter(n*2+1))

def sparkle(dr,x,y,r,c):
    dr.polygon([(x-r,y),(x-r*.23,y-r*.2),(x,y-r*1.47),(x+r*.2,y-r*.21),
                 (x+r,y),(x+r*.21,y+r*.2),(x,y+r*1.47),(x-r*.2,y+r*.18)],fill=c)

def bayer():
    b=np.array([[0,2],[3,1]])
    for _ in range(2):b=np.block([[b*4,b*4+2],[b*4+3,b*4+1]])
    return (b[Y%8,X%8]+.5)/64

B=bayer()

def ramp(v,colors):
    v=np.clip(v,0,1)*(len(colors)-1)
    return np.stack([np.interp(v,np.arange(len(colors)),a) for a in zip(*map(rgb,colors))],axis=-1)

def toos(save):
    black='#0e1023'
    pale='#f9eed6'
    ember='#ff5331'
    rng=np.random.default_rng(6393)
    rr=random.Random(90)
    sky=field(rng)
    dither=.69*B+.31*rng.random(X.shape)
    def plate(v,c=black,t=pale):
        return ImageOps.colorize(raw(255*(v>dither)),c,t)
    def ridges(a,y,layers=4):
        for j in range(layers):
            g=field(rng)
            z=y+j*30-(33+j*3)*cos(.019*X+.53*j)-55*g[0,:]-75*texture(rng,48)[0,:]
            for k in (13,6,3):
                z+=texture(rng,k)[0,:]*k
            slope=np.gradient(z[0])
            v=.4-.13*j+.15*(g-.45)+.27*np.maximum(-.4,np.minimum(slope,1.5))*np.exp(-np.abs(Y-z)/17)
            a=np.where(Y>z,v,a)
        return a

    # A cratered sun behind a range of ridges.
    r=np.hypot(X-179,Y-229)
    g=(Y/394)**3*.69+.34*(sky-.44)
    g+=.8*np.exp(-np.abs(r-136)/15)
    moon=(1-(X-43)/510)+.47*(sky-.39)-.23*texture(rng,12)
    for _ in range(76):
        cx,cy=rr.randrange(45,320),rr.randrange(91,337)
        rad=rr.randint(3,21)
        q=np.hypot(X-cx,Y-cy)/rad
        moon+=np.where(q<1,((Y-cy)/rad-.16)*.24,0)
    g=np.where(r<136,moon,g)
    g=ridges(g,352,5)
    im=plate(g)
    d=ImageDraw.Draw(im)
    for _ in range(580):
        x,y=rr.randrange(W),rr.randrange(264)
        if r[y,x]>142:d.point((x,y),pale)
    for x,y,s in [(36,138,7),(253,45,4),(320,74,10),(112,32,4)]:sparkle(d,x,y,s,pale)
    m=layer(text(1,'TOOS',325,'Heavy'),180,172)
    ink(im,shift(outline(m),4,4),black)
    ink(im,m,ember)
    for _ in range(1100):
        x,y=rr.randrange(W),rr.randrange(278,446)
        if rr.random()<(y/450)**4*.25:d.point((x,y),ember)
    save(im,'Одтой тэнгэрт мандсан том дугуй сарны өмнө улбар улаанаар TOOS гэж бичжээ. Доор нь уулын нуруу давхарлана.')

    # A burst of particles, each lifted from a stroke.
    im=paper(pale)
    d=ImageDraw.Draw(im)
    face=Image.new('L',(W,H))
    for t,x,y in [('ТО',155,113),('ОС',197,305)]:
        ink(face,text(1,t,280,'Heavy'),255,x,y)
    a=np.array(face)
    mix=(X*.73-Y*.3+30)/305
    for y,x in zip(*np.where(a>125)):
        p=max(0,mix[y,x])
        s=rr.random()
        if s<p*.68:
            l=int(rr.expovariate(.019)*p)
            x+=l;y-=int(.7*l+rr.gauss(0,.17*l))
        if 0<=x<W and 0<=y<H:d.point((int(x),int(y)),ember if s<p*.35 else black)
    for _ in range(140):
        x,y=rr.randrange(W),rr.randrange(H)
        if mix[y,x]>.25:sparkle(d,x,y,rr.choice((1,1,2,3,5)),ember)
    save(im,'Цайвар тэнгэрт ТО, ОС гэж хоёр мөрт өрсөн хар үсэгнээс улаан тоос баруун дээш хийснэ.')

    # A binary spiral of stars, two kinds of light.
    dx,dy=X-184,Y-218
    ax=.79*dx-.61*dy
    ay=(.61*dx+.79*dy)*1.84
    dist=np.hypot(ax,ay)
    angle=np.arctan2(ay,ax)
    a=(.5+.5*cos(2*angle+4.9*np.log(dist+20)+3*sky))**3
    b=np.exp(-dist/177)*(.04+2.7*a**2)*(.1+sky)+1.4*np.exp(-dist/30)
    im=plate(b+.58*texture(rng,3)**12)
    d=ImageDraw.Draw(im)
    for _ in range(40):
        sparkle(d,rr.randrange(W),rr.randrange(H),rr.choice((1,1,2,3,4,7)),pale)
    for j,t in enumerate('0123456789'):
        phi=-.69+j*2*pi/10
        x=177+139*math.cos(phi);y=220+178*math.sin(phi)
        q=layer(text(1,t,38,'Bold',48,angle=8*math.sin(phi)),x,y)
        ink(im,outline(q,2),black);ink(im,q,ember)
    sparkle(d,184,218,21,pale)
    save(im,'Спираль хэлбэртэй оддын бөөгнөрлийг Toos үсгийн 0–9 хүртэлх улаан тоо тойрно.')

    # A lake. The second line is reflected by the surface.
    g=.05+.79*(Y/180)**1.75+.34*(sky-.52)
    g=ridges(g,177,3)
    im=plate(g,ember,black)
    m=layer(text(1,'Шөнө',229,'Regular'),161,86)
    ink(im,m,pale)
    skyarr=np.asarray(im)
    dy=np.maximum(0,Y-204)
    ry=(203-dy*.83+8*sin(Y*.7)*texture(rng,7)).astype(int).clip(0,203)
    rx=(X+(4+dy/5)*texture(rng,4)*sin(Y*1.9)+dy*.1*cos(Y*3)).astype(int).clip(0,W-1)
    mirror=skyarr[ry,rx].copy()
    mirror[np.where(texture(rng,3)*.25+B*.76<dy/370)]=rgb(black)
    mirror[Y<204]=skyarr[Y<204]
    im=Image.fromarray(mirror)
    d=ImageDraw.Draw(im)
    for _ in range(130):
        x,y=rr.randrange(W),rr.randrange(206,H)
        d.line((x,y,x+rr.randrange(2,16),y),rr.choice((black,black,ember,pale)))
    save(im,'Шөнө гэсэн цайвар бичиг хар уулын цаанаас харагдаж, нуурын усанд урвуу тусна.')

    # An eclipse with a line of type on its horizon.
    radius=np.hypot(X-152,Y-225)
    theta=np.arctan2(Y-225,X-152)
    glow=np.exp(-np.abs(radius-156)/29)*(.3+.45*sky+.15*sin(theta*61))
    im=plate((radius>159)*(.73+.45*sky)-glow+.44*(radius<158)*(radius/158)**12)
    d=ImageDraw.Draw(im)
    for a in np.arange(.03,6.28,.012):
        r1=159+rr.uniform(0,28)
        d.line((152+159*cos(a),225+159*sin(a),152+r1*cos(a),225+r1*sin(a)),black)
    for y,t,w in [(134,'Үүр',145),(216,'цайх',205),(306,'үеэр',169)]:
        ink(im,text(1,t,w,'Medium'),pale,148,y)
    sparkle(d,289,139,37,ember)
    save(im,'Хар дугуйн захад улаан од гялалзаж, голд нь Үүр цайх үеэр гэж гурван мөрөөр бичжээ.')


def togloom(save):
    lime='#dbff39'; pink='#ff5fbb'; deep='#140523'; white='#fff9ee'; blue='#4031ea'
    rr=random.Random(100)
    # Polar checks through an accelerating fisheye lens.
    dx,dy=X-180,Y-232
    a=np.arctan2(dy,dx)
    r=np.hypot(dx,dy)+.2
    def checks(phase,scale,lo,hi):
        c=(np.floor(phase*scale/pi)+np.floor(5.5*np.log(r)))%2
        return ImageOps.colorize(raw(c*255),lo,hi)
    def chrome(im,mask,v):
        mapped=ramp(v,[deep,'#4333be','#f982f7',white,'#9787f9',deep,'#28178b','#008aff','#70ffff',white,'#522fda',deep])
        im.paste(raw(mapped),(0,0),raw(mask*255))
    def metallic(im,x,y,size):
        # A corrugated rubber star in a mirrored room.
        u,v=(X-x)/size,(Y-y)/size
        phi=np.arctan2(v,u)
        q=np.hypot(u,v)
        h=.71+.14*sin(phi*7+.1)+.05*cos(phi*3+1)
        t=(q-h)/(.19+.035*cos(4*phi))
        z=np.sqrt(np.maximum(0,1-t*t))
        nx,ny=np.gradient(z)
        mag=np.sqrt(1+(nx*size*.26)**2+(ny*size*.26)**2)
        env=.5+.48*(nx*size*.26+.21*ny*size*.26)/mag+.16*sin(4*phi+z*8)+.04*B
        chrome(im,np.abs(t)<=1,env)
        dr=ImageDraw.Draw(im)
        for j in range(6):
            s=rr.uniform(-pi,pi)
            rad=(.74+.14*math.sin(s*7+.1)+.05*math.cos(s*3+1))*size
            sparkle(dr,x+rad*math.cos(s),y+rad*math.sin(s),rr.randrange(6,22),white)
    def line(im,t,x,y,size,w,color,tilt=0,shadow=blue):
        m=layer(text(6,t,size,w,angle=tilt),x,y)
        ink(im,shift(outline(m,3),5,7),shadow)
        ink(im,outline(m,2),deep)
        ink(im,m,color)
        return m
    im=checks(a+.28*np.log(r),11,lime,'#c1e427')
    metallic(im,179,225,206)
    line(im,'TOG',151,164,253,'Heavy',lime,12,pink)
    line(im,'LOOM',183,260,303,'Heavy',lime,12,pink)
    d=ImageDraw.Draw(im)
    for x,y,s in [(327,47,13),(52,302,15),(260,320,21),(24,84,9)]:sparkle(d,x,y,s,white)
    save(im,'Ногоон алаг дэвсгэрт мөнгөлөг долгиотой цагираг гялалзана. TOG, LOOM гэсэн ташуу ногоон үсэг ягаан сүүдэртэй.')

    # A call thrown into a tunnel and reflected.
    im=paper(deep);dr=ImageDraw.Draw(im)
    for j in range(98):
        phi=rr.uniform(-pi,pi)
        rad=rr.uniform(45,340)
        dr.line((292+rad*cos(phi),57+rad*sin(phi),292+1.65*rad*cos(phi),57+1.65*rad*sin(phi)),rr.choice([blue,blue,'#6e32e0',pink]),width=rr.choice([1,1,2]))
    for j in range(35):
        k=(j/34)**1.95
        m=layer(text(6,'ДУУ',round(39+k*280),'Heavy',angle=-13+31*k),292-112*k,55+241*k)
        if j%5==4 or j==0:ink(im,outline(m,2),deep)
        ink(im,m,[white,pink,blue,'#6520de',lime][(j//4)%5] if j%5==4 else '#241068')
    line(im,'ДУУ',180,295,305,'Heavy',lime,18,pink)
    for j in range(12):
        sparkle(dr,rr.randint(0,W),rr.randint(0,H),rr.randint(2,7),white)
    save(im,'Харанхуй хонгилын үзүүрээс ДУУ гэсэн үг цуурай мэт томорч, фосфор ногоон өнгөөр нааш гарч ирнэ.')

    # All-night signal. A vibrating globe split by a single open eye.
    im=paper(pink);d=ImageDraw.Draw(im)
    for j in range(55):
        pts=[]
        for x in range(-10,376,2):
            y=-85+j*12+28*sin(x*.042-j*.24)+38*sin(x*.023+j*.23)
            pts.append((x,y))
        d.line(pts,deep,width=3)
    ring=np.hypot(dx,dy)
    z=np.sqrt(np.maximum(0,1-(ring/164)**2))
    u,v=np.arctan2(dx,164*z),np.arcsin(np.clip(dy/164,-1,1))
    grid=np.maximum(abs(cos(9*u+3*v+1.9*z)),abs(cos(10*v-1.7*u)))
    globe=raw(ramp(np.where(grid>.984,.9,z*.43),[deep,'#512cd4','#9c6efc',white]))
    im.paste(globe,(0,0),raw((ring<=164)*255))
    mask=np.abs(dy)<(83-.00352*dx*dx)
    im.paste(lime,(0,0,W,H),raw(mask*255))
    chrome(im,ring<76,.52+.38*cos(.076*ring+3*a)+.11*B)
    d.ellipse((139,191,221,273),deep)
    sparkle(d,165,209,16,white)
    for x,y,t,w in [(137,95,'НОЙР',226),(225,358,'ГҮЙ',196)]:line(im,t,x,y,w,'Bold',white,-12,blue)
    save(im,'Долгионт хар зураасны дунд торон бөмбөрцөг нүдээ нээнэ. Хоёр цагаан мөрөөр НОЙР, ГҮЙ гэж бичжээ.')

    # A row of digits stretched along the sweep of a pulse.
    im=paper(blue);dr=ImageDraw.Draw(im)
    for j in range(-18,19):
        wave=[(x,225+j*11+(17+j*.69)*sin(x*.055+2*cos(j*.22))+55*math.cos(x*.017)) for x in range(360)]
        dr.line(wave,lime if j%5==0 else '#9584ff')
    for n,(t,x,y,s,a0) in enumerate([('3',95,102,109,18),('2',189,215,143,-5),('1',274,324,151,-19)]):
        m=layer(text(6,t,s,'Heavy',height=179,angle=a0),x,y)
        for j in range(21,0,-1):
            ink(im,shift(outline(m,2),-j,j),deep if j%4 else pink)
        ink(im,outline(m,3),deep);ink(im,m,[pink,white,lime][n])
    for x,y,s in [(267,64,37),(61,357,40),(101,389,8),(302,109,12),(48,312,8)]:sparkle(dr,x,y,s,lime)
    save(im,'Хөх дэвсгэр дээр долгиолсон зураасыг хөндлөн огтолж, том 3, 2, 1 гэсэн тоо шатлан бууна.')

    # The speakers make a flower from the two channels.
    im=paper(lime)
    for x,y in [(57,131),(306,324)]:
        u=X-x;v=Y-y
        ang=np.arctan2(v,u)
        rr0=np.hypot(u,v)
        halo=rr0/(1+.18*cos(12*ang+rr0*.029))
        im.paste(deep,(0,0,W,H),raw(((halo<218)&((halo%14)<9))*255))
        chrome(im,halo<103,.52+.34*cos(halo*.08)+.08*sin(ang*4)+.05*B)
        im.paste(pink,(0,0,W,H),raw((rr0<23)*255))
    line(im,'ХЭМНЭЛ',177,222,320,'Bold',white,26,pink)
    save(im,'Ногоон орчинд хөгжмийн хоёр чанга яригчаас дэлбээ шиг чичиргээ тарна. Голд нь ХЭМНЭЛ гэсэн цагаан үг бий.')


def ayan(save):
    rr=random.Random(61)
    rng=np.random.default_rng(943)
    inkblue='#12365e';night='#0b264c';mist='#f6f7dc';gold='#ffdb78'
    def water(mode=0):
        col=[['#132e5f','#146896','#2aabb7','#63d7cb','#fcf4bb'],
             ['#11153d','#1c3873','#195a8c','#318ba9','#54b5be'],
             ['#14173b','#215d70','#568771','#a4bf62','#e1eb8b']][mode]
        n=field(rng)
        a=n+.095*cos(.08*Y+.019*X)+.08*sin(.023*Y+.064*X)
        b=np.clip((Y+4*sin(Y*.33)+4*texture(rng,4)*sin(.14*X)+sin(Y*1.2)*4).astype(int),0,H-1)
        v=a[b,X]+.035*(B-.5)
        img=raw(ramp(np.round(v*12)/12,col))
        dr=ImageDraw.Draw(img)
        for j in range(910):
            x=rr.randrange(W);y=rr.randrange(H)
            level=v[y,x]+rr.choice([-.09,.08,.13,.21])
            c=tuple(ramp(np.array(level),col).astype(int))
            l=rr.randrange(2,17)
            dr.line((x,y,x+l,y),c)
            if j%4==0:dr.line((x+l-4,y+1,x+l+3,y+1),c)
        return img
    def pad(dr,x,y,r,theta):
        # The nick in each pad follows a different vein.
        u=rr.choice([['#13496a','#167776','#259c72','#67c260','#e2e75b'],
                     ['#155370','#0f6c72','#338f67','#80c56a','#bce87b'],
                     ['#183e59','#206680','#389a8c','#69bf8c','#94e8a1']])
        def point(a,s=1):
            f=r*s*(1+.05*sin(a*5+theta)+.018*cos(13*a))
            return (x+cos(a)*f,y+.58*sin(a)*f)
        pts=[(x,y)]+[point(a) for a in np.arange(theta+.14,theta+6.16,.065)]
        for k,h in enumerate([6,2,0]):
            dr.polygon([(x1,y1+h) for x1,y1 in pts],u[k])
        for j in range(10):
            a=theta+.28+j*.58
            dr.polygon([point(a,.04),point(a,.97),point(a+.23,.74),point(a+.45,.98)],rr.choice(u[2:4]))
            dr.line([point(a,.25),point(a,.83)],u[1])
        dr.line(pts[1:35],u[4],width=max(1,int(r*.035)))
        for _ in range(int(r*.19)):
            a=rr.uniform(theta+.15,theta+5.9)
            p,q=point(a,rr.uniform(.4,.93))
            dr.point((p,q),u[4])
        if r>22:
            dr.ellipse((x+r*.32,y-r*.26,x+r*.32+4,y-r*.26+3),u[1])
            dr.line((x+r*.32,y-r*.26,x+r*.32+2,y-r*.26),mist)
    def bloom(dr,x,y,r,kind=0):
        col=[['#ac3866','#f06384','#f999a0','#ffc4bc','#fff1da'],
             ['#97608d','#c49db5','#eecad1','#fcede0','#ffffe4']][kind]
        for i in (2,1,0):
            amount=(11,14,17)[i]
            for k in range(amount):
                angle=k*pi*2/amount+.41*i
                l=r*rr.uniform(.87,1.16)*(.54+.22*i)
                dx=cos(angle)*l
                dy=sin(angle)*l*.55-r*(.68-.22*i)
                w=r*(.11+.04*i)
                u,v=np.array([x,y]),np.array([dx,dy])
                vn=np.array([-sin(angle),cos(angle)*.7])
                p=[u,u+.32*v+vn*w,u+.61*v+vn*w*.78,u+v,u+.54*v-vn*w,u+.22*v-vn*w*.74]
                dr.polygon([tuple(t) for t in p],col[max(0,(2-i))])
                dr.polygon([tuple(t) for t in [u+.1*v,p[1],p[2],p[3],u+.52*v]],col[3-i//2])
                dr.line([tuple(p[2]),tuple(p[3])],col[4],max(1,int(r*.038)))
        for _ in range(int(r*1.8)):
            a=rr.uniform(-pi,pi);b=rr.random()**.5*r*.21
            px=x+b*cos(a);py=y-r*.21+b*.79*sin(a)
            dr.line((px,py,px,py+r*.08),rr.choice(['#ffa446','#ffd555','#fff499']),max(1,int(r*.02)))
    def rings(dr,x,y,rad,c,l=1):
        for j in range(3):
            r=rad*(1-j*.17)
            for a in (0,93,188,289):
                dr.arc((x-r,y-r*.28,x+r,y+r*.28),a,a+rr.randint(31,84),c,width=l)

    im=water()
    dr=ImageDraw.Draw(im)
    rings(dr,219,124,118,'#c2f5df')
    for x,y,r in [(326,23,57),(287,6,26),(98,27,38),(5,43,69),(77,91,26),(132,57,21),
                  (302,100,25),(351,123,49),(278,363,58),(192,392,41),(357,333,37),
                  (42,308,32),(74,394,57),(313,432,65),(0,435,51),(151,455,46),
                  (152,322,19),(18,138,22),(271,294,19),(107,352,26)]:
        pad(dr,x,y,r,rr.uniform(0,pi*2))
    for x,y,r,k in [(62,58,38,1),(117,74,11,0),(323,98,27,0),(270,360,63,0),(161,406,23,1),(37,369,39,0),(327,395,17,1)]:
        bloom(dr,x,y,r,k)
    m=layer(text(7,'Ayan',271,'Heavy'),181,209)
    ink(im,shift(outline(m,1),2,5),inkblue);ink(im,m,mist)
    for j in range(23):
        x,y=rr.randrange(W),rr.randrange(H)
        if 132<y<295:continue
        sparkle(dr,x,y,rr.randrange(1,5),mist)
    save(im,'Ногоон навч, ягаан ба цагаан усны сараанаар хүрээлсэн цэнхэр усан дээр Ayan гэсэн цайвар үг хөвнө.')

    def koi(dr,cx,cy,rot,k,white):
        def pos(x,y):
            return cx+k*(x*cos(rot)-y*sin(rot)),cy+k*(y*cos(rot)+x*sin(rot))
        def poly(seq,c):
            dr.polygon([pos(x,y) for x,y in seq],c)
        def line(seq,c,width=1):
            dr.line([pos(x,y) for x,y in seq],c,width)
        c=['#813251','#df4341','#fd732f','#ffbd54','#fff2bc']
        if white:c=['#934666','#d699a3','#f5dcbb','#fff1d1','#fffdf1']
        outline=[(-110,-20),(-99,-25),(-85,-27),(-67,-25),(-42,-15),(-21,-4),
                 (2,12),(31,23),(53,25),(70,23),(75,29),(56,40),(32,45),
                 (9,45),(-18,37),(-49,23),(-77,13),(-97,4),(-110,-7)]
        poly([(x+5,y+9) for x,y in outline],night)
        for side in (-1,1):
            poly([(-63,-6),(-50,side*53),(-37,side*55),(-29,side*49),(-21,side*35),(-24,side*19)],c[1])
            for i in range(5):
                line([(-57,0),(-48+i*5,side*(52-i*i*.74))],c[3])
            poly([(57,32),(83,21+side*12),(102,7+side*27),(130,side*33-4),
                  (114,side*14),(85,32)],c[2])
            for i in range(5):line([(65,31),(91,20+side*i*3),(119,side*(14+i*3))],c[3])
        poly(outline,c[1])
        poly(outline[:11]+[(16,34),(-17,25),(-93,0)],c[2])
        poly([(-103,-15),(-80,-24),(-54,-19),(-30,-5),(4,16),(42,28),(4,27),(-57,-7)],c[-1])
        for j in range(22):
            x=rr.randrange(-82,37);y=15+sin(x*.024)*23+rr.randint(-9,9)
            color=rr.choice(['#fb6029','#ff932c',c[3],mist] if white else [c[3],c[3],mist])
            poly([(x,y-7),(x+6,y-3),(x+9,y+5),(x+2,y+6),(x-5,y+2),(x-5,y-4)],color)
        for j in range(60):
            x=rr.randrange(-79,22);y=13+sin(x*.023)*22+rr.randint(-9,9)
            line([(x,y),(x+2,y+1),(x+3,y+3)],rr.choice([c[1],c[-1]]))
        for x,y in [(-96,-20),(-98,-1)]:
            a,b=pos(x,y)
            dr.ellipse((a-3*k,b-3*k,a+3*k,b+3*k),night)
            dr.point((a+1,b),mist)
    im=water(1);dr=ImageDraw.Draw(im)
    rings(dr,169,231,184,'#3288ae')
    koi(dr,206,98,-.31,1.26,False)
    koi(dr,153,372,2.9,1.33,True)
    for x,y,r in [(50,46,22),(44,71,9),(40,103,16),(309,294,24),(316,313,15),(302,323,7)]:
        rings(dr,x,y,r,'#7bdbd2')
    ink(im,text(7,'Хоёр загас',309,'Medium'),mist,180,231)
    save(im,'Цэнхэр усанд нэг цагаан, нэг улбар шар загас эсрэг зүг сэлнэ. Дунд нь Хоёр загас гэсэн бичиг харагдана.')

    im=water(2);dr=ImageDraw.Draw(im)
    for j in range(43):
        pad(dr,rr.randrange(-20,410),rr.randrange(-17,500),rr.randrange(24,101),rr.random()*2*pi)
    bloom(dr,83,293,251)
    bloom(dr,355,20,76,1)
    m=layer(text(7,'Дэлбээ',294,'Heavy'),166,364)
    ink(im,shift(outline(m,1),2,3),'#ffc89d');ink(im,m,night)
    save(im,'Дэлбээ бүр нь ялгарах том ягаан сараана, гүн ногоон навчсын дунд Дэлбээ гэж бараан хөхөөр бичжээ.')

    im=water(1);dr=ImageDraw.Draw(im)
    for j in range(85):
        x,y=rr.randrange(W),rr.randrange(H)
        if 111<y<268 and 60<x<304:continue
        rings(dr,x,y,rr.randrange(3,50),rr.choice(['#62c9d2','#388cbe',night]))
    for j in range(114):
        x,y=rr.randrange(W),rr.randrange(H)
        dr.line((x,y,x-6,y+24),'#6ca3cd')
    m=layer(text(7,'Бороо',272,'Bold'),180,175)
    ink(im,m,mist)
    a=np.asarray(m)
    y0=2*243-Y
    mirrored=a[y0.clip(0,H-1),np.clip((X+sin(Y*3)*10+9*texture(rng,5)).astype(int),0,W-1)]
    ink(im,raw(mirrored*(Y>245)*(.36+.47*sin(Y*1.64))),'#d7f9ff')
    for x,y,r in [(68,222,37),(238,254,76),(154,277,19)]:rings(dr,x,y,r,mist)
    save(im,'Борооны дусал усан дээр олон цагираг үүсгэнэ. Бороо гэсэн үгийн тусгал усны мандал дээр сарнина.')

    v=(Y/236)+.18*texture(rng,31)
    im=raw(ramp(np.round(v*24)/24,['#8560aa','#fc8490','#ffa261','#ffdc78','#fff5bb']))
    dr=ImageDraw.Draw(im)
    dr.ellipse((212,103,326,217),mist)
    for j in range(80):
        x=rr.randrange(W);y=rr.randrange(70,189)
        dr.line((x,y,x+rr.randrange(14,78),y),rr.choice(['#ffc47a','#ffd791','#ffad79']),2)
    for x in range(360):
        y=203-37*(1-x/360)**2+8*sin(x*.041)+rr.randint(-10,4)
        dr.line((x,y,x,211),'#ac6583')
        dr.line((x,202+rr.uniform(-3,5),x,212),inkblue)
    sky=np.asarray(im)
    ly=(424-Y+13*sin(Y*2)+17*texture(rng,6)).clip(0,211).astype(int)
    lx=(X+(Y-210)*.21*sin(Y*2)+texture(rng,13)*15).clip(0,W-1).astype(int)
    lake=sky[ly,lx].copy()
    lake[Y<212]=sky[Y<212]
    im=Image.fromarray(lake)
    dr=ImageDraw.Draw(im)
    for j in range(490):
        x,y=rr.randrange(W),rr.randrange(216,450)
        dr.line((x,y,x+rr.randrange(2,37),y),mist if abs(x-261)<38 else rr.choice(['#a36c8e','#ef8584','#ffd47f']))
    for j in range(70):
        x=rr.choice([rr.randrange(90),rr.randrange(295,390)])
        y=rr.randrange(254,456)+(x>295)*42
        k=rr.uniform(-.56,.39)
        tip=x+(450-y)*k
        dr.polygon([(x-5,450),(x+4,450),(tip,y)],night)
        if j%4==1:dr.line((tip+20*k,y+25,tip-6*k,y-11),night,5)
    for j in range(16):
        x=rr.randrange(190);y=rr.randrange(331,460)
        dr.pieslice((x-35,y-8,x+35,y+8),33,364,night)
    ink(im,text(7,'Үдэш',209,'Regular'),night,120,73)
    save(im,'Алтан шар нар жаргахын өмнө ус ягаан туяатай болжээ. Зүүн дээд талд Үдэш гэсэн үг, эрэг дээр зэгс харагдана.')


def khev(save):
    # Three shuttles, one dark warp. Every colour change is an actual stitch.
    red='#c32420';dark='#1c1520'; ecru='#ffefcb'; flax='#e8a13b'; plum='#782036'
    rng=np.random.default_rng(1888)
    rr=random.Random(443)
    def weave(frame,desc):
        a=np.array(frame.resize((1080,1350),Q)).astype(float)
        x=np.arange(1080)[None,:];y=np.arange(1350)[:,None]
        vertical=((x//6+y//4)%2)==0
        warp=(x%6+y%3*.21)
        weft=(y%4+x%4*.14)
        shine=np.where(vertical,sin(warp*1.047),sin(weft*1.571))
        keys=.86+.12*shine+.08*vertical+.04*sin((x+y)*pi/18)
        rgb0=a*keys[:,:,None]+7*shine[:,:,None]+rng.normal(0,4,(1350,1080,1))
        save(raw(rgb0),desc)
    def rose(dr,x,y,r,colors):
        for j,c in enumerate(colors):
            a=r*(1-j/len(colors))
            pts=[]
            for i in range(16):
                t=i*pi/8
                f=(.62 if i%2 else 1)*a
                pts.append((x+round(cos(t)*f),y+round(sin(t)*f)))
            dr.polygon(pts,c)
    def lozenge(dr,x,y,w,c):
        dr.polygon([(x,y-w),(x+w,y),(x,y+w),(x-w,y)],c)
    def vine(dr,x,y,l,d,c,width=5):
        # Paired right-angle curls.
        dr.line([(x,y),(x+l,y),(x+l,y+l*d),(x+l*.24,y+l*d),(x+l*.24,y+l*.31*d),
                 (x+l*.65,y+l*.31*d),(x+l*.65,y+l*.65*d)],fill=c,width=width,joint='curve')
    im=paper(red);dr=ImageDraw.Draw(im)
    for y in range(-40,510,58):
        for x in range(-40,420,58):
            lozenge(dr,x,y,25,plum)
            lozenge(dr,x,y,19,red)
            lozenge(dr,x,y,6,flax)
    for i,(r,c) in enumerate([(227,dark),(217,flax),(206,dark),(188,ecru),(165,dark),(141,red),(119,dark),(95,ecru),(79,dark)]):
        rose(dr,180,226,r,[c])
    for y,direction in [(38,1),(411,-1)]:
        for x,l in [(176,-57),(184,57)]:
            vine(dr,x,y,l,(1 if l>0 else -1)*direction,dark,13)
            vine(dr,x,y,l,(1 if l>0 else -1)*direction,flax,6)
    m=layer(text(8,'KHEV',330,'Heavy'),180,225)
    ink(im,shift(outline(m,8),2,9),red)
    ink(im,outline(m,7),dark)
    ink(im,shift(m,0,4),red)
    ink(im,m,ecru)
    for x in (36,324):
        for y in (41,408):rose(dr,x,y,27,[ecru,red,flax,dark])
    weave(im,'Улаан нэхээсний найман хошуут хээний голд KHEV хэмээх цайвар үг, дээр доор нь угалз байна.')

    # A ram facing the viewer, horns curling around the type.
    im=paper(flax);dr=ImageDraw.Draw(im)
    for y in range(6,H,16):
        for x in range(0,W,16):
            if (x//16+y//16)%2==0:lozenge(dr,x,y,3,red)
    for side in (-1,1):
        def reflect(points):
            return [(180+side*x,y) for x,y in points]
        def polygon(points,c):dr.polygon(reflect(points),c)
        polygon([(0,91),(58,117),(79,184),(51,224),(32,285),(0,310)],dark)
        polygon([(1,101),(39,128),(71,186),(33,218),(25,277),(1,299)],ecru)
        polygon([(0,92),(41,110),(18,151),(3,228),(0,218)],red)
        polygon([(27,170),(57,172),(47,189),(28,185)],dark)
        polygon([(38,175),(48,177),(40,180)],flax)
        polygon([(61,169),(120,167),(103,194),(62,200),(41,186)],red)
        polygon([(90,176),(117,171),(102,181),(64,189)],dark)
        polygon([(4,267),(29,257),(20,278),(5,286)],dark)
        polygon([(0,315),(83,225),(69,274),(105,249),(96,278),(147,266),(115,303),(156,308),(105,323),(33,312)],red)
        for i in range(5,122,14):
            polygon([(i,300),(i+9,289),(i+6,303)],flax)
        for k in range(170):
            t=4.18+k*.043
            r=84-k*.39
            x=91+r*.86*cos(t);y=108+r*.83*sin(t)
            w=31-k*.15
            h=(x+w*cos(t),y+w*sin(t))
            p=(x-w*cos(t),y-w*sin(t))
            if k:
                polygon([a,b,p,h],dark if k%14 in (1,2,3) else plum)
                u=(x+.57*w*cos(t),y+.57*w*sin(t))
                v=(x-.48*w*cos(t),y-.48*w*sin(t))
                polygon([a0,b0,v,u],ecru if k%14 in (1,2) else red)
            a,b=h,p
            a0,b0=(x+.57*w*cos(t),y+.57*w*sin(t)),(x-.48*w*cos(t),y-.48*w*sin(t))
    for y in (33,59,85):lozenge(dr,180,y,10,dark)
    m=layer(text(8,'УГАЛЗ',269,'Bold'),180,378)
    ink(im,shift(m,3,3),ecru);ink(im,m,dark)
    weave(im,'Алтан шар дэвсгэр дээрх хонины улаан эвэр хоёр тийш мушгирч, доод талд нь УГАЛЗ гэж хар утсаар нэхжээ.')

    # A folded tartan. Lettering travels along the bias.
    u=(X+Y+3)//5
    v=(X-Y+4)//5
    def stripe(n):
        return np.select([n%56<2,n%56<4,n%56<8,n%56<9,n%56<18,n%56<24,n%56<26,n%56<30,
                          n%56<38,n%56<39,n%56<46,n%56<52],[1,2,3,1,0,4,1,0,3,1,2,3],0)
    values=np.where(((X//2+Y//2)%2)==0,stripe(u),stripe(v))
    im=raw(np.array(list(map(rgb,[dark,ecru,red,plum,flax])))[values])
    for t,x,y,s,c,fontweight in [('СҮЛ',118,159,197,ecru,'Heavy'),('ЖЭЭ',240,286,191,flax,'Heavy')]:
        m=layer(text(8,t,s,fontweight,angle=45),x,y)
        ink(im,shift(outline(m,8),0,8),red)
        ink(im,outline(m,8),dark);ink(im,m,c)
    weave(im,'Хар, улаан, алтан шар дөрвөлжин нэхээсийг дагуулж СҮЛ, ЖЭЭ гэсэн хоёр мөрийг ташуу өржээ.')

    # A counting cloth, with numerals occupying alternate cells.
    im=paper(ecru);dr=ImageDraw.Draw(im)
    for j in range(5):
        for i in range(4):
            x=45+90*i;y=45+90*j
            if (i+j)%2:
                dr.rectangle((x-45,y-45,x+44,y+44),dark)
                rose(dr,x,y,46,[red,flax,red,dark,ecru,red])
                for a in (-1,1):
                    for b in (-1,1):
                        lozenge(dr,x+30*a,y+30*b,8,red)
                        lozenge(dr,x+30*a,y+30*b,3,ecru)
            else:
                t=str(2*j+i//2)
                m=layer(text(8,t,61,'Medium' if j%2 else 'Bold',height=66),x,y)
                ink(im,shift(m,2,2),flax)
                ink(im,m,red)
    weave(im,'Шатрын хөлөг мэт алагласан хорин нүдэнд найман хошуут цэцэг ба 0–9 хүртэлх тоо ээлжилнэ.')

    # Folded, mirrored wings with split feather tips.
    im=paper(dark);dr=ImageDraw.Draw(im)
    for j in range(0,H,23):
        for i in range(0,W,23):
            lozenge(dr,i,j,3,plum)
    for x,y,r in [(31,32,18),(329,32,18),(31,410,19),(329,410,19),(85,374,10),(275,374,10),(180,31,10)]:
        rose(dr,x,y,r,[flax,red,ecru])
    dr.ellipse((123,56,237,170),red)
    for side in [-1,1]:
        def fig(pts,c):dr.polygon([(180+side*x,y) for x,y in pts],c)
        fig([(0,300),(24,265),(80,403),(31,372),(0,437)],red)
        fig([(0,309),(59,389),(27,364),(0,411)],flax)
        fig([(0,309),(22,349),(0,379)],dark)
        fig([(0,121),(23,145),(78,155),(144,109),(173,34),(169,204),(131,286),(61,320),(0,284)],red)
        for k in range(8):
            x=168-k*14;y=42+k*28
            fig([(x,y),(x+1,y+63),(32,243+k*5),(17,214+k*6)],dark)
            fig([(x-5,y+14),(x-5,y+49),(32,235+k*5),(24,217+k*6)],ecru if k%2==0 else flax)
            fig([(x-11,y+38),(x-9,y+47),(44,229+k*6)],red)
        fig([(0,85),(21,94),(27,152),(50,187),(22,246),(0,291)],ecru)
        fig([(0,141),(13,155),(31,191),(0,235)],red)
    dr.polygon([(181,89),(218,101),(181,112)],flax)
    dr.ellipse((183,95,190,102),dark)
    m=layer(text(8,'ЖИГҮҮР',311,'Heavy'),180,254)
    ink(im,outline(m,6),dark)
    ink(im,shift(m,0,4),red);ink(im,m,ecru)
    weave(im,'Өд бүрийг нь шар, цагаан утсаар нэхсэн жигүүртэн улаан нарны өмнө далавчаа дэлгэнэ. Дундуур нь ЖИГҮҮР гэж бичжээ.')

def render(i,save):
    def output(img,description):
        if img.size==(W,H):img=img.resize((1080,1350),Q)
        assert img.mode=='RGB' and img.size==(1080,1350)
        save(img,description)
    {1:toos,6:togloom,7:ayan,8:khev}[i](output)
