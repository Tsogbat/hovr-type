"""Bold masters in unslanted design space, including optical corrections."""
import unicodedata

import pathops
from draw import base_for, cut, place, rect, rule, unite


def grow(outline, horizontal, vertical):
    # Work with an elliptical pen so the hairlines gain less than the stems.
    ratio=horizontal/vertical
    expanded=place(outline,sy=ratio)
    edge=pathops.Path()
    expanded.draw(edge.getPen())
    edge.stroke(2*horizontal,pathops.LineCap.BUTT_CAP,pathops.LineJoin.MITER_JOIN,1.25)
    edge.convertConicsToQuads(.16)
    result=unite(outline,place(edge,sy=1/ratio))
    return result


def bold_masters(forms, italic):
    from draw import oval as roman_oval
    from italic import oval as italic_oval

    horizontal,vertical=(27,7) if italic else (28,8)
    masters={}
    for ch,shape in forms.items():
        category=unicodedata.category(ch)
        dx,dy=horizontal,vertical
        if category.startswith(('S','P')):
            dx,dy=15,7
        if ch in '₮$%&':
            dx,dy=20,7
        if ch=='@':
            dx,dy=13,5
        # Preserve y extrema while opening horizontal space for the added ink.
        x_min,y_min,x_max,y_max=shape.bounds
        thick=grow(place(shape,sx=1.07),dx,dy)
        bottom,top=thick.bounds[1],thick.bounds[3]
        height=(y_max-y_min)/(top-bottom)
        masters[ch]=place(thick,y=y_min-bottom*height,sy=height)

    # The detached stem of yery clears the bowl and serifs in both cases.
    for letter,soft_sign,scale in [('Ы','Ь',1),('ы','ь',.75)]:
        bowl=masters[soft_sign]
        stem=place(masters['I'],sx=scale,sy=(bowl.bounds[3]-bowl.bounds[1])/(masters['I'].bounds[3]-masters['I'].bounds[1]))
        stem=place(stem,x=bowl.bounds[2]+25-stem.bounds[0],y=bowl.bounds[1]-stem.bounds[1])
        masters[letter]=unite(bowl,stem)
    for double,single in [('“','‘'),('”','’')]:
        quote=masters[single]
        masters[double]=unite(quote,place(quote,x=quote.bounds[2]-quote.bounds[0]+27))
    # Fill the pinhole where the diagonal leg meets the small italic ya.
    if italic:
        masters['я']=unite(masters['я'],*(c for c in masters['я'].contours if c.area<25))
    oval=italic_oval if italic else roman_oval
    width,lower_width=(678,487) if italic else (707,539)
    cap=place(oval(width,715,154 if italic else 167,34 if italic else 40),y=-10)
    lower=place(oval(lower_width,473 if italic else 492,
                     132 if italic else 149,28 if italic else 37),y=-9)
    for c in 'OО':
        masters[c]=cap
    for c in 'oо':
        masters[c]=lower
    masters['0']=place(oval(559,714,142 if italic else 150,34 if italic else 40),y=-10)
    masters['Ө']=unite(cap,rect(103,326,width-100,363))
    bar=209 if italic else 217
    masters['ө']=unite(lower,rect(103,bar,lower_width-100,bar+32))
    masters['Ø']=unite(cap,rule(47,-33,width-47,729,38))
    masters['ø']=unite(lower,rule(30,-28,lower_width-26,lower.bounds[3]+25,34))

    # Keep the acute and ring aligned to the newly widened bowls.
    for ch,base in base_for.items():
        if base not in 'Oo':
            continue
        reference=forms[base]
        accent=cut(forms[ch],rect(-2000,-350,2000,reference.bounds[3]+2))
        if not len(accent):
            continue
        old_center=(reference.bounds[0]+reference.bounds[2])/2
        new_center=(masters[base].bounds[0]+masters[base].bounds[2])/2
        masters[ch]=unite(masters[base],place(grow(accent,10,5),x=new_center-old_center))
    return masters
