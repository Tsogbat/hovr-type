"""Selvedge Italic master. Curves below are drawn before applying the writing angle."""
from math import radians, tan
import unicodedata
import pathops
from draw import glyphs as roman, bearings as roman_bearings
from draw import path, poly, place, unite, cut, rect, rule, mirror, accents, base_for

ANGLE = 14
SHEAR = tan(radians(ANGLE))
WIDTH = .93
XH = 454
ASC = 751
CAP = 694
DESC = -202

forms = {}
bearings = dict(roman_bearings)


def fine_outline(original):
    edge = pathops.Path()
    original.draw(edge.getPen())
    edge.stroke(4, pathops.LineCap.BUTT_CAP, pathops.LineJoin.ROUND_JOIN, 4)
    edge.convertConicsToQuads(.15)
    return cut(original, edge)


for letter, outline in roman.items():
    forms[letter] = fine_outline(outline)


def put(chars, form, left=17, right=None):
    for ch in chars:
        forms[ch] = form
        bearings[ch] = left, left if right is None else right
    return form


def entry(x, top, w=74):
    # At the left of the stem a fine upstroke gives the nib somewhere to land.
    return place(path(f'M-59 {top-48} Q-20 {top-35} {w-4} {top+3} L{w} {top-4} V{top-111} H0 V{top-67} Q0 {top-37} -57 {top-58} Z'),x)


def stem(x, top, bottom=0, w=74):
    return unite(rect(x,bottom,x+w,top-70),entry(x,top,w))


def toe(x, w=74):
    return place(path(f'M-29 0 V6 Q-1 13 0 41 H{w} Q{w+1} 11 {w+32} 7 V0 Z'),x)


def rising_exit(x=0):
    return place(path('M0 150 H74 V87 C74 57 80 43 96 43 C113 43 134 63 153 85 L162 77 C133 30 99 -7 61 -7 C20 -7 0 17 0 71 Z'),x)


def shoulder(x=0, end=302):
    return place(path(f'M57 296 C100 392 164 465 247 465 C311 465 {end+74} 423 {end+74} 334 V116 H{end} V323 C{end} 380 286 411 246 411 C182 411 115 337 72 252 Z'),x)


def oval(w,h,thick,thin):
    # The widest part of the counter sits slightly above the optical centre.
    mid=w/2
    outer=path(f'M{mid+3} {h} C{w*.817} {h} {w} {h*.787} {w} {h*.51} C{w} {h*.219} {w*.785} 0 {mid-4} 0 C{w*.177} 0 0 {h*.204} 0 {h*.49} C0 {h*.779} {w*.217} {h} {mid+3} {h} Z')
    inside=path(f'M{mid-6} {h-thin} C{w*.65} {h-thin} {w-thick} {h*.80} {w-thick} {h*.469} C{w-thick} {h*.149} {w*.642} {thin} {mid+6} {thin} C{w*.34} {thin} {thick} {h*.218} {thick} {h*.536} C{thick} {h*.822} {w*.364} {h-thin} {mid-6} {h-thin} Z')
    return cut(outer, inside)


def pearl(x,y,rx,ry):
    return place(path(f'M0 {ry} C{rx*.62} {ry} {rx} {ry*.58} {rx} 0 C{rx} {-ry*.57} {rx*.55} {-ry} 0 {-ry} C{-rx*.55} {-ry} {-rx} {-ry*.57} {-rx} 0 C{-rx} {ry*.58} {-rx*.62} {ry} 0 {ry} Z'),x,y)


o=put('oо',place(oval(408,473,78,15),y=-9),21)
O=put('OО',place(oval(596,715,91,17),y=-10),26)
put('ө',unite(o,rect(55,215,348,232)),21)
put('Ө',unite(O,rect(74,334,530,352)),26)
put('0',place(oval(460,715,85,18),y=-10),22)
put('Q',unite(O,path('M231 107 C315 150 357 83 425 7 C491 -65 589 -104 721 -33 L728 -45 C617 -141 494 -154 407 -73 C335 -5 321 113 234 96 Z')),26,10)

h=put('h',unite(stem(0,ASC),toe(0),shoulder(),rising_exit(302)),10,6)
n=put('nп',unite(stem(0,XH),toe(0),shoulder(),rising_exit(302)),11,6)
half=place(shoulder(),sx=.79)
m=put('mт',unite(stem(0,XH),toe(0),half,rect(239,0,297,144),toe(239,58),
                 place(half,239),place(rising_exit(),477,sx=.8)),11,7)
l=put('l',unite(stem(0,ASC,110),rising_exit()),12,7)
i_stem=unite(stem(0,XH,110),rising_exit())
put('i',unite(i_stem,pearl(34,614,41,42)),12,7)
put('j',unite(stem(0,XH,-22),pearl(34,614,41,42),path('M0 5 H74 V-27 C74 -128 20 -207 -63 -207 C-109 -207 -136 -187 -137 -160 C-138 -138 -123 -122 -101 -122 C-76 -122 -68 -139 -65 -155 Q-63 -186 -44 -186 C-10 -186 0 -121 0 -32 Z')),5,10)

bowl=path('M326 406 C308 443 276 465 223 465 C91 465 0 331 0 171 C0 59 52 -10 135 -10 C213 -10 276 65 312 148 L324 178 L324 222 C286 114 226 44 159 44 C111 44 82 91 82 178 C82 317 142 444 226 444 C276 444 304 406 314 355 Z')
a=put('aа',unite(bowl,poly((306,62),(306,424),(369,463),(377,460),(380,61)),rising_exit(306)),20,7)
d=put('d',unite(bowl,stem(306,ASC,105),rising_exit(306)),20,7)
put('q',unite(bowl,poly((306,DESC),(306,418),(377,463),(380,460),(380,DESC)),toe(306).transform(1,0,0,1,0,DESC)),20,13)
forward_bowl=path('M54 280 C103 402 170 465 244 465 C338 465 395 389 395 273 C395 124 299 -10 182 -10 C121 -10 86 14 66 51 L75 101 C93 47 130 12 175 12 C259 12 312 139 312 274 C312 365 281 411 228 411 C168 411 108 339 66 231 Z')
put('b',unite(stem(0,ASC,32),path('M0 77 H73 L73 32 L8 -6 L0 -2 Z'),forward_bowl),12,19)
put('pр',unite(stem(0,XH,DESC),place(toe(0),y=DESC),forward_bowl),12,19)
u_curve=path('M0 314 H74 V135 C74 82 88 47 130 47 C190 47 256 110 299 207 L310 187 C270 83 198 -9 114 -9 C37 -9 0 38 0 116 Z')
u=put('uи',unite(stem(0,XH,200),u_curve,stem(295,XH,112),rising_exit(295)),12,6)
c=put('cс',path('M325 384 C303 384 287 400 287 423 C285 441 266 449 244 449 C135 449 80 312 80 199 C80 98 119 42 193 42 C255 42 302 76 343 129 L354 120 C310 43 244 -10 166 -10 C61 -10 0 66 0 188 C0 342 103 465 239 465 C316 465 363 433 363 405 Q363 382 325 384 Z'),20,10)
e=put('eе',path('M78 200 C81 98 124 42 197 42 C252 42 305 79 343 131 L356 122 C308 43 243 -10 165 -10 C60 -10 0 70 0 184 C0 332 107 465 247 465 C315 465 355 432 355 385 C355 304 230 242 78 200 Z M78 219 C212 261 286 319 286 391 C286 429 272 448 243 448 C164 448 92 333 78 219 Z'),20,10)
s=put('s',path('M284 349 C274 411 242 448 184 448 C127 448 91 411 91 368 C91 318 136 293 195 261 C267 222 322 180 322 115 C322 38 253 -10 160 -10 C103 -10 65 8 31 37 L10 3 H2 L3 150 H13 C33 72 83 7 157 7 C216 7 259 39 259 86 C259 131 220 159 157 194 C88 233 30 268 30 341 C30 413 97 465 184 465 C233 465 265 449 282 440 L302 464 H310 L297 349 Z'),17,11)
# The f descends into a fine hook. The cross-stroke narrows as it leaves the stem.
f_lower=path('M15 339 H90 V97 C90 -51 56 -206 -56 -206 C-100 -206 -124 -187 -124 -162 C-124 -143 -110 -130 -92 -131 C-72 -132 -64 -145 -62 -163 C-61 -177 -54 -186 -42 -186 C7 -186 15 -68 15 51 Z')
f_arch=path('M15 299 V464 C15 624 86 759 208 759 C259 759 295 736 295 703 C295 681 278 664 255 664 C233 664 222 678 218 698 Q212 739 193 739 C125 739 90 611 90 467 V299 Z')
cross=poly((-48,421),(213,443),(215,453),(-47,446))
f=put('f',unite(f_lower,f_arch,cross),4,-16)
t=put('t',unite(path('M-32 434 C21 460 60 507 91 565 H104 V449 L225 457 V444 L104 429 V124 C104 73 118 48 149 48 C174 48 198 67 222 99 L233 90 C198 29 153 -9 105 -9 C51 -9 29 28 29 89 V422 L-32 417 Z')),9,6)
r_head=path('M54 247 C96 383 162 466 224 466 C262 466 281 445 281 422 C281 395 261 378 238 378 C217 378 209 389 201 400 Q192 412 182 411 C147 411 106 348 68 220 Z')
r_base=stem(0,XH,96)
r=put('r',unite(r_base,r_head,rising_exit()),10,4)
v=put('v',path('M-42 409 C-13 440 15 464 50 464 C96 464 120 434 124 379 L144 95 C145 71 148 49 154 31 C235 84 335 226 335 323 C335 359 323 376 298 382 C273 388 261 399 261 420 C261 445 280 464 305 464 C341 464 359 431 359 380 C359 248 231 59 142 -10 H81 L52 364 C49 407 40 423 24 423 Q4 423 -34 399 Z'),5,11)
w_left=place(v,sx=.88)
put('w',unite(cut(w_left,rect(228,310,360,489)),place(v,242,sx=.88)),5,11)
put('yу',unite(u_curve,stem(0,XH,199),stem(295,XH,4),path('M295 66 H369 V4 C369 -112 299 -213 173 -213 C101 -213 52 -176 51 -131 C50 -100 66 -82 89 -82 C114 -82 127 -100 125 -123 C123 -141 115 -148 113 -161 C111 -183 137 -195 170 -195 C251 -195 295 -97 295 23 Z')),10,8)
g=put('gд',unite(bowl,poly((306,0),(306,415),(370,464),(380,465),(380,0)),path('M306 38 H380 V6 C380 -121 296 -213 171 -213 C97 -213 47 -181 47 -138 C47 -113 64 -95 88 -95 C111 -95 125 -113 125 -130 C125 -149 111 -154 111 -169 C111 -184 136 -195 166 -195 C255 -195 306 -105 306 14 Z')),20,10)
put('k',unite(stem(0,ASC),toe(0),path('M62 205 C168 237 267 308 267 378 C267 399 255 409 245 419 C229 440 243 464 272 464 C296 464 313 445 313 420 C313 351 246 287 167 243 C200 222 224 188 247 137 C278 70 293 46 317 46 Q344 47 371 84 L380 76 C348 19 311 -7 274 -7 C234 -7 213 20 188 81 L154 164 Q138 201 115 213 L65 190 Z')),12,8)
# Narrow, unbracketed serifs on the capitals worn most prominently in the name.
def cap_stem(x,w):
    return unite(rect(x,0,x+w,CAP),rect(x-47,0,x+w+46,10),rect(x-47,CAP-10,x+w+46,CAP))
put('HН',unite(cap_stem(0,82),cap_stem(379,82),rect(62,318,400,336)),13)
put('I',cap_stem(0,80),17)
put('R',unite(cap_stem(0,82),path('M54 694 H208 C373 694 464 632 464 526 C464 426 389 351 249 338 C319 320 345 278 371 210 L411 111 C440 41 467 8 537 25 L539 15 C450 -26 384 -14 346 62 L283 206 C245 291 219 328 157 328 H65 V346 H185 C306 346 370 415 370 526 C370 632 314 676 210 676 H54 Z')),13,3)
put('S',place(s,sx=1.47,sy=704/465),19)
for ch in 'xz':
    put(ch,place(forms[ch],sy=XH/473),*bearings[ch])
put('х',forms['x'],*bearings['x'])
for cy,lat in [('К','K'),('С','C'),('Е','E'),('А','A'),('В','B'),('М','M'),('Р','P'),('Т','T'),('Х','X'),('Ү','Y')]:
    put(cy,forms[lat],*bearings[lat])
put('Я',mirror(forms['R'],525),4,13)
# Match the x-height of the Cyrillic letters whose skeletons descend from capitals.
for ch in 'вгжзклмнцчшщъыьэюя':
    put(ch,place(forms[ch],sy=XH/473),*bearings[ch])
put('б',unite(o,path('M2 170 C-4 448 94 585 251 647 C312 670 365 687 395 743 L405 737 C392 641 352 608 264 570 C131 513 65 473 31 320 L19 170 Z')),21)
put('ф',unite(place(oval(508,473,68,16),y=-9),stem(224,ASC,DESC,w=68),place(toe(224,68),y=DESC)),17)
put('ү',place(forms['ү'],sy=XH/473),*bearings['ү'])
put('ё',unite(e,pearl(134,576,30,31),pearl(257,576,30,31)),*bearings['е'])
breve=path('M-108 68 L-95 75 Q-45 24 3 28 Q65 28 96 76 L107 68 Q76 -7 0 -7 Q-74 -7 -108 68 Z')
put('й',unite(u,place(breve,179,529)),*bearings['и'])
put('Ø',unite(O,rule(38,-30,557,728,25)),26)
put('ø',unite(o,rule(20,-25,385,489,22)),21)
for ch,base in base_for.items():
    mark=unicodedata.normalize('NFD',ch)[1]
    form=i_stem if base=='i' else forms[base]
    x0,_,x1,_=form.bounds
    y=-1 if mark=='\u0327' else (730 if ch.isupper() else 510)
    put(ch,unite(form,place(accents[mark],(x0+x1)/2,y,sx=.9,sy=.93)),*bearings[base])

# The ligatures have continuous arches reaching the second stem.
fi_upper=path('M15 299 V467 C15 632 91 759 216 759 C270 759 306 725 319 678 Q327 651 302 641 C279 634 259 648 252 670 C241 709 230 739 202 739 C130 739 90 606 90 466 V299 Z')
put('ﬁ',unite(f_lower,fi_upper,place(i_stem,265),poly((-48,421),(291,444),(291,459),(-47,446))),6,6)
fl_upper=path('M15 298 V467 C15 639 93 758 216 758 C251 758 274 744 287 726 L339 752 V107 H265 V660 C265 710 246 738 211 738 C129 738 90 609 90 467 V298 Z')
put('ﬂ',unite(f_lower,fl_upper,place(rising_exit(),265),poly((-48,421),(291,444),(291,459),(-47,446))),6,6)

# In a pair, the first arch is shorter, with a continuous rising cross-stroke.
ff_prefix = unite(f_lower,
                  path('M15 297 V448 C15 580 67 689 158 689 C209 689 247 659 258 617 L245 598 L235 597 C214 645 194 666 165 666 C118 666 90 574 90 455 V297 Z'),
                  poly((-48,421),(259,441),(261,456),(-47,446)))
for char, following in [('ﬀ', f), ('ﬃ', forms['ﬁ']), ('ﬄ', forms['ﬂ'])]:
    put(char, unite(ff_prefix, place(following,231)), 6, -16 if char=='ﬀ' else 6)
