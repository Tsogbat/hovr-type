"""Build Kitblock from the editable marker centre lines."""
import sys
import argparse
from pathlib import Path
from fontTools.ttLib import TTFont
from math import pi
import re
from string import ascii_letters, digits
from shapely.ops import substring

import numpy as np
from shapely.geometry import box,LineString,Polygon,Point
from shapely.ops import unary_union as union
from shapely.affinity import rotate

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'script-tools'))
from build import Studio, WEIGHTS, MONGOL, name, trace, skew, transform

VERSION='0.110'

class Kitblock(Studio):
    win_ascent=1150
    x_height=553
    cap_height=720

    def __init__(self,weight):
        super().__init__('Kitblock',weight)
        self.marker=False
        self.pressure=22+109*self.ink**.85
        self.width=.96+self.ink*.135
        self.nib=18+self.ink*61
        t=np.linspace(0,2*pi,24,endpoint=False)
        self.quill=np.stack([np.cos(t),.84*np.sin(t)],axis=-1)

    def master_path(self):
        return HERE/'paths.txt'

    def line(self,source,factor=1,fading=False):
        if fading or not self.marker: return super().line(source,factor,fading)
        return union([transform(LineString(pts*[1,1/self.aspect]).buffer(self.nib*factor,quad_segs=10),1,self.aspect)
                      for pts in trace(source)])

    def stamp(self,x,y):
        r=27+self.nib*.61
        return rotate(box(x-r*.51,y-r*.51,x+r*.51,y+r*.51).buffer(r*.44),10,origin=(x,y))

    def body(self,path,lower=False,thick=1):
        path=re.sub(r'V(-?\d+)(?:\s+(-?\d+))?(?:\s+(-?\d+))?',
                    lambda m:f'M{m[1]} {m[2] or (474 if lower else 634)} L{m[1]} {m[3] or 103}',path)
        return super().body(path,lower,thick)

    def skeletons(self):
        data=super().skeletons()
        data['Ө']=data['О']+' M25 351 L481 368'
        data['ө']=data['о']+' M18 280 L398 293'
        data['ү']='M12 464 L204 188 L419 479 M204 188 L196 -126'
        data['ф']='M294 654 L284 -125 M161 475 L416 475 C519 475 563 449 563 339 L563 239 C563 127 525 99 414 99 L161 99 C50 99 14 139 14 239 L14 333 C14 436 51 475 161 475'
        data['б']='M371 672 L176 650 C43 635 24 560 24 407 L24 217 C24 120 74 90 216 90 C357 90 407 122 407 253 C407 382 357 412 209 412 C98 412 34 369 24 291'
        data['Ł']=data['L']+' M-50 274 L218 422'
        data['л']=data['Л']
        data['Џ']='M33 634 L23 110 L459 110 L469 641 M245 108 L243 -13'
        data['џ']=data['Џ']
        data['Æ']='M3 91 L121 631 L699 641 M340 627 L329 104 L682 115 M339 364 L641 369 M65 309 L327 315'
        data['Þ']='M33 646 L24 95 M36 529 L297 529 C415 529 462 479 462 362 C462 254 408 208 304 208 L26 208'
        data['ð']='M29 552 L317 721 M61 709 C353 598 411 487 402 275 C402 140 378 94 213 94 C51 94 21 130 21 252 C21 365 59 401 170 401 C303 401 344 389 402 351'
        data['ŋ']='M33 473 L23 101 M34 333 C102 451 143 469 272 469 C385 469 411 419 411 303 L400 -17 C394 -126 366 -149 218 -157'
        data['Ŋ']='M18 99 L36 633 L466 117 M484 630 L467 51 C458 -119 408 -168 304 -160'
        data['Ћ']='M18 630 L372 638 M135 635 L125 103 M133 329 C262 453 484 482 482 303 L471 95'
        data['Ђ']='M18 630 L372 638 M135 635 L125 103 M133 329 C262 453 484 482 482 303 C482 164 440 94 316 94'
        return data

    def highlight(self,shape):
        # Lift a curved strip and a bead out of the upper-left shoulder.
        d=7+self.ink*26
        inset=shape.buffer(-d)
        pieces=[p for p in getattr(inset,'geoms',[inset]) if isinstance(p,Polygon)]
        if not pieces: return shape
        main=max(pieces,key=lambda p:p.area)
        outline=LineString(main.exterior.coords)
        a,_,_,e=main.bounds
        corner=outline.project(Point(a,e))
        twice=LineString(list(outline.coords)+list(outline.coords)[1:])
        span=min(117,outline.length*.09)
        if corner<span*1.7: corner+=outline.length
        r=4+self.ink*10
        stripe=substring(twice,corner-span*.68,corner+span*.63)
        dot=twice.interpolate(corner+span*.63+3.6*r)
        return shape.difference(stripe.buffer(r).union(dot.buffer(r*.97)))

    def extras(self):
        super().extras()
        gloss=[]
        flash=[]
        followers=[name(c) for c in self.letter if (len(c)==1 and c.isalpha()) or c in self.caret]
        # The wide bowls need a smaller inner mark inside the legal signs.
        for sign,base in [('©','C'),('®','R'),('Ⓟ','P')]:
            shape,_=self.letter[base]
            a,b,u,v=shape.bounds
            scale=min(377/(u-a),390/(v-b))
            ring=Point(0,331).buffer(355).difference(Point(0,331).buffer(355-self.nib*.78))
            inner=transform(shape,scale,scale,-(u+a)*scale/2,331-(v+b)*scale/2)
            self.center(sign,ring.union(inner))
        for c in sorted(set(ascii_letters+digits+MONGOL+MONGOL.lower())):
            ink,width=self.letter[c]
            g=name(c)
            source=self.highlight(ink)
            self.letter[c+'gl']=(source,width)
            gloss.append(f'sub {g} by {name(c+"gl")};')
            for follower in (g,name(c+'gl')):
                if follower not in followers:
                    followers.append(follower)
            if c in 'AFKRTZXtksrzaАБЖКОРСТХЯабзклоөстря':
                # A trailing flick under the word, opt-in with swsh.
                under=self.line(f'M{width+50} 6 C{width+217} -236 25 -74 -509 -213',.89,True)
                for suffix,form in (('',ink),('gl',source)):
                    self.letter[c+suffix+'sw']=(form.union(under),width+175)
                    flash.append((name(c+suffix),name(c+suffix+'sw')))
        self.feature('ss01',['featureNames { name "Highlights"; };',*gloss])
        self.features.extend([
            '@Run = ['+' '.join(followers)+'];',
            '@Ends = ['+' '.join(a for a,b in flash)+'];',
            '@Tags = ['+' '.join(b for a,b in flash)+'];',
        ])
        self.feature('swsh',["ignore sub @Ends' @Run;","sub @Ends' by @Tags;"])

    def build(self):
        super().build()
        # Keep this family's proof cycle independent of the shared builder.
        stem=HERE/'fonts'/('Kitblock-'+WEIGHTS[self.w])
        font=TTFont(stem.with_suffix('.ttf'),recalcTimestamp=False)
        font['head'].fontRevision=float(VERSION)
        for record in font['name'].names:
            if record.nameID==3:
                record.string=f'hovr.type;{VERSION};{stem.name}'.encode(record.getEncoding())
            elif record.nameID==5:
                record.string=f'Version {VERSION}'.encode(record.getEncoding())
        font.save(stem.with_suffix('.ttf'))
        font.flavor='woff2'
        font.save(stem.with_suffix('.woff2'))
        font.close()

    def alphabet(self):
        old=self.nib
        self.marker=True
        skeletons=self.skeletons()
        for c,path in skeletons.items():
            small=c in 'вгджзиклмнтцчшщъыьэюяпĸџ'
            lower=c.islower() and not small
            narrow=c in 'BВЗЯRБЬЪЫЁЕЭ35869'
            self.nib=self.pressure*(.88 if lower else 1)
            self.aspect=.93-.24*self.ink
            if c in 'esеө': self.nib*=.836
            if c in 'ШЩЫшщы': self.nib*=.87
            if c in 'Фф': self.nib*=.85
            if c in 'GСCсcЭэSЗз358694': self.nib*=.906
            if c in 'm': self.nib*=.94
            if c in 'ßðþæÆ': self.nib*=.79
            self.nib*=.97 if narrow else 1.
            if c in 'Øø':
                base,slash=('O','M3 66 L516 682') if c=='Ø' else ('o','M-3 62 L423 505')
                shape=self.body(skeletons[base],lower).union(self.line(slash,.34))
            else:
                shape=self.body(path,lower)
            # Round the counters after the centre lines have been welded.
            r=7+self.ink*12
            shape=shape.buffer(r).buffer(-r)
            # Open up two-storey counters at the heavier end of the family.
            sy=(.735 if small else 1.)
            vertical=1+(self.nib-60)*-.0003
            # Preserve the round outside silhouette while giving back air to the inner turns.
            shape=skew(transform(shape,self.width*(.86 if small else 1),sy*vertical),.11)
            pad=35-self.ink*25
            self.center(c,shape,pad)
        self.marker=False
        self.nib=old
        self.finish_alphabet()

    def join(self,c,word,factor=.94):
        shapes=[]
        carets=[]
        x=0
        for i,ch in enumerate(word):
            shape,advance=self.letter[ch]
            shape=transform(shape,dx=x)
            if i:
                carets.append(x)
                y=403 if word[i-1] in 'ftſ' else 276
                # Bridge the tops of consecutive capitals so they keep two legs.
                if word in ('ТТ','ҮҮ','Th'):
                    y=round(min(shapes[-1].bounds[3],shape.bounds[3])-self.pressure*self.aspect*.85)
                elif word=='үү':
                    y=round(min(shapes[-1].bounds[3],shape.bounds[3])-self.pressure*self.aspect*.66)
                strip=box(-500,y-8,4500,y+8)
                a=shapes[-1].intersection(strip)
                b=shape.intersection(strip)
                if not a.is_empty and not b.is_empty:
                    x1=a.bounds[2]-8
                    x2=b.bounds[0]+8
                    shapes.append(self.line(f'M{x1} {y} L{x2} {y+13}',1.05))
            shapes.append(shape)
            x+=advance
        if len(c)>1: self.caret[c]=[round(a*factor) for a in carets]
        self.letter[c]=(transform(union(shapes),factor,1),round(x*factor))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--weights',nargs='+',type=int,default=list(WEIGHTS))
    for weight in p.parse_args().weights: Kitblock(weight).build()
