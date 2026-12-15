"""Bookmarked carousel proof. Each spread opens with a named bookmark."""
from io import BytesIO
from PIL import Image
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import ImageReader
from catalogue import rows,ROOT
from pathlib import Path
import re

out=ROOT/'campaigns'/'out'
path=out/'hovr.type-carousels.pdf'
def book():
    pdf=Canvas(str(path),pagesize=(540,675),pageCompression=1)
    pdf.setAuthor('hovr.type')
    pdf.setTitle('Catalogue / Carousel proofs')
    for r in rows:
        folder=out/(r['id'][-3:]+'-'+r['slug'])
        for slide in range(1,6):
            if slide==1:
                pdf.bookmarkPage(r['slug'])
                pdf.addOutlineEntry(r['id']+'    '+r['name'],r['slug'])
            with Image.open(folder/f'{slide:02}.png') as im:
                blob=BytesIO()
                im.save(blob,format='JPEG',quality=91,subsampling=0)
                blob.seek(0)
                pdf.drawImage(ImageReader(blob),0,0,540,675)
            pdf.showPage()
    pdf.save()
    for file,num in [(path,len(rows)*5),(out/'hovr.type-posters.pdf',len(rows))]:
        data=file.read_bytes()
        assert len(re.findall(rb'/Type\s*/Page\b',data))==num and data.rstrip().endswith(b'%%EOF')
        print(file.name,num,'pages')

if __name__=='__main__':book()
