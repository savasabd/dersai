from pathlib import Path
import json
from io import BytesIO
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from reportlab.lib.colors import HexColor

def build_student_sheet(D):
 D=Path(D);data=json.loads((D/'ders_verisi.json').read_text(encoding='utf-8'));cards=data['cards'];assert len(cards)==25 and len({a['id'] for a in cards})==25
 for n,f in [('Student','arial.ttf'),('StudentB','arialbd.ttf')]:pdfmetrics.registerFont(TTFont(n,str(Path('C:/Windows/Fonts/'+f) if Path('C:/Windows/Fonts/'+f).exists() else Path('/usr/share/fonts/truetype/dejavu/'+('DejaVuSans-Bold.ttf' if n=='StudentB' else 'DejaVuSans.ttf')))))
 W,H=A4;M=32;CW=W-2*M;cell=CW/5;ink=HexColor('#243b4a');line=HexColor('#aebbb3')
 def picture(path):
  im=Image.open(path).convert('RGB');im.thumbnail((900,400),Image.Resampling.LANCZOS);b=BytesIO();im.save(b,format='JPEG',quality=86,optimize=True);b.seek(0);return ImageReader(b)
 c=canvas.Canvas(str(D/'ogrenci_not_A4.pdf'),pagesize=A4);c.setTitle('Oyunlar ve Oyuncaklar - 25 görsel çalışma sayfası')
 def text(s,x,y,size=10,bold=False):c.setFillColor(ink);c.setFont('StudentB' if bold else 'Student',size);c.drawString(x,y,s)
 text('Oyunlar ve Oyuncaklar',M,H-36,17,True)
 text('Adım / Prénom: ........................................   Tarih / Date: ................',M,H-56,9)
 text('Resimlere bak, adlarını altlarına yaz. / Observe et écris les noms.',M,H-75,9)
 coverage=[]
 for category,title,sy,top in [('Oyuncak','Oyuncaklar / Les jouets',H-99,H-113),('Oyun','Oyunlar / Les jeux',450,434)]:
  group=[a for a in cards if a['category']==category];text(title,M,sy,10,True)
  for i,a in enumerate(group):
   x=M+i%5*cell;y=top-i//5*88
   c.setStrokeColor(HexColor('#e5e9e3'));c.setLineWidth(.4);c.roundRect(x+2,y-85,cell-4,85,3,stroke=1,fill=0)
   c.drawImage(picture(D/a['image']),x+5,y-59,width=cell-10,height=57,preserveAspectRatio=True,anchor='c',mask='auto')
   text(str(len(coverage)+1)+'.',x+6,y-70,7.5)
   c.setStrokeColor(line);c.setLineWidth(.4);c.line(x+20,y-72,x+cell-7,y-72);c.line(x+7,y-82,x+cell-7,y-82)
   coverage.append({'id':a['id'],'tr':a['tr'],'image':a['image']})
 text('En sevdiğim oyuncak:',M,244,10,True);c.line(M+120,241,W-M,241)
 text('En sevdiğim oyun:',M,222,10,True);c.line(M+105,219,W-M,219)
 text('Videodaki sahneyi boya. Kahramanlar hazır renkli.',M,200,9)
 c.drawImage(picture(D/'images/defter_sahnesi.png'),M,42,width=CW,height=146,preserveAspectRatio=True,anchor='c',mask='auto')
 text('Oyunlar ve Oyuncaklar - Öğrenci çalışma formu',M,20,7.5)
 c.showPage();c.save()
 return coverage

