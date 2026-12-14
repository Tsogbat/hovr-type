"""Discretionary symbols, drawn from this family's own outlines."""
from draw import cut, mirror, path, place, poly, rect, rule, unite

SYMBOLS = {
    '<->':'↔', '->':'→', '<-':'←', '<=':'≤', '>=':'≥', '!=':'≠', '+/-':'±',
    '(c)':'©', '(r)':'®', '(tm)':'™', '<3':'♥', '...':'…'
}
FRACTIONS = {'1/2':'½','1/4':'¼','3/4':'¾'}


def fit(shape,height,top=None,x=0):
    left,bottom,right,upper=shape.bounds
    scale=height/(upper-bottom)
    baseline=(height if top is None else top)-upper*scale
    return place(shape,x=x-left*scale,y=baseline,sx=scale,sy=scale)


def circle(diameter):
    r=diameter/2
    k=r*.55228475
    return path(f'M{r} 0 C{r+k} 0 {diameter} {r-k} {diameter} {r} C{diameter} {r+k} {r+k} {diameter} {r} {diameter} C{r-k} {diameter} 0 {r+k} 0 {r} C0 {r-k} {r-k} 0 {r} 0 Z')


def create_symbols(glyphs,bold):
    result={}
    line=37 if bold else 25
    right_end=path('M400 440 C456 378 525 329 616 293 V280 C525 246 456 196 400 135 L388 146 C423 204 455 246 490 273 H310 V301 H490 C453 332 421 376 388 428 Z')
    arrow=unite(rect(0,287-line/2,514,287+line/2),right_end)
    result['→']=arrow
    result['←']=mirror(arrow,616)
    result['↔']=unite(place(right_end,90),mirror(right_end,616),rect(103,287-line/2,601,287+line/2))
    less=poly((34,357),(409,529),(409,529-line),(90,345),(409,202+line),(409,202),(34,332))
    result['≤']=unite(less,rect(34,90,409,90+line))
    result['≥']=mirror(result['≤'],443)
    result['±']=unite(rect(0,270,424,270+line),rect(212-line/2,113,212+line/2,464),rect(0,49,424,49+line))
    result['≠']=unite(rect(0,329,424,329+line),rect(0,173,424,173+line),rule(86,57,335,487,line))
    for code,char in FRACTIONS.items():
        upper=fit(glyphs[code[0]],337,top=695)
        lower=fit(glyphs[code[2]],337)
        top_x=(224-upper.bounds[2])/2
        lower_x=342+(224-lower.bounds[2])/2
        result[char]=unite(place(upper,x=top_x),place(lower,x=lower_x),rule(124,-6,453,701,line))
    radius=660
    rim=36 if bold else 26
    ring=cut(circle(radius),place(circle(radius-2*rim),x=rim,y=rim))
    for letter,char in [('C','©'),('R','®')]:
        letterform=fit(glyphs[letter],345,top=504)
        result[char]=unite(ring,place(letterform,x=(radius-letterform.bounds[2])/2))
    upper_t=fit(glyphs['T'],276,top=704)
    result['™']=unite(upper_t,fit(glyphs['M'],276,top=704,x=upper_t.bounds[2]+16))
    result['♥']=path('M286 15 C244 74 26 232 26 389 C26 466 72 518 146 518 C220 518 267 473 286 420 C308 478 354 518 425 518 C498 518 544 465 544 389 C544 238 336 77 286 15 Z')
    return result
