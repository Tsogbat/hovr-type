"""Text drawings for the second cut. Dimensions are in a 600 × 1000 unit cell.

Paths contain line endpoints and (control x/y, endpoint x/y) quadratics.
The pen normalizes winding after reflections and before italic transforms.
"""
from fontTools.misc.transform import Transform
from fontTools.pens.areaPen import AreaPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen

DRAWINGS = set("abcdefghiklmnopqrstuCO") | {
    "one", "two", "seven", "zero", "uni04E8", "uni04E9", "period", "colon", "bracketleft", "bracketright"
}


def emit(pen, points, hole=False):
    path = RecordingPen()
    path.moveTo(points[0])
    for point in points[1:]:
        if len(point) == 2:
            path.lineTo(point)
        else:
            path.qCurveTo(point[:2], point[2:])
    path.closePath()
    area = AreaPen(None)
    path.replay(area)
    path.replay(pen if (area.value > 0) == hole else ReverseContourPen(pen))


def shoulder(pen, w, name):
    # The entry is low; the crown stays flat briefly, well to the right of centre.
    if name == "u":
        pen = TransformPen(pen, Transform(-1, 0, 0, -1, 600, 550))
    l, r = 94 - .17*w, 506 + .17*w
    b = .85*w
    cap = 730 if name == "h" else 550
    emit(pen, [(l, 0), (l, cap), (l+w, cap), (l+w, 443),
               (247, 557, 352, 557), (376, 557),
               (r, 557, r, 397), (r, 0), (r-w, 0), (r-w, 382),
               (r-w, 557-b, 353, 557-b), (336, 557-b),
               (257, 557-b, l+w, 396-b*.28), (l+w, 0)])


def twin_shoulder(pen, w):
    # Three stems share the cell. Narrow them to keep both counters open at 800.
    w *= .76
    l, m, r = 43 - w*.17, 287 - w*.45, 556 + w*.13
    b = .82*w
    emit(pen, [(l,0),(l,550),(l+w,550),(l+w,458),
               (174,558,226,558),(271,558,m+w*.82,472),
               (395,558,457,558),(r,558,r,423),(r,0),(r-w,0),
               (r-w,406),(r-w,558-b,450-b*.25,558-b),
               (398,558-b,m+w,400-b*.20),(m+w,0),(m,0),
               (m,405),(m,558-b,221-b*.25,558-b),
               (165,558-b,l+w,399-b*.20),(l+w,0)])


def rounds(l, r, low, high):
    """A soft diagonal stress: broad NW and SE curves, tighter NE and SW."""
    wide = (r-l)*.48
    tight = (r-l)*.31
    depth = (high-low)*.43
    short = (high-low)*.26
    return [(l,low+short),(l,high-depth),(l,high,l+wide,high),
            (r-tight,high),(r,high,r,high-short),(r,low+depth),
            (r,low,r-wide,low),(l+tight,low),(l,low,l,low+short)]


def round_letter(pen, w, name):
    cap = name in ("O", "zero", "uni04E8")
    high = 738 if cap else 558
    low = -8
    l = (87 if cap else 77) - .15*w
    r = 600-l
    b = .86*w
    emit(pen, rounds(l, r, low, high))
    inner_l, inner_r = l+w, r-w
    inside = rounds(inner_l, inner_r, low+b, high-b)
    if name in ("uni04E8","uni04E9"):
        mid = (high+low)/2
        # Two separate counters preserve the cross-stroke under every rasterizer.
        top, bottom = high-b, low+b
        upper_edge, lower_edge = mid+b*.47, mid-b*.47
        wide, tight = (inner_r-inner_l)*.48, (inner_r-inner_l)*.31
        long_y = min((top-bottom)*.43, (top-upper_edge)*.94)
        short_y = min((top-bottom)*.26, (top-upper_edge)*.72)
        emit(pen, [(inner_l,upper_edge),(inner_l,top-long_y),
                   (inner_l,top,inner_l+wide,top),(inner_r-tight,top),
                   (inner_r,top,inner_r,top-short_y),(inner_r,upper_edge)], hole=True)
        emit(pen, [(inner_r,lower_edge),(inner_r,bottom+long_y),
                   (inner_r,bottom,inner_r-wide,bottom),(inner_l+tight,bottom),
                   (inner_l,bottom,inner_l,bottom+short_y),(inner_l,lower_edge)], hole=True)
    else:
        emit(pen, inside, hole=True)
    if name == "zero":
        mid = (high+low)/2
        half = 13+w*.17
        reach = 59-w*.17
        emit(pen, [(300-reach-half,mid-116),(300+reach-half,mid+116),
                   (300+reach+half,mid+116),(300-reach+half,mid-116)])


def open_round(pen, w, name):
    # Open tips face into the aperture. On e the bar rises towards its lip.
    cap = name == "C"
    k = 1.32 if cap else 1
    if cap:
        pen = TransformPen(pen, Transform().scale(1,k))
    l, r = 76-.15*w, 523+.10*w
    b = w*.84/k
    if name == "e":
        emit(pen, [(l+w,216),(l+w,-8+b,282,-8+b),(322,-8+b),
                   (406,-8+b,491,70+b*.78),(514,70),(433,-8,320,-8),
                   (274,-8),(l,-8,l,197),(l,303),
                   (l,558,296,558),(331,558),(r,558,r,375),
                   (r,279),(l+w,222+b*.05)])
        emit(pen, [(l+w,222+b*.90),(r-w,279+b*.86),(r-w,max(364,304+.86*b)),
                   (r-w,558-b,324,558-b),(300,558-b),
                   (l+w,558-b,l+w,max(312,247+b))], hole=True)
    else:
        emit(pen, [(r,469),(r-38,469-b*.60),(406,558-b,329,558-b),
                   (297,558-b),(l+w,558-b,l+w,299),(l+w,207),
                   (l+w,-8+b,286,-8+b),(322,-8+b),(405,-8+b,494,136),
                   (r,136-b*.69),(439,-8,320,-8),(278,-8),
                   (l,-8,l,195),(l,299),(l,558,296,558),(339,558),
                   (442,558,r,469)])


def stem_bowl(pen, w, name):
    # A vertical inner wall meets a curved outside. Reflections keep b/d and p/q
    # balanced; descenders extend below the baseline without inverting the bowl.
    if name in ("d","q","g","q.short"):
        pen = TransformPen(ReverseContourPen(pen), Transform(-1,0,0,1,600,0))
    l, r = 91-.16*w, 518+.12*w
    b = .85*w
    top = 730 if name in ("b","d") else 550
    bottom = -184 if name in ("p","q") else 0
    if name == "g":
        # A single-storey g with a long, open descender and a modest ear.
        start = [(l,17),(l,-188,209,-188),(277,-188),
                 (374,-188,461,-129),(435,-129+b*.63),
                 (371,-188+b,284,-188+b),(239,-188+b),
                 (l+w,-188+b,l+w,27),(l+w,76)]
    else:
        start = [(l,bottom),(l+w,bottom),(l+w,76)]
    emit(pen, [*start,(240,-8,332,-8),(r,-8,r,195),(r,321),
               (r,558,354,558),(251,558,l+w,452),(l+w,top),(l,top)])
    emit(pen, [(l+w,155),(231,-8+b,316,-8+b),
               (r-w,-8+b,r-w,201),(r-w,323),(r-w,558-b,335,558-b),
               (256,558-b,l+w,397-b*.21)], hole=True)


def s_shape(pen, w):
    # Broad upper and lower pockets joined by one long diagonal spine.
    b = .84*w
    l, r = 84-.13*w, 510+.12*w
    emit(pen, [(r-7,475),(r-42,475-b*.69),(400,558-b,320,558-b),
               (280,558-b),(l+w,558-b,l+w,414),(l+w,382,max(225,l+w+16),358+b*.20),
               (379,303+b*.27),(r,263+b*.25,r,166),
               (r,-8,321,-8),(273,-8),(154,-8,l-5,81),
               (l+29,81+b*.65),(176,-8+b,279,-8+b),(316,-8+b),
               (r-w,-8+b,r-w,151),(r-w,202,363,226),
               (207,277),(l,311,l,404),(l,558,276,558),
               (323,558),(433,558,r-7,475)])


def a_shape(pen, w, italic):
    if italic:
        # Single-storey companion with the same bowl construction as d.
        stem_bowl(pen, w, "q.short")
        return
    l, r, b = 77-.16*w, 504+.14*w, .84*w
    emit(pen, [(l+12,480),(171,558,312,558),(r,558,r,382),
               (r,0),(r-w,0),(r-w,78),(340,-8,228,-8),
               (l,-8,l,138),(l,230,196,278),(267,306, r-w,319+b*.3),
               (r-w,376),(r-w,558-b,312,558-b),
               (200,558-b,l+42,480-b*.83)])
    emit(pen, [(r-w,320-b*.56),(267,297-b,220,275-b),
               (l+w,max(148,245-b),l+w,140),(l+w,-8+b,235,-8+b),
               (329,-8+b,r-w,149)], hole=True)


def k_shape(pen, w):
    # The lower leg starts just inside the rising arm, leaving a small open crotch.
    l = 98-.14*w
    emit(pen, [(l,0),(l,730),(l+w,730),(l+w,273+w*.21),
               (247,361,453-w*.25,550),(462+w*.54,550),
               (385,405,321+w*.27,324),(537+w*.10,0),(536-w*.96,0),
               (270,277-w*.24),(l+w,206-w*.46),(l+w,0)])


def f_shape(pen, w, italic):
    l, b = 184-.17*w, .85*w
    bottom = -172 if italic else 0
    emit(pen, [(l,bottom),(l,550-b),(74,550-b),(74,550),(l,550),
               (l,584),(l,738,347,738),(405,738),(506,723),
               (499,723-b),(402,738-b),(359,738-b),
               (l+w,738-b,l+w,570),(l+w,550),(477,550),
               (477,550-b),(l+w,550-b),(l+w,bottom)])


def numeral(pen, w, name):
    b = .88*w
    if name == "one":
        l = 305-w*.45
        emit(pen, [(100,0),(100,b),(l,b),(l,730-1.02*b),
                   (130,560-b*.11),(103,560+b*.64),(l+10,730),
                   (l+w,730),(l+w,b),(508,b),(508,0)])
    elif name == "seven":
        emit(pen, [(73,730),(532,730),(532,730-b),(379,423,241+w*.5,0),
                   (234-w*.51,0),(343,385,532-w*1.12,730-b),
                   (73+w*.63,730-b),(73+w*.63,668-b),(73,668-b)])
    else:
        emit(pen, [(72,0),(72,b*.8),(325,317),
                   (439,423,439,507),(439,738-b,307,738-b),
                   (203,738-b,111,575-b*.38),(72,603),
                   (163,738,308,738),(439+w,738,439+w,515),
                   (439+w,403,362+w*.52,319),(72+w*1.33,b),
                   (529,b),(529,0)])


def top_and_tail(pen, w, name):
    b = .86*w
    if name == "r":
        l = 126-.12*w
        emit(pen, [(l,0),(l,550),(l+w,550),(l+w,420),
                   (284,558,410,558),(461,558),(517,550),
                   (511,550-b),(453,558-b),(418,558-b),
                   (321,558-b,l+w,361-b*.25),(l+w,0)])
    elif name == "t":
        l = 188 - w*.17
        emit(pen, [(l,552),(l,676),(l+w,710),(l+w,552),(482,552),
                   (482,552-b),(l+w,552-b),(l+w,154),
                   (l+w,-6+b,334,-6+b),(389,-6+b),(478,22+b),
                   (496,23),(415,-6),(331,-6),(l,-6,l,146),(l,552-b),
                   (72,552-b),(72,552)])
    elif name == "l":
        l = 242 - w*.35
        emit(pen, [(75,730),(l+w,730),(l+w,145),
                   (l+w,b,358,b),(490,b),(490,0),(355,0),
                   (l,0,l,137),(l,730-b),(75,730-b)])
    else:
        # Short asymmetric top flag with a full baseline to distinguish i from l.
        l = 300-w*.45
        emit(pen, [(110,0),(110,b),(l,b),(l,550-b),(135,550-b),
                   (135,550),(l+w,550),(l+w,b),(491,b),(491,0)])
        dot(pen, l+w*.5, 655, 57+.72*w)


def dot(pen, center, low, size):
    l, r = center-size/2, center+size/2
    k = size*.25
    emit(pen, [(l,low),(l,low+size-k),(l,low+size,l+k,low+size),
               (r,low+size),(r,low+k),(r,low,r-k,low)])


def brackets(pen, w, name):
    if name == "bracketright":
        pen = TransformPen(ReverseContourPen(pen), Transform(-1,0,0,1,600,0))
    x, b = 188-w*.10, .83*w
    # Only the spine curves. The flat shelves read clearly in dense nested code.
    emit(pen, [(460,-109),(266,-109),(x,-109,x,-36),(x,753),
               (x,828,266,828),(460,828),(460,828-b),(x+w+22,828-b),
               (x+w,828-b,x+w,806-b),(x+w,-87+b),
               (x+w,-109+b,x+w+22,-109+b),(460,-109+b)])


def draw_text(name, w, italic):
    target = TTGlyphPen(None)
    pen = TransformPen(target, Transform(1,0,.1584,1,-44,0)) if italic else target
    if name == "a":
        a_shape(pen,w,italic)
    elif name == "s":
        s_shape(pen,w)
    elif name == "k":
        k_shape(pen,w)
    elif name == "f":
        f_shape(pen,w,italic)
    elif name in ("one","two","seven"):
        numeral(pen,w,name)
    elif name in ("n","h","u"):
        shoulder(pen,w,name)
    elif name == "m":
        twin_shoulder(pen,w)
    elif name in ("o","O","zero","uni04E8","uni04E9"):
        round_letter(pen,w,name)
    elif name in ("e","c","C"):
        open_round(pen,w,name)
    elif name in ("b","d","p","q","g"):
        stem_bowl(pen,w,name)
    elif name in ("period","colon"):
        size = 60+.82*w
        dot(pen,300,0,size)
        if name == "colon":
            dot(pen,300,550-size,size)
    elif name.startswith("bracket"):
        brackets(pen,w,name)
    else:
        top_and_tail(pen,w,name)
    return target.glyph()
