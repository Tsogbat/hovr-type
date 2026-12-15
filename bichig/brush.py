"""Bichig. Ink paths in writing coordinates, y = 404 is the joining line.
Each path starts at (x,y,width), then cubic controls and the next pen width.
The two sides of a stroke are fitted as matching quadratic arcs for wght.
"""
from math import hypot
import re
from fontTools.pens.ttGlyphPen import TTGlyphPen

def flow(x,y):
    d=y-404
    return x-.16*d+.00017*d*d, 404+d*(1.025+.00009*abs(d))

def draw(name,advance,weight):
    pen=TTGlyphPen(None)
    offset=0
    def stroke(start,*legs):
        x,y,p=start
        left=[]; right=[]
        for a,b,c,d,u,v,q in legs:
            def point(t):
                s=1-t
                dx=s*s*(a-x)+2*t*s*(c-a)+t*t*(u-c)
                dy=s*s*(b-y)+2*t*s*(d-b)+t*t*(v-d)
                norm=hypot(dx,dy)
                nx,ny=-dy/norm,dx/norm
                # Slightly oblique brush. Both side edges follow the nib.
                r=(p+(q-p)*t*t*(3-2*t))*weight/2
                mx=(nx+.19*ny)*r
                my=(.19*nx+.92*ny)*r
                X=offset+s**3*x+3*s*s*t*a+3*s*t*t*c+t**3*u
                Y=s**3*y+3*s*s*t*b+3*s*t*t*d+t**3*v
                return flow(X+mx,Y+my),flow(X-mx,Y-my)
            pts=[point(i/12) for i in range(13)]
            for j,side in enumerate((left,right)):
                if not side: side.append((None,pts[0][j]))
                for k in range(0,12,2):
                    z,m,w=[pts[h][j] for h in (k,k+1,k+2)]
                    ctrl=tuple(2*mm-(zz+ww)*.5 for zz,mm,ww in zip(z,m,w))
                    side.append((ctrl,w))
            x,y,p=u,v,q
        pen.moveTo(left[0][1])
        for ctrl,end in left[1:]:pen.qCurveTo(ctrl,end)
        def cap(i,u,v):
            a,b=left[i][1];c,d=right[i][1]
            pen.qCurveTo(((a+c)/2+.62*u,(b+d)/2+.62*v),(c,d) if i==-1 else (a,b))
        a,b=left[-1][1];c,d=right[-1][1]
        cap(-1,b-d,c-a)
        for j in range(len(right)-1,0,-1):pen.qCurveTo(right[j][0],right[j-1][1])
        a,b=left[0][1];c,d=right[0][1]
        cap(0,d-b,a-c)
        pen.closePath()

    def join(x=0,end=None):
        e=advance-offset+24 if end is None else end
        stroke((x,404,66),(x+(e-x)*.31,400,x+(e-x)*.66,408,e,404,66))
    def tooth(x):
        stroke((x,402,72),(x+9,330,x-67,180,x+48,66,8))
    def shin(x):
        stroke((x,414,60),(x+10,242,x+30,52,x+223,-104,5))
    def dot(x,y):
        def pt(u,v):
            return flow(offset+x+u*weight*.93+v*.25,y+v*(.65+.35*weight))
        pen.moveTo(pt(-40,-71))
        pen.qCurveTo(pt(42,-21),pt(-41,27),pt(11,73))
        pen.qCurveTo(pt(95,48),pt(72,-57),pt(-40,-71))
        pen.closePath()
    def crown():
        stroke((80,781,16),(220,702,359,723,453,830,56))
        stroke((134,759,24),(254,675,224,494,245,384,78))
    def hook(x):
        stroke((x-206,788,8),(x-147,667,x-38,674,x+44,694,86))
        stroke((x+57,714,63),(x-42,606,x-10,503,x-22,392,43))
    def endhook(x):
        stroke((x,404,66),(x+192,400,x+153,282,x+104,117,9))
    def curl(x):
        stroke((x,404,66),(x+211,416,x+231,270,x+123,101,113),
               (x+28,-48,x-109,-156,x+18,-301,7))
    def loop(x):
        stroke((x-8,405,65),(x-56,318,x-82,102,x+72,97,119),
               (x+234,92,x+301,225,x+253,407,34))

    syllable=re.fullmatch(r'_(B|F|P|Gx?|K2?)(A|Aa|I|O|OI|Ue|W|M|L)\.(init|medi|fina|isol)',name)
    if syllable:
        base,vowel,form=syllable.groups()
        offset=(46 if base in ('B','F','P') else 47) if form in ('init','isol') else 0
        last=form in ('fina','isol')
        bowl=vowel in ('O','OI','Ue')
        closed=base in ('B','F','P')
        if closed:
            anchor=633 if bowl else 565
            if base=='P':anchor-=29
            if bowl:
                stroke((48,388,69),(40,835,anchor-33,871,anchor,390,61))
                join(23,anchor+7)
                second=310 if base=='P' else 340
                stroke((second,410,52),(second-28,8,anchor-23,-59,anchor,393,98))
                if base=='P':
                    stroke((301,412,54),(314,127,122,168,-37,54,13))
                else:
                    stroke((43,409,62),(5,-49,second+9,6,second,326,82))
            else:
                stroke((41,387,72),(44,789,anchor-32,879,anchor,391,68))
                if base=='P':
                    join(16,306)
                    stroke((303,411,62),(369,97,122,167,-42,31,10))
                else:
                    loop(61);join(26,317)
            if base=='F':stroke((153,84,82),(121,-20,114,-89,264,-215,8))
        else:
            anchor=593 if bowl else 430
            if bowl:
                stroke((165,48,7),(28,200,-36,438,108,615,91),
                       (274,819,656,767,592,264,51),
                       (563,36,350,40,307,193,106),(280,290,304,343,339,414,59))
                join(320,602)
            else:stroke((174,37,9),(22,172,-15,430,67,569,96),
                    (200,795,441,727,anchor,386,55))
            if base=='K2':stroke((42,438,79),(75,269,-55,189,11,8,8))
            if base=='K':stroke((18,397,62),(83,438,179,355,227,447,13))
            if base=='Gx':dot(132,-137);dot(362,-128)
        if vowel in ('A','Aa','L','M'):tooth(anchor)
        if vowel=='I':shin(anchor)
        if vowel=='OI':shin(anchor+185)
        if vowel=='W':stroke((anchor,416,63),(anchor+17,81,anchor+286,-233,anchor+364,75,8))
        if vowel=='M':
            x=anchor-232
            stroke((x-64,905,73),(x+93,855,x+189,878,x+270,973,10))
            stroke((x-64,910,34),(x-16,860,x-4,734,x-1,698,61))
        if vowel=='L':
            x=anchor-42
            stroke((x-215,980,12),(x-156,857,x-44,876,x+36,894,85))
            stroke((x+59,926,58),(x-28,822,x-20,670,x-51,567,55))
        if last:
            if vowel=='Aa':
                join(anchor-16,advance-offset-271);curl(advance-offset-282)
            elif vowel!='O':
                join(anchor-16,advance-offset-222);endhook(advance-offset-232)
        else:join(anchor-16)
    elif name.startswith('uni181') and len(name)==7 and name[-1].isdigit():
        # Native figures. Extra space on the left accommodates the sweep of the nib.
        if name=='uni1810':
            stroke((269,674,55),(22,623,23,-63,269,49,118),
                (481,146,513,764,269,674,55))
        elif name=='uni1811':
            stroke((238,391,10),(171,159,-5,424,155,608,106),
                   (275,746,484,720,465,389,52),(449,110,159,-82,33,101,11))
        elif name in ('uni1812','uni1813'):
            stroke((141,-12,12),(32,213,25,638,244,673,106),
                (521,717,419,312,313,23,55))
            k=0 if name=='uni1812' else 270
            if k:stroke((389,607,45),(573,803,904,710,587,26,74))
            stroke((302+k,29,52),(414+k,63,475+k,14,556+k,74,92))
        elif name=='uni1814':
            stroke((244,482,13),(16,357,-8,15,232,48,107),
                (478,82,463,357,260,726,50))
        elif name=='uni1815':
            stroke((97,332,14),(3,211,12,43,121,50,112),
                (325,63,300,411,449,694,42))
            stroke((443,693,60),(517,548,531,178,625,-8,92))
        elif name=='uni1816':
            stroke((537,616,13),(314,821,-37,561,80,214,105),
                (184,-95,454,36,451,199,61),(448,334,371,395,264,380,91))
            stroke((283,504,21),(253,440,252,323,265,201,73))
        elif name=='uni1817':
            stroke((98,0,12),(-52,368,246,448,252,242,71),
               (260,-37,455,-13,498,205,106),(563,534,312,840,92,597,12))
        elif name=='uni1818':
            stroke((354,720,114),(208,497,61,220,50,26,48))
            stroke((39,32,64),(140,73,286,40,390,52,80))
            stroke((370,23,52),(374,105,391,210,454,295,12))
        else:
            stroke((261,-17,9),(76,233,-45,574,198,657,123),
              (372,717,515,543,260,306,35))
            stroke((246,299,46),(335,334,388,292,460,346,96))
    elif name=='uni20AE':
        stroke((84,630,27),(232,715,453,602,683,707,113))
        stroke((375,668,97),(282,416,437,29,216,-22,10))
        for k in (0,134):stroke((110,112+k,15),(205,217+k,419,160+k,555,264+k,78))
    elif name=='uni1800':
        stroke((246,196,10),(84,274,79,612,314,575,122),
              (511,544,493,177,197,-135,30))
    elif name in ('uni1801','uni1802','uni1803','uni1804','uni1805'):
        for x,y in {'uni1801':[(162+i*254,407) for i in range(4)],'uni1802':[(162,407)],
                    'uni1803':[(162,407),(416,407)],'uni1804':[(162,277),(162,537)],
                    'uni1805':[(162,407),(476,407),(319,607),(319,207)]}[name]:
            dot(x,y)
    elif name=='uni1806':stroke((63,396,12),(282,485,353,329,539,434,96))
    elif name in ('uni1808','uni1809'):
        for i in range(1 if name=='uni1808' else 2):
            offset=220*i
            stroke((61,591,9),(228,568,284,319,96,221,96))
    elif name=='uni180A':join()
    elif name=='_A.isol' or name in ('_A.init','_M.init','_L.init','_N.init'):
        stroke((1,548,8),(223,737,263,515,231,293,103),
            (219,209,228,124,279,45,5))
        stroke((244,227,36),(274,397,342,414,474,404,66))
        if name=='_A.isol':curl(462)
        else:join(435)
        if name=='_M.init':crown()
        if name=='_L.init':hook(247)
        if name=='_N.init':dot(264,-68)
    elif name in ('_A.medi','_M.medi','_L.medi','_N.medi','_H.medi'):
        join();tooth(37)
        if name=='_H.medi':tooth(317)
        if name=='_N.medi':dot(47,-68)
        if name=='_M.medi':
            stroke((-89,745,14),(25,659,194,653,270,744,66))
            stroke((-40,708,18),(35,645,43,576,37,399,73))
        if name=='_L.medi':hook(53)
    elif name in ('_A.fina','_L.fina','_N.fina','_M.fina','_N.fina.mvs'):
        stroke((15,408,66),(-9,269,51,139,201,101,83))
        if name=='_L.fina':
            stroke((192,88,77),(146,402,226,642,305,694,52))
            stroke((28,788,8),(87,667,227,674,304,694,76))
        else:
            stroke((195,71,81),(134,333,281,777,476,852,7))
        if name=='_M.fina':
            stroke((-23,657,96),(81,617,178,664,249,768,9))
            stroke((-23,660,41),(34,581,13,489,19,397,72))
        if name=='_N.fina':dot(180,-91)
        if name=='_N.fina.mvs':dot(525,145)
    elif name in ('_Dd.medi','_Dd.fina'):
        loop(61)
        if name=='_Dd.medi':join();tooth(606)
        else:
            join(0,590)
            stroke((588,419,69),(554,286,611,138,763,98,81))
            stroke((759,76,84),(715,346,813,764,1023,856,8))
    elif name in ('_O.medi','_O.init','_O.fina','_Ue.fina'):
        if name=='_O.init':offset=45
        loop(61);join(0,324 if name=='_O.fina' else 525 if name=='_Ue.fina' else None)
        if name=='_Ue.fina':endhook(516)
    elif name in ('_I.medi','_I.init','_R.medi','_R.init','_Y.medi','_Y.init'):
        if name.endswith('.init'):offset=60
        join();shin(30)
        if name.startswith('_R'):stroke((83,147,43),(79,45,21,-9,-87,-33,6))
        if name.startswith('_Y'):stroke((213,-69,40),(145,-172,9,-175,-69,-58,6))
    elif name in ('_I.fina','_R.fina','_I.isol'):
        if name.endswith('.init') or name.endswith('.isol'):offset=48
        stroke((174,37,9),(22,172,-15,430,67,569,96),
              (200,795,431,727,416,386,43))
        if name=='_R.fina':stroke((54,198,72),(16,130,-32,96,-102,81,7))
    elif name in ('_H.init','_Hx.init'):
        join(47,170)
        stroke((278,67,4),(118,286,85,668,354,691,94),
               (599,712,476,355,563,62,22))
        join(511)
        if name=='_Hx.init':dot(237,-85);dot(436,-89)
    elif name=='_Hx.medi':
        join();tooth(37);tooth(317);dot(61,-68);dot(340,-68)
    elif name in ('_H.fina','_Hx.fina'):
        join(0,292);tooth(37)
        stroke((289,416,74),(275,276,340,169,471,119,93))
        stroke((463,87,70),(414,319,459,591,643,690,8))
        if name=='_Hx.fina':dot(242,-71);dot(464,-89)
    elif name in ('_G.medi','_G.init','_Gx.init','_Gx.medi'):
        if name.endswith('.init'):offset=47
        if name.startswith('_Gx'):dot(97,-103);dot(283,-103)
        stroke((156,74,8),(21,220,-26,461,95,555,89),
              (234,663,334,560,364,383,69))
    elif name in ('_K.init','_K.medi','_K.fina','_K2.init','_K2.medi','_K2.fina'):
        if name.endswith('.init'):offset=46
        if name.endswith('.fina'):
            stroke((178,41,8),(-24,274,-1,668,246,689,97),
               (445,706,603,443,428,173,44),(307,-14,203,-163,338,-294,93))
        else:
            stroke((174,37,9),(22,172,-15,430,67,569,96),
                (200,795,413,727,416,371,60))
        if name.startswith('_K2'):stroke((42,438,79),(75,269,-55,189,11,58,8))
        else:stroke((18,397,62),(83,438,179,355,243,447,13))
    elif name in ('_B.fina','_P.fina','_F.fina'):
        stroke((31,395,74),(63,787,437,814,563,561,94),
             (731,224,281,-49,507,-286,8))
        if name=='_P.fina':
            join(0,315)
            stroke((313,421,63),(409,119,145,165,-37,57,17))
        else:
            loop(56);join(0,312)
            if name=='_F.fina':stroke((153,84,82),(121,-20,114,-89,264,-215,8))
    elif name in ('_P.init','_P.medi'):
        if name=='_P.init':offset=45
        join(24,306)
        stroke((315,418,60),(395,164,160,143,-40,44,11))
        stroke((46,379,80),(14,855,501,884,547,366,60))
    elif name in ('_U.fina','_B.init','_B.medi','_F.init','_F.medi'):
        if name.endswith('.init') or name.endswith('.isol'):offset=46
        stroke((565,384,68),(548,702,303,874,114,646,87),
               (-11,495,0,88,185,88,120),(309,88,397,221,337,412,38))
        join(23,353)
        if name.startswith('_F'):stroke((153,84,82),(121,-20,114,-89,264,-215,8))
    elif name in ('_Ch.medi','_Ch.init','_Ch.fina','_J.medi','_J.init','_J.fina'):
        if name.endswith('.fina'):join(0,560);endhook(546)
        else:join()
        if name.startswith('_Ch'):
            if name=='_Ch.init':offset=162
            stroke((287,414,55),(239,308,296,142,345,111,70))
            stroke((349,111,71),(220,84,66,209,-57,-3,10))
        else:stroke((315,411,39),(320,233,193,188,-27,20,112))
    elif name in ('_W.init','_W.medi','_W.fina','_Z.init','_Z.medi','_Z.fina',
                  '_C.init','_C.medi','_C.fina','_Hr.medi','_Hr.fina','_Zr.init',
                  '_Rh.init','_Rh.medi','_Rh.fina','_Cr.init'):
        if name.startswith('_Hr') or name=='_Zr.init':
            if name.endswith('.fina'):join(242,advance-220);endhook(advance-235)
            else:join(282 if name=='_Zr.init' else 242)
        elif not name.startswith('_Rh'):
            if name.endswith('.fina'):join(0,advance-220);endhook(advance-235)
            else:join(47 if name.endswith('.init') else 0)
        if name.startswith('_W'):
            if name=='_W.init':offset=60
            stroke((31,416,63),(52,81,311,-233,404,75,8))
        elif name.startswith('_Hr') or name=='_Zr.init':
            if name=='_Zr.init':offset=45
            stroke((37,420,67),(36,188,43,-2,147,-125,30))
            stroke((130,-132,49),(221,-85,332,-86,356,-41,87))
            stroke((244,417,47),(257,215,303,102,359,-49,72))
        elif name.startswith('_Rh'):
            if name=='_Rh.init':offset=46
            stroke((461,82,12),(377,-179,45,-33,39,386,79),
                (32,875,584,920,532,475,104),(512,304,485,190,569,52,8))
            stroke((304,492,8),(392,614,571,581,539,425,75))
            stroke((526,198,49),(544,374,627,399,767,404,66))
            if name.endswith('.fina'):join(747,818);endhook(806)
            else:join(745)
        elif name=='_Cr.init':loop(101);loop(596)
        else:
            if name.endswith('.init'):offset=162
            stroke((310,91,80),(168,117,64,192,-43,-2,6))
            if name.startswith('_C'):
                stroke((334,412,70),(313,244,258,17,382,-98,65),
                       (519,-225,607,44,455,49,50),(390,52,355,16,327,-11,35))
            else:stroke((332,420,75),(246,-72,448,-207,552,59,8))
    elif name in ('_G.fina','_Aa.fina','_Aa.isol','_G3.fina'):
        if name=='_G.fina':shin(39)
        if name=='_G3.fina':tooth(39)
        if name=='_Aa.isol':offset=59
        join(0,advance-offset-264);curl(advance-offset-277)
    elif name in ('_S.medi','_S.init','_S.fina','_Sh.medi','_Sh.init','_Sh.fina'):
        if name.endswith('.init'):
            stroke((13,483,6),(104,270,280,452,288,716,70));offset=100
        else:stroke((97,41,9),(-11,171,-47,480,194,716,73));join(0,43)
        if name.endswith('.fina'):
            stroke((181,716,64),(265,582,258,308,365,129,110))
            stroke((360,108,67),(375,295,483,557,679,680,9))
        else:
            stroke((188,716,64),(300,546,205,196,433,34,11))
            join(251)
        if name.startswith('_Sh'):dot(169,902);dot(358,902)
    elif name in ('_T.init','_T.medi','_T.fina'):
        if name=='_T.init':offset=46
        stroke((72,390,48),(-12,529,49,781,205,750,111),
              (399,711,355,237,413,39,6))
        if name=='_T.fina':join(0,654);endhook(645)
        else:join(45 if offset else 0)
    elif name in ('_D.medi','_D.init','_D.fina'):
        if name=='_D.init':offset=60
        join(0,646 if name=='_D.fina' else None)
        stroke((36,424,66),(42,142,301,-291,418,-25,87),
                (514,193,227,258,139,77,45))
        if name=='_D.fina':endhook(633)
    else:return None
    glyph=pen.glyph()
    glyph.flags[0] |= 0x40
    return glyph
