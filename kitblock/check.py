"""Check desktop and web metadata, substitutions, apertures and counters."""
from make import Kitblock, HERE, WEIGHTS, VERSION
from fontTools.ttLib import TTFont
from verify import reports,shape
from shapely.geometry import Polygon

reports(['Kitblock'])
for weight,style in WEIGHTS.items():
    path=HERE/'fonts'/('Kitblock-'+style+'.ttf')
    plain=shape(path,'Kitblock','')
    gloss=shape(path,'Kitblock','ss01')
    flash=shape(path,'Kitblock','ss01,swsh')
    assert [g['g'] for g in plain]!=[g['g'] for g in gloss]
    assert [i for i,(a,b) in enumerate(zip(gloss,flash)) if a!=b]==[7]
    for file in (path,path.with_suffix('.woff2')):
        with TTFont(file) as font:
            assert font['name'].getDebugName(5)=='Version '+VERSION
            assert abs(font['head'].fontRevision-float(VERSION))<.00001
            assert len(font.getGlyphOrder())==837
            assert {r.FeatureTag for r in font['GSUB'].table.FeatureList.FeatureRecord}=={
                'ccmp','dlig','frac','liga','pnum','ss01','subs','sups','swsh'}
    face=Kitblock(weight)
    face.alphabet()
    for char in 'ABDOPQRabdegopqАБВОДӨФЪЫЬЮЯавбдеоөфъыьюя0689æÆŒœÞþð':
        glyph=face.letter[char][0]
        holes=[Polygon(h).area for body in getattr(glyph,'geoms',[glyph]) for h in body.interiors]
        assert len(holes)>=(2 if char in 'BВв8ӨөФф' else 1),(char,style,holes)
        assert max(holes)>1000,(char,style,holes)
    for char in 'yу':
        assert face.letter[char][0].geom_type=='Polygon'
print('All display alternates, swash positions, joins and required counters passed.')
