"""Weight construction and alternate forms for Dense Display's caption cuts."""
import pathops
from fontTools.pens.recordingPen import RecordingPen, replayRecording


# Flat entries, broad turns and short exits carry through to the cursive forms.
ITALIC = {
    "a": """M0 140V419Q0 577 90 577Q131 577 156 532L161 570H244V96
        Q244 71 267 70V0H213Q173 0 158 41Q130 -8 82 -8Q0 -8 0 140Z
        M90 148Q90 80 121 80Q155 80 155 152V417Q155 490 125 490Q90 490 90 424Z""",
    "f": """M-18 -116V-37Q38 -36 38 39V486H0V570H38V612Q38 758 146 758
        H200V671H166Q130 671 130 619V570H197V486H130V43Q130 -116 -2 -116Z""",
    "l": """M0 754H92V116Q92 79 129 79H140V0H92Q0 0 0 106Z""",
    "t": """M36 681H128V570H194V486H128V127Q128 80 161 80H198V0H143
        Q36 0 36 127V486H0V570H36Z""",
    "г": """M0 420Q0 579 116 579Q233 579 233 459Q233 381 169 314
        L112 243Q83 208 83 154Q83 75 121 75Q150 75 151 135H238Q237 -8 119 -8
        Q0 -8 0 133Q0 218 69 298L126 369Q150 398 150 440Q150 495 121 495
        Q87 495 87 420Z""",
}


def remap_y(path, function):
    recording = RecordingPen()
    path.draw(recording)
    output = pathops.Path()
    operations = ((op, tuple((x, function(y)) for x, y in points))
                  for op, points in recording.value)
    replayRecording(operations, output.getPen())
    return output


# (start, end, lift already accumulated, lift across this interval)
HEIGHT_BANDS = ((100, 240, 0, 58), (456, 515, 58, 61.6), (600, 648, 119.6, 28.4))


def caption_y(y):
    # Place the lowercase at 80.8% of the capitals on the caption grid.
    if y < 0:
        y *= .80
    elif y <= 570:
        y *= 598 / 570
    elif y < 740:
        y = 598 + (y - 570) * (740 - 598) / (740 - 570)

    # Add length along the stem runs. The constant-offset bands preserve
    # the baseline, crossbars, cap shoulders, dots and accent thickness.
    if y < -15:
        return y + .22 * (y + 15)
    for start, end, offset, growth in HEIGHT_BANDS:
        if y < end:
            return y + offset + growth * max(0, y-start) / (end-start)
    return y + 148


def separate_components(path):
    contours = list(pathops.simplify(path, clockwise=False).contours)
    exteriors = [c for c in contours if not c.clockwise]
    for hole in (c for c in contours if c.clockwise):
        point = next(iter(hole.points))
        outer = min((c for c in exteriors if c.contains(point)), key=lambda c: c.area)
        outer.addPath(hole)
    return exteriors


def change_weight(drawing, factor, strength=1):
    # A broad horizontal pen changes the pillars more than the shoulders.
    # Recover each component's alignment zones independently so an accent
    # never changes the body beneath it. Punctuation keeps a visible dot.
    delta = (21 - 59 * factor) * strength
    if not drawing.verbs or abs(delta) < .5:
        return drawing
    result = pathops.Path()
    for part in separate_components(drawing):
        x0, y0, x1, y1 = part.bounds
        thin_mark = min(x1-x0, y1-y0) < 105 and y1-y0 < 220
        stroke = delta * (.63 if thin_mark else 1)
        edge = part.transform(1, 0, 0, 1.45)
        edge.stroke(abs(stroke), pathops.LineCap.BUTT_CAP, pathops.LineJoin.MITER_JOIN, 2)
        edge.convertConicsToQuads(.2)
        edge = edge.transform(1, 0, 0, 1/1.45)
        operation = pathops.PathOp.UNION if stroke > 0 else pathops.PathOp.DIFFERENCE
        weighted = pathops.op(part, edge, operation)
        if not weighted.verbs:
            raise ValueError("Weight adjustment erased a component")
        a,b,c,d = weighted.bounds
        # Single uprights and dots may become wider. Sidewalls on a multi-
        # stem letter also move into its counter, preserving close spacing.
        restore_x = .68 if x1-x0 > 145 else .16
        sx = 1 + restore_x * ((x1-x0)/(c-a)-1)
        restore_y = .28 if thin_mark else 1
        sy = 1 + restore_y * ((y1-y0)/(d-b)-1)
        weighted = weighted.transform(sx,0,0,sy,(x0+x1-sx*(a+c))/2,(y0+y1-sy*(b+d))/2)
        result.addPath(weighted)
    return pathops.simplify(result)
