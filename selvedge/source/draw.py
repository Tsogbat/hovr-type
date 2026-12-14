"""Original cubic outlines for Hovr Selvedge. Coordinates are in a 1000-unit em."""
from math import hypot
import pathops
from fontTools.svgLib.path import parse_path

CAP = 694
XH = 473
ASC = 733
DESC = -194
glyphs = {}
bearings = {}


def path(commands):
    shape = pathops.Path()
    parse_path(commands, shape.getPen())
    shape.fillType = pathops.FillType.EVEN_ODD
    return pathops.simplify(shape)


def unite(*parts):
    shape = parts[0]
    for part in parts[1:]:
        shape = pathops.op(shape, part, pathops.PathOp.UNION)
    return shape


def cut(shape, mask):
    return pathops.op(shape, mask, pathops.PathOp.DIFFERENCE)


def poly(*points):
    return path('M' + ' L'.join(f'{x} {y}' for x, y in points) + ' Z')


def rect(x, y, right, top):
    return poly((x,y), (right,y), (right,top), (x,top))


def place(shape, x=0, y=0, sx=1, sy=1):
    return shape.transform(sx, 0, 0, sy, x, y)


def mirror(shape, width):
    return place(shape, width, sx=-1)


def rule(x1,y1,x2,y2,thickness):
    length = hypot(x2-x1, y2-y1)
    dx, dy = -(y2-y1)*thickness/(2*length), (x2-x1)*thickness/(2*length)
    return poly((x1+dx,y1+dy),(x2+dx,y2+dy),(x2-dx,y2-dy),(x1-dx,y1-dy))


def put(chars, shape, left=18, right=None):
    if right is None:
        right = left
    for char in chars:
        glyphs[char] = shape
        bearings[char] = (left, right)
    return shape


def foot(x, w, y=0, flare=40):
    # A long concave fillet carries the stem into a low, cut-off toe.
    return place(path(f'M{-flare} 0 V9 Q-3 21 0 49 H{w} Q{w+3} 19 {w+flare} 9 V0 Z'), x, y)


def head(x, w, y=CAP, flare=40):
    return place(foot(0,w,flare=flare), x,y,sy=-1)


def stem(x, w, h=CAP, bottom=0, top_serif=True, base=True):
    parts = [rect(x,bottom,x+w,h)]
    if base:
        parts.append(foot(x,w,bottom))
    if top_serif:
        parts.append(head(x,w,h))
    return unite(*parts)


def flag(x=0, w=91, top=ASC, bottom=0, base=True):
    # Asymmetric ascender flag. Its inside edge flows back into the stem.
    parts = [place(path(f'M0 0 V{top-bottom-73} Q-1 {top-bottom-44} -36 {top-bottom-45} V{top-bottom-35} L{w} {top-bottom} V0 Z'),x,bottom)]
    if base:
        parts.append(foot(x,w,bottom,35))
    return unite(*parts)


def oval(w,h,weight,thin,stress=0.10):
    # Stress is drawn into the counter. The exterior has a shorter top-right shoulder.
    x, y = w/2, h/2
    outer = path(f'M{x+8} {h} C{w*.84} {h} {w} {h*.77} {w} {h*.512} C{w} {h*.205} {w*.783} 0 {x-8} 0 C{w*.17} 0 0 {h*.214} 0 {h*.481} C0 {h*.784} {w*.216} {h} {x+8} {h} Z')
    shift = w*stress
    inner = path(f'M{x-shift*.35} {h-thin} C{w*.65} {h-thin} {w-weight} {h*.762} {w-weight} {h*.448} C{w-weight} {h*.169} {w*.682} {thin} {x+shift*.30} {thin} C{w*.346} {thin} {weight} {h*.237} {weight} {h*.548} C{weight} {h*.814} {w*.326} {h-thin} {x-shift*.35} {h-thin} Z')
    return cut(outer,inner)


def sharpdot(x,y,rx=51,ry=51):
    return place(path(f'M0 {ry} C{rx*.60} {ry} {rx} {ry*.60} {rx} 1 Q{rx} {-ry*.52} 6 {-ry} C{-rx*.56} {-ry} {-rx} {-ry*.58} {-rx} 0 Q{-rx} {ry*.55} 0 {ry} Z'),x,y)


# Roman capitals
O = put('O', place(oval(618,714,107,25),y=-10),29)
put('Q', unite(O,path('M261 148 C340 160 382 101 430 51 C480 -3 536 -70 638 -46 L642 -57 C586 -120 492 -137 425 -80 C379 -41 351 44 319 92 Q293 133 257 134 Z')),29,7)
put('H', unite(stem(0,99),stem(408,99),rect(70,332,437,358)),13)
put('I',stem(0,98),20)
put('L',unite(stem(0,99,base=False),foot(0,99),path('M60 0 H431 L451 192 H439 C393 73 337 25 232 25 H60 Z')),13,18)
top_arm=path('M56 694 H433 L442 528 H430 C393 622 353 669 243 669 H56 Z')
middle_arm=path('M58 345 H207 Q285 345 303 433 H314 V237 H303 Q284 320 207 320 H58 Z')
bottom_arm=path('M63 0 H452 L468 177 H456 C412 75 371 25 252 25 H63 Z')
put('E',unite(stem(0,99),top_arm,middle_arm,bottom_arm),13,18)
put('F',unite(stem(0,99),top_arm,middle_arm),13,12)
put('T',unite(stem(219,100,top_serif=False),path('M-15 694 H557 L565 502 H553 C511 608 478 664 366 669 H175 C75 669 37 615 -9 502 H-21 Z')),9)
put('J',unite(stem(212,99,bottom=211,base=False),path('M311 235 V206 C311 72 234 -10 112 -10 C31 -10 -7 25 -21 87 L65 134 L75 127 C73 62 82 15 132 15 C197 15 212 92 212 200 V235 Z')),15,13)
A=unite(poly((3,0),(258,698),(283,698),(552,0),(442,0),(230,571),(30,0)),rect(110,219,403,245),foot(4,23,flare=37),foot(437,109,flare=36))
put('A',A,4)
V=unite(poly((0,CAP),(111,CAP),(313,127),(511,CAP),(540,CAP),(292,-8),(268,-8)),head(0,110,flare=32),head(510,30,flare=39))
put('V',V,5)
def double_v(height,heavy,span):
    # The first upstroke terminates inside the central diagonal.
    x=span
    contour=poly((0,height),(heavy,height),(.288*x,.185*height),(.455*x,.839*height),
                 (.399*x,height),(.399*x+heavy,height),(.687*x,.185*height),
                 (.925*x,height),(.968*x,height),(.676*x,-8),(.646*x,-8),
                 (.476*x,.778*height),(.275*x,-8),(.244*x,-8))
    return unite(contour,head(0,heavy,height,26),head(.399*x,heavy,height,24),
                 head(.925*x,.043*x,height,29))
put('W',double_v(CAP,98,852),5)
put('Y',unite(poly((0,CAP),(116,CAP),(311,365),(509,CAP),(542,CAP),(326,332),(326,0),(225,0),(225,307)),head(0,112,flare=34),head(509,30,flare=38),foot(225,101)),5)
put('X',unite(poly((4,CAP),(120,CAP),(542,0),(425,0)),poly((3,0),(35,0),(521,CAP),(486,CAP)),head(4,116,flare=33),head(487,33,flare=34),foot(423,117,flare=32),foot(4,29,flare=34)),5)
put('N',unite(stem(5,29,top_serif=False),stem(462,29,base=False),poly((-21,CAP),(96,CAP),(489,142),(489,-7),(464,-7),(-4,647)),head(1,80,flare=30)),14)
put('M',unite(stem(5,29,top_serif=False),stem(538,97,top_serif=False),poly((-20,CAP),(109,CAP),(330,160),(547,CAP),(602,CAP),(318,-1),(292,-1),(12,648)),head(0,93,flare=29),head(538,97)),13)
put('Z',path('M15 694 H508 V675 L128 25 H258 C374 25 427 75 489 199 H501 L482 0 H-3 V19 L381 669 H246 C143 669 81 627 21 506 H8 Z'),13)
D_bowl=path('M55 694 H211 C452 694 570 556 570 356 C570 140 429 0 204 0 H55 V25 H192 C373 25 454 154 454 356 C454 561 370 669 197 669 H55 Z')
put('D',unite(stem(0,99),D_bowl),13,27)
upper_bowl=path('M57 694 H227 C404 694 493 631 493 517 C493 411 400 334 221 330 H60 V355 H205 C319 355 385 409 385 520 C385 618 327 669 214 669 H57 Z')
put('P',unite(stem(0,99),upper_bowl),13,18)
put('R',unite(stem(0,99),upper_bowl,path('M177 351 C286 368 341 337 388 248 L485 68 Q514 20 557 10 V0 H427 C402 4 387 25 373 52 L282 242 Q245 326 175 328 Z')),13,4)
put('B',unite(stem(0,99),upper_bowl,path('M58 352 H227 C419 352 525 297 525 180 C525 59 409 0 233 0 H59 V25 H218 C343 25 414 77 414 179 C414 283 348 327 219 327 H58 Z')),13,22)
C=path('M534 651 L550 688 H562 L567 470 H552 C517 592 444 678 327 678 C192 678 111 545 111 359 C111 154 193 22 345 22 C456 22 518 85 559 170 L579 157 C526 42 442 -10 313 -10 C124 -10 0 129 0 342 C0 552 139 704 325 704 C419 704 481 668 534 651 Z')
put('C',C,29,18)
put('G',unite(cut(C,rect(474,-20,620,205)),path('M313 -10 C423 -10 486 3 554 41 V218 Q554 259 605 267 V278 H389 V267 Q457 258 457 216 V60 Q420 18 338 17 Z')),29,13)
S=path('M445 654 L461 685 H473 L479 500 H465 C427 614 360 678 257 678 C174 678 111 631 111 560 C111 473 194 435 295 393 C417 341 505 282 505 173 C505 63 406 -11 267 -11 C176 -11 113 15 59 43 L35 -1 H23 L11 210 H25 C74 84 159 16 267 16 C352 16 421 61 421 137 C421 215 357 254 236 308 C130 355 31 406 31 526 C31 628 123 705 258 705 C337 705 399 677 445 654 Z')
put('S',S,24)
put('U',unite(stem(0,101,bottom=224,base=False),stem(448,32,bottom=227,base=False),path('M0 250 H101 V220 C101 83 169 25 269 25 C384 25 448 96 448 226 V250 H480 V224 C480 68 399 -11 246 -11 C87 -11 0 66 0 224 Z')),13)
put('K',unite(stem(0,98),poly((82,311),(438,CAP),(476,CAP),(255,457),(529,0),(410,0),(183,378),(82,273)),head(434,39,flare=46),foot(406,120,flare=32)),13,5)

# Lowercase. The bowls dip below the baseline and rise above the x-height.
o=put('o',place(oval(451,492,91,24),y=-9),23)
shoulder=path('M68 323 C107 423 179 484 269 484 C361 484 399 422 399 314 V0 H307 V302 C307 395 284 439 232 439 C167 439 107 372 78 292 Z')
n=put('n',unite(flag(0,91,XH),shoulder,foot(307,92,flare=32)),15)
put('h',unite(flag(),shoulder,foot(307,92,flare=32)),15)
put('m',unite(flag(0,91,XH),place(shoulder,sx=.91),place(shoulder,278,sx=.91),foot(279,84,flare=30),foot(557,84,flare=30)),15)
u_curve=path('M0 319 H92 V164 C92 75 115 36 172 36 C227 36 284 96 310 164 L321 147 C288 53 222 -10 139 -10 C44 -10 0 43 0 151 Z')
u_exit=path('M307 147 H398 V64 Q398 34 433 32 V21 L311 -4 L307 1 Z')
put('u',unite(u_curve,u_exit,flag(0,92,XH,bottom=230,base=False),flag(307,91,XH,bottom=112,base=False)),17,13)
put('i',unite(flag(0,90,XH),sharpdot(44,625,53,52)),17)
put('l',flag(),16)
put('j',unite(flag(0,91,XH,bottom=-34,base=False),sharpdot(46,625,53,52),path('M0 3 H91 V-30 C91 -141 34 -205 -56 -205 C-85 -205 -112 -195 -126 -177 L-88 -117 L-78 -119 Q-75 -178 -48 -178 C-13 -178 0 -125 0 -37 Z')),8,19)
r=put('r',unite(flag(0,91,XH),path('M71 310 C108 415 165 485 232 485 C257 485 275 479 291 465 L259 367 L250 365 Q222 409 195 410 C148 410 106 349 82 279 Z')),15,7)
f=put('f',unite(stem(26,91,368,top_serif=False),path('M26 349 V490 C26 635 97 743 215 743 Q277 743 313 708 L277 620 L265 620 C253 678 237 717 206 717 C151 717 117 630 117 502 V349 Z'),rect(-27,435,238,465)),10,4)
t=put('t',unite(path('M-30 448 C32 482 75 534 107 604 H119 V467 H255 V437 H119 V147 C119 70 138 40 179 40 Q219 40 255 83 L269 69 C235 19 189 -10 131 -10 C60 -10 28 41 28 126 V437 H-30 Z')),10,12)
x=put('x',unite(poly((5,XH),(109,XH),(414,0),(309,0)),poly((1,0),(34,0),(388,XH),(358,XH)),head(5,104,XH,27),head(357,29,XH,30),foot(307,105,flare=26),foot(0,31,flare=29)),5)
v=put('v',unite(poly((0,XH),(97,XH),(230,113),(368,XH),(397,XH),(211,-8),(191,-8)),head(0,97,XH,30),head(367,30,XH,33)),4)
put('w',double_v(XH,84,646),4)
put('y',unite(v,path('M191 5 L216 10 C167 -119 122 -205 35 -205 Q-4 -205 -32 -185 L-7 -102 L4 -101 Q31 -153 68 -153 C113 -153 152 -91 191 5 Z')),5)
put('z',path('M10 473 H365 V457 L107 25 H199 C276 25 324 64 359 150 H370 L358 0 H-1 V16 L259 448 H184 C109 448 57 409 18 331 H7 Z'),15)
put('k',unite(flag(),poly((79,200),(335,XH),(373,XH),(213,306),(416,0),(310,0),(148,244),(79,168)),head(332,37,XH,33),foot(307,108,flare=28)),15,5)

bowl=path('M65 337 C111 429 177 484 261 484 C366 484 443 400 443 253 C443 99 344 -10 218 -10 C161 -10 121 9 80 35 L47 6 L32 8 V333 Z M84 309 V110 C108 47 148 17 205 17 C300 17 347 114 347 246 C347 365 302 436 236 436 C169 436 118 378 84 309 Z')
b=put('b',unite(flag(0,91,ASC,base=False),bowl),18,22)
put('d',unite(mirror(bowl,438),flag(347,91,ASC)),23,15)
p=put('p',unite(flag(0,91,XH,bottom=DESC),bowl),15,22)
put('q',unite(mirror(bowl,438),stem(347,91,XH,DESC,top_serif=False)),23,15)
c=put('c',path('M390 422 L350 339 L339 340 C326 412 295 458 236 458 C153 458 95 374 95 244 C95 110 162 39 251 39 C313 39 356 69 391 116 L406 103 C364 32 304 -10 217 -10 C87 -10 0 88 0 232 C0 379 98 484 236 484 Q324 484 390 422 Z'),23,15)
e=put('e',path('M91 221 C101 106 158 39 247 39 C309 39 359 71 396 120 L412 108 C365 31 301 -10 214 -10 C84 -10 0 89 0 230 C0 372 92 484 226 484 C345 484 403 403 410 282 Z M91 249 L314 298 C309 390 277 459 216 459 C143 459 91 369 91 249 Z'),23,15)
a=put('a',path('M23 415 C68 458 137 485 211 485 C319 485 378 432 378 327 V106 C378 64 385 45 408 45 Q424 45 438 57 L446 44 Q412 -5 361 -5 C312 -5 290 22 286 76 C241 20 190 -10 133 -10 C55 -10 8 37 8 102 C8 193 91 230 195 257 L285 281 V327 C285 415 256 459 201 459 C144 459 112 415 100 343 L89 340 Z M285 256 L206 232 C136 211 103 176 103 122 C103 72 130 44 171 44 C219 44 257 76 285 112 Z'),18,10)
g=put('g',path('M335 451 C368 486 397 514 441 524 L452 518 L434 437 Q392 450 362 431 C399 394 414 353 414 305 C414 202 329 132 214 132 Q161 132 124 145 C97 127 81 107 84 91 C88 66 128 60 209 60 H245 C370 60 436 33 436 -52 C436 -145 327 -208 186 -208 C74 -208 1 -167 1 -100 C1 -52 38 -21 90 1 C48 13 23 36 23 68 C23 102 50 130 100 157 C49 186 19 237 19 301 C19 408 102 484 216 484 Q282 484 335 451 Z M207 460 C147 460 109 406 109 313 C109 212 149 156 217 156 C285 156 323 208 323 301 C323 397 281 460 207 460 Z M117 -5 C84 -24 62 -49 62 -83 C62 -146 123 -180 210 -180 C307 -180 373 -145 373 -91 C373 -43 335 -25 235 -22 Q161 -21 117 -5 Z'),18,9)
s=put('s',path('M324 447 L340 474 H349 L356 338 H344 C312 410 260 459 191 459 C137 459 100 428 100 386 C100 335 147 312 222 279 C307 241 374 205 374 125 C374 47 306 -10 205 -10 C134 -10 88 13 57 31 L37 1 H26 L13 152 H25 C66 65 122 16 204 16 C265 16 306 48 306 92 C306 140 254 166 180 200 C100 234 32 275 32 353 C32 429 98 484 191 484 Q267 484 324 447 Z'),18)

# Numerals are proportional lining figures. The open four leaves room above the bar.
put('0',place(oval(481,713,94,26),y=-10),22)
put('1',unite(path('M6 557 L186 701 H202 V64 Q202 29 222 23 L271 10 V0 H16 V10 L79 23 Q104 30 104 64 V573 L17 541 Z')),23)
put('2',path('M18 551 C64 650 146 704 249 704 C369 704 442 635 442 533 C442 420 333 329 256 263 L87 113 H309 C368 113 406 140 436 207 H448 L427 0 H9 V24 L191 228 C273 320 337 419 337 515 C337 602 298 651 223 651 C146 651 83 605 39 540 Z'),17)
put('3',path('M22 610 Q104 704 226 704 C343 704 425 648 425 553 C425 473 359 404 267 367 C381 354 448 294 448 199 C448 73 334 -11 190 -11 C112 -11 48 8 8 42 L38 130 L49 130 C82 54 130 18 195 18 C283 18 342 86 342 184 C342 284 285 334 189 334 H139 V359 C244 372 323 440 323 535 C323 606 281 651 211 651 Q118 651 38 593 Z'),18)
put('4',unite(path('M17 213 L322 699 H350 V219 H445 V150 H350 V56 Q351 22 398 10 V0 H192 V10 Q253 20 254 57 V150 H17 Z M49 219 H254 V548 Z')),20)
put('5',path('M67 694 H427 L409 594 H93 L73 414 C113 432 157 441 204 441 C343 441 431 365 431 239 C431 87 318 -11 177 -11 C106 -11 46 9 6 41 L38 133 L49 133 C84 53 127 18 185 18 C273 18 325 97 325 206 C325 329 265 388 172 388 Q114 388 51 363 L36 371 Z'),19)
six=put('6',path('M424 692 C247 668 138 541 107 336 C154 398 210 426 278 426 C386 426 457 343 457 221 C457 83 366 -11 239 -11 C90 -11 2 100 2 268 C2 500 171 683 420 713 Z M104 278 C96 128 144 17 241 17 C312 17 358 87 358 203 C358 309 317 376 245 376 C181 376 128 327 104 278 Z'),19)
put('7',path('M28 694 H471 V672 C322 436 244 254 205 0 H97 C149 224 256 412 402 594 H165 C89 594 53 558 20 474 H8 Z'),14)
put('8',path('M143 354 C58 401 26 459 26 525 C26 630 117 704 244 704 C359 704 445 643 445 551 C445 483 400 431 316 381 C411 333 464 276 464 191 C464 72 364 -11 227 -11 C95 -11 3 60 3 168 C3 247 54 307 143 354 Z M285 397 C346 437 371 487 371 546 C371 624 319 676 245 676 C161 676 111 631 111 565 C111 497 159 453 285 397 Z M173 338 C109 292 86 236 86 173 C86 79 147 17 232 17 C320 17 377 73 377 148 C377 222 327 271 173 338 Z'),18)
put('9',place(six,459,693,sx=-1,sy=-1),19)

# Cyrillic has the full modern Mongolian alphabet and shared Russian letters.
for latin, cyrl in [('A','А'),('B','В'),('C','С'),('E','Е'),('H','Н'),('K','К'),
                    ('M','М'),('O','О'),('P','Р'),('T','Т'),('X','Х'),('Y','Ү'),
                    ('a','а'),('c','с'),('e','е'),('o','о'),('p','р'),('x','х'),('y','у')]:
    put(cyrl,glyphs[latin],*bearings[latin])

put('Ө',unite(O,rect(77,332,545,361)),29)
put('ө',unite(o,rect(72,221,380,247)),23)
put('П',unite(stem(0,99),stem(401,99),rect(70,667,433,CAP)),13)
put('Г',unite(stem(0,99),top_arm),13,12)
put('Б',unite(stem(0,99),top_arm,path('M61 393 H224 C405 393 501 330 501 201 C501 68 392 0 224 0 H60 V26 H209 C325 26 392 89 392 202 C392 311 334 367 211 367 H61 Z')),13,19)
def diagonal_en(height,w,thick):
    return unite(stem(0,thick,height),stem(w,thick,height),poly((68,50),(87,15),(w+32,height-55),(w+12,height-28)))
put('И',diagonal_en(CAP,400,97),13)
put('Л',unite(stem(409,99),rect(209,667,448,CAP),path('M235 681 C199 559 180 372 163 244 C144 91 114 -7 27 -7 Q-7 -7 -25 12 L-5 107 L6 109 Q29 68 54 70 C98 70 123 151 140 270 C157 392 173 558 206 694 H236 Z')),14)
tail=path('M-7 26 H31 L26 -153 H12 C0 -70 -22 -17 -69 0 V26 Z')
def deck(shape,x1,x2):
    return unite(shape,rect(x1,0,x2,26),place(tail,x2-26),mirror(place(tail,-x1-26),0))
put('Д',deck(unite(stem(398,99,base=False),rect(193,667,439,CAP),path('M237 680 C202 543 188 391 161 241 C139 119 112 58 78 14 H33 C85 76 110 146 134 254 C159 385 174 556 205 694 H237 Z')),0,529),14)
arm_zh=unite(poly((74,290),(397,CAP),(434,CAP),(251,470),(497,0),(381,0),(180,383),(74,249)),head(399,37,flare=33),foot(378,117,flare=29))
put('Ж',unite(stem(0,96),arm_zh,mirror(arm_zh,96)),6)
put('З',place(glyphs['3'],sx=1.035),21)
put('У',unite(poly((0,CAP),(114,CAP),(318,280),(491,CAP),(522,CAP),(282,130),(254,121)),head(0,114,flare=33),head(491,30,flare=36),path('M267 168 L296 164 C256 70 213 -10 115 -10 Q61 -10 25 18 L55 108 L65 109 Q92 54 135 54 C192 54 228 95 267 168 Z')),6)
def sha(count,height,width,stroke,descender=False):
    pieces=[stem(i*width,stroke,height,base=False) for i in range(count)]
    edge=(count-1)*width+stroke
    pieces += [rect(-35,0,edge+34,25),foot(0,stroke),foot(edge-stroke,stroke)]
    if descender:
        pieces.append(place(tail,edge+9))
    return unite(*pieces)
put('Ц',sha(2,CAP,382,98,True),13)
put('Ш',sha(3,CAP,295,96),13)
put('Щ',sha(3,CAP,295,96,True),13)
put('Ч',unite(stem(0,98,bottom=461,base=False),stem(381,98),path('M0 482 H98 V449 C98 352 136 308 221 308 Q302 308 398 357 V327 Q292 265 189 265 C68 265 0 327 0 448 Z')),13)
put('Ь',unite(stem(0,98),path('M59 397 H206 C384 397 483 333 483 206 C483 72 375 0 211 0 H59 V27 H194 C310 27 373 91 373 205 C373 313 314 370 194 370 H59 Z')),13,21)
put('Ъ',unite(glyphs['Ь'],path('M-183 694 H57 V668 H-4 C-78 668 -128 609 -172 522 H-183 Z')),10,21)
put('Ы',unite(glyphs['Ь'],stem(523,99)),13)
put('Э',unite(mirror(C,566),path('M86 336 Q169 392 270 355 Q369 315 482 347 V320 Q369 280 258 321 Q167 359 93 319 Z')),18,27)
put('Ю',unite(stem(0,98),place(O,212,sx=.91),rect(70,330,260,358)),13,27)
put('Я',mirror(glyphs['R'],530),5,13)
phi=unite(place(oval(650,507,97,26),y=90),stem(279,92,728,bottom=-47))
put('Ф',phi,20)

# Lowercase upright Cyrillic uses its own proportions and stroke weight.
def low_cap(ch,target,sx=.80):
    put(target,place(glyphs[ch],sx=sx,sy=XH/CAP),*bearings[ch])
for big,small,hscale in [('В','в',.77),('Г','г',.76),('Д','д',.79),('Ж','ж',.77),('З','з',.80),
                         ('К','к',.78),('Л','л',.79),('М','м',.78),('Н','н',.80),('П','п',.80),
                         ('Т','т',.78),('Ц','ц',.80),('Ч','ч',.82),('Ш','ш',.79),('Щ','щ',.79),
                         ('Ъ','ъ',.80),('Ы','ы',.80),('Ь','ь',.80),('Э','э',.76),('Ю','ю',.77),('Я','я',.79)]:
    low_cap(big,small,hscale)
put('и',diagonal_en(XH,288,79),13)
put('ү',unite(poly((0,XH),(97,XH),(241,167),(370,XH),(401,XH),(250,123),(250,DESC),(164,DESC),(164,119)),head(0,97,XH,27),head(370,30,XH,29),foot(164,86,DESC,31)),6)
put('ф',unite(place(oval(515,470,75,23),y=0),flag(223,75,ASC,DESC)),17)
put('б',unite(o,path('M0 204 C-9 470 63 621 253 662 C318 677 354 691 383 730 L394 723 C380 630 348 593 256 571 C145 545 72 515 39 373 L23 206 Z')),23)
def marks_twin(x,y,rx=38):
    return unite(sharpdot(x-82,y,rx,rx),sharpdot(x+82,y,rx,rx))
def breve(x,y,sx=1):
    return place(path('M-126 70 L-107 76 Q-64 27 -3 27 Q65 27 108 76 L127 70 Q92 -12 0 -12 Q-93 -12 -126 70 Z'),x,y,sx=sx)
for cy,base,accent in [('Ё','Е',marks_twin(220,794)),('ё','е',marks_twin(207,602,34)),
                        ('Й','И',breve(238,747)),('й','и',breve(177,532,.87))]:
    put(cy,unite(glyphs[base],accent),*bearings[base])

# Punctuation and useful shop, size and price symbols.
dot=sharpdot(0,48,48,48)
comma=path('M-39 -106 C-2 -72 16 -38 14 -3 C-22 -4 -48 15 -48 47 C-48 79 -25 99 4 99 C39 99 59 72 59 33 C59 -26 24 -78 -29 -116 Z')
put('.',dot,30); put(',',comma,21)
put(':',unite(dot,place(dot,y=320)),31); put(';',unite(comma,place(dot,y=320)),22)
put('!',unite(sharpdot(53,50,50,50),path('M10 702 H103 L69 179 H43 Z')),24)
put('?',unite(sharpdot(182,49,50,49),path('M10 622 Q85 704 211 704 C326 704 403 634 403 536 C403 445 349 393 270 332 C216 290 197 249 196 178 H166 C161 269 183 326 233 384 C281 439 304 482 304 548 C304 628 263 678 201 678 C136 678 101 629 87 543 L75 541 Z')),22)
put('-‐‑',rect(0,212,241,252),22)
put('–',rect(0,217,422,249),25); put('—',rect(0,217,800,249),28)
put('_',rect(0,-137,482,-104),7)
put('/⁄',rule(0,-100,302,737,34),11)
put('\\',mirror(glyphs['/'],301),11)
put('|',rect(0,-147,33,758),43)
quote=place(comma,y=609,sx=.9,sy=.9)
put('’',quote,18); put('‘',place(quote,0,1190,sx=-1,sy=-1),18)
put("'",poly((0,703),(71,703),(48,486),(16,486)),22)
put('"',unite(glyphs["'"],place(glyphs["'"],126)),22)
for ch,qch in [('“','‘'),('”','’')]:
    put(ch,unite(glyphs[qch],place(glyphs[qch],123)),18)
put('…',unite(dot,place(dot,156),place(dot,312)),28)
paren=path('M223 749 C113 638 81 480 81 296 C81 94 119 -61 221 -179 L206 -191 C66 -81 3 97 3 293 C3 477 68 649 209 762 Z')
put('(',paren,21,8); put(')',mirror(paren,223),8,21)
bracket=unite(rect(0,-164,61,730),rect(0,701,168,730),rect(0,-164,168,-135))
put('[',bracket,28,10); put(']',mirror(bracket,168),10,28)
brace=path('M223 735 C151 727 140 687 142 610 L148 449 C150 362 125 310 58 291 C128 268 151 215 148 129 L142 -38 C140 -110 151 -146 223 -154 V-174 C104 -177 61 -132 65 -29 L73 137 C77 221 60 271 0 279 V302 C60 309 77 357 73 441 L65 607 C61 713 107 753 223 754 Z')
put('{',brace,22,10); put('}',mirror(brace,223),10,22)
put('+',unite(rect(0,251,434,285),rect(200,66,234,471)),30)
put('−',rect(0,251,434,285),30)
put('=',unite(rect(0,322,434,356),rect(0,166,434,200)),29)
angle=poly((0,281),(334,463),(334,422),(59,272),(334,124),(334,83),(0,265))
put('<',angle,26); put('>',mirror(angle,334),26)
chev=poly((0,229),(134,369),(148,358),(72,229),(148,100),(134,89))
put('‹',chev,16); put('›',mirror(chev,148),16)
put('«',unite(chev,place(chev,144)),16); put('»',mirror(glyphs['«'],292),16)
put('·',sharpdot(0,245,31,31),35)
put('•',sharpdot(0,245,70,70),32)
put('×',unite(rule(0,94,341,436,36),rule(0,436,341,94,36)),32)
put('÷',unite(glyphs['−'],sharpdot(217,421,38,38),sharpdot(217,117,38,38)),30)
star=poly((0,53),(-19,164),(22,164),(9,50),(109,111),(129,77),(20,39),(117,-20),(95,-51),(6,24),(18,-91),(-20,-91),(-6,24),(-94,-51),(-116,-19),(-19,39),(-127,79),(-107,111))
put('*',place(star,y=522),18)
put('^',poly((0,389),(180,695),(212,695),(395,389),(354,389),(193,645),(42,389)),21)
put('~',path('M0 234 C58 326 111 341 195 296 C274 254 318 260 371 317 L384 303 C330 213 271 195 190 239 C112 283 67 280 12 222 Z'),20)
put('`',poly((0,696),(74,696),(159,535),(139,535)),22)
put('#',unite(rule(91,0,198,695,36),rule(260,0,368,695,36),rect(32,429,429,472),rect(0,209,397,250)),21)
put('$',unite(place(S,0,55,sx=.80,sy=.82),rect(201,-46,227,750)),24)
put('₮',unite(glyphs['T'],rule(105,169,429,324,31),rule(105,276,429,431,31)),10)
ring=oval(188,227,45,19)
put('%',unite(place(ring,0,465),place(ring,323,0),rule(56,0,454,694,32)),19)
put('&',path('M508 0 C473 10 430 39 388 76 C326 20 266 -11 185 -11 C70 -11 1 64 1 156 C1 261 74 324 155 373 C112 435 84 492 84 551 C84 638 158 704 252 704 C351 704 407 649 407 573 C407 491 333 427 245 375 C298 302 356 229 423 159 C465 217 489 274 490 312 Q490 349 441 360 V371 H615 V360 Q563 350 534 296 Q488 201 442 140 C502 77 541 49 613 51 L617 40 Q583 -7 508 0 Z M226 400 C289 447 332 506 332 578 C332 636 305 676 256 676 C208 676 175 638 175 578 C175 527 194 463 226 400 Z M173 348 C117 304 90 253 90 191 C90 101 146 45 228 45 C286 45 331 66 368 97 Q244 243 173 348 Z'),22,10)
put('@',path('M585 119 C520 32 431 -11 322 -11 C134 -11 2 118 2 307 C2 530 160 694 368 694 C564 694 697 563 697 375 C697 240 615 147 524 147 C481 147 451 169 442 204 C406 165 367 147 322 147 C247 147 200 200 200 283 C200 412 284 512 382 512 C429 512 456 492 472 466 L484 502 H548 L499 279 C486 216 491 182 531 182 C604 182 662 272 662 375 C662 540 545 661 371 661 C187 661 46 509 46 307 C46 140 157 24 325 24 Q475 24 559 139 Z M454 368 C470 436 451 478 404 478 C337 478 278 385 278 282 C278 222 299 190 338 190 C393 190 437 261 454 368 Z'),20)
put('°',place(oval(200,200,36,27),y=502),23)

# Precomposed Latin accents use the advance and sidebearings of their base.
import unicodedata
acute=poly((-60,0),(-37,0),(91,111),(27,111))
circumflex=poly((-110,0),(-87,0),(0,60),(86,0),(109,0),(18,109),(-17,109))
tilde=path('M-113 37 Q-71 117 -8 86 Q58 47 100 93 L113 80 Q71 -3 6 29 Q-59 69 -100 24 Z')
diaeresis=unite(sharpdot(-68,47,33,33),sharpdot(68,47,33,33))
cedilla=path('M-4 10 H26 L6 -33 C57 -29 82 -55 82 -91 C82 -140 17 -162 -60 -151 L-61 -132 C-12 -136 24 -121 24 -95 Q24 -66 -24 -69 L-30 -61 Z')
accents={'\u0301':acute,'\u0300':mirror(acute,0),'\u0302':circumflex,'\u0303':tilde,
         '\u0308':diaeresis,'\u030a':place(oval(109,108,24,19),-55),
         '\u030c':place(circumflex,y=109,sy=-1),'\u0327':cedilla}
base_for={}
for char in 'ÀÁÂÃÄÅÇÈÉÊËÌÍÎÏÑÒÓÔÕÖÙÚÛÜÝŸŠŽàáâãäåçèéêëìíîïñòóôõöùúûüýÿšž':
    base,mark=unicodedata.normalize('NFD',char)
    form = flag(0,90,XH) if base=='i' else glyphs[base]
    x0,_,x1,_=form.bounds
    cx=(x0+x1)/2
    y=-1 if mark=='\u0327' else (733 if char.isupper() else 529)
    put(char,unite(form,place(accents[mark],cx,y)),*bearings[base])
    base_for[char]=base
put('Ø',unite(O,rule(43,-35,578,731,31)),29)
put('ø',unite(o,rule(24,-27,429,511,25)),23)
put('ß',unite(flag(0,90,362),path('M0 298 V498 C0 646 79 741 202 741 C301 741 375 681 375 596 C375 539 339 495 295 453 C264 423 251 403 251 374 C251 328 295 295 340 258 C401 209 430 165 430 117 C430 36 363 -10 282 -10 Q203 -10 158 29 L186 98 L197 100 Q230 18 282 18 C322 18 347 46 347 82 C347 124 307 157 263 194 C208 241 172 279 172 339 C172 393 204 428 237 468 C272 510 290 547 290 596 C290 666 257 716 205 716 C130 716 90 628 90 508 V298 Z')),16,20)
lig_base=unite(stem(26,91,368,top_serif=False),rect(-27,435,280,465))
fi_arch=path('M26 349 V487 C26 630 95 743 212 743 C273 743 321 715 351 668 L316 603 L304 604 C281 674 246 717 204 717 C149 717 117 626 117 500 V349 Z')
fi_stem=unite(foot(253,90,flare=35),poly((253,0),(343,0),(343,476),(253,454)))
put('ﬁ',unite(lig_base,fi_arch,fi_stem,sharpdot(292,615,43,41)),10,17)
fl_arch=path('M26 349 V482 C26 641 102 739 224 739 Q272 739 302 718 L343 733 V0 H253 V658 C253 692 235 713 206 713 C150 713 117 632 117 501 V349 Z')
put('ﬂ',unite(lig_base,fl_arch,foot(253,90,flare=35)),10,16)

# The first f dips below the following ascender and shares its crossbar.
ff_prefix = unite(stem(26,91,365,top_serif=False),
                  path('M26 340 V454 C26 613 86 699 184 699 C235 699 268 670 278 628 L257 598 L246 601 C229 654 211 674 182 674 C138 674 117 588 117 474 V340 Z'),
                  rect(-27,435,286,465))
for char, following in [('ﬀ', f), ('ﬃ', glyphs['ﬁ']), ('ﬄ', glyphs['ﬂ'])]:
    put(char, unite(ff_prefix, place(following,236)), 10, 4 if char=='ﬀ' else 17)
