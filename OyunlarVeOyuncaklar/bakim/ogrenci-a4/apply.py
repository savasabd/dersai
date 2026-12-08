from pathlib import Path
import sys,json,re
from pypdf import PdfReader,PdfWriter
sys.path.insert(0,str(Path(__file__).parent))
from student_sheet import build_student_sheet
D=Path('OyunlarVeOyuncaklar');bundle=D/'ogrenci_tum_formlar_A4.pdf';old=PdfReader(bundle);rest=list(old.pages)[1:];count=len(old.pages)
coverage=build_student_sheet(D);sheet=PdfReader(D/'ogrenci_not_A4.pdf');assert len(sheet.pages)==1 and len(coverage)==25
writer=PdfWriter();writer.add_page(sheet.pages[0])
for p in rest:writer.add_page(p)
with bundle.open('wb') as f:writer.write(f)
assert len(PdfReader(bundle).pages)==count
(D/'ogrenci_A4_kapsam.json').write_text(json.dumps({'toys':15,'games':10,'pages':1,'items':coverage},ensure_ascii=False,indent=2),encoding='utf-8')
for p in list(D.glob('*.html'))+list(D.glob('*.js')):
 s=p.read_text(encoding='utf-8');n=re.sub(r'(ogrenci_(?:not|tum_formlar)_A4\.pdf)(?:\?[a-zA-Z0-9._=&%-]*)?',r'\1?v=tam-kapsam-20261208',s)
 if p.suffix=='.html':n=re.sub(r'lesson_data\.js(?:\?[a-zA-Z0-9._=&%-]*)?','lesson_data.js?v=tam-kapsam-20261208',n)
 if n!=s:p.write_text(n,encoding='utf-8')
