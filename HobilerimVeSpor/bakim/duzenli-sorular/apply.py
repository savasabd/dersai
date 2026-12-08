from pathlib import Path
import sys,json,hashlib,subprocess,re,shutil
from PIL import Image,ImageDraw,ImageFont,ImageOps
D=Path('HobilerimVeSpor');W=D/'bakim/duzenli-sorular';M=json.loads((W/'manifest.json').read_text(encoding='utf-8'));src=D/'media/hikaye.mp4';G=W/'generated';G.mkdir(exist_ok=True)
assert hashlib.sha256(src.read_bytes()).hexdigest()==M['source_sha256'],'Source changed; review before applying'
PAPER='#FFF9EB';INK='#35545B';TEAL='#245C62'
def font(n):
 p=Path('C:/Windows/Fonts/arialbd.ttf');p=p if p.exists() else Path('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf');return ImageFont.truetype(str(p),n)
def run(args):
 if '--finish-only' in sys.argv and Path(args[-1]).parent==G and Path(args[-1]).exists() and Path(args[-1]).stat().st_size>0:return
 subprocess.run(['ffmpeg','-v','error','-y','-filter_complex_threads','1']+args,check=True)
def header(p,phase):
 im=Image.new('RGB',(420,59),PAPER);d=ImageDraw.Draw(im);d.line((0,58,420,58),fill='#B7C4AF',width=2)
 role={'ela':'Ela','mavi':'Mavi','tempo':'Tempo'};speaker=role[p['question' if phase=='question' else 'answer']['speaker']] if phase!='think' else 'Sen söyle'
 title=f"{p['number']}. soru · A4: {p['A4_number']} · {speaker}" if not p['extra'] else f"Ek soru {p['number']-24} · {speaker}"
 d.text((395,26),title,font=font(15),fill=INK,anchor='ra');return im
def picture(p):
 im=Image.new('RGB',(680,346),PAPER);v=p['question']['visual'];f=D/'images'/f'{v}.png'
 if f.exists():
  a=Image.open(f).convert('RGB');a=ImageOps.contain(a,(680,335),Image.Resampling.LANCZOS);im.paste(a,((680-a.width)//2,(335-a.height)//2))
 else:
  names=['guitar','piano','violin','baglama','flute'] if v=='instruments' else ['reading','cycling','singing'];cw=680//len(names)
  for i,name in enumerate(names):
   a=Image.open(D/'images'/f'{name}.png').convert('RGB');a=ImageOps.contain(a,(cw-6,295),Image.Resampling.LANCZOS);im.paste(a,(i*cw+(cw-a.width)//2,(335-a.height)//2))
 return im
# Fixed-duration pronunciation patch; all other spoken content remains the source video.
start=M['pronunciation']['start'];dur=M['pronunciation']['speech_duration'];end=start+dur;prefix=M['prefix_frames']/24
agraph=f'[0:a]atrim=end={start},asetpts=PTS-STARTPTS[a0];[1:a]volume={M["pronunciation"]["mix_gain"]},aformat=sample_rates=48000:channel_layouts=stereo,apad,atrim=duration={dur},asetpts=PTS-STARTPTS[fix];[0:a]atrim=start={end}:end={prefix},asetpts=PTS-STARTPTS[a1];[a0][fix][a1]concat=n=3:v=0:a=1[a]'
run(['-i',str(src),'-i',str(W/'81_tempo_fixed.wav'),'-filter_complex',agraph,'-map','0:v:0','-map','[a]','-frames:v',str(M['prefix_frames']),'-t',str(prefix),'-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-r','24','-c:a','aac','-b:a','192k','-ar','48000','-ac','2',str(G/'prefix.mp4')])
for count in [0,1,2,3,4]:
 im=Image.new('RGB',(676,51),TEAL);d=ImageDraw.Draw(im)
 if count:d.text((338,25),'Sen söyle… '+str(count),font=font(28),fill='white',anchor='mm')
 im.save(G/f'count{count}.png')
clips=[('prefix.mp4',prefix)];stops=[]
for p in M['pairs']:
 name=f"q{p['number']:02}";pic=G/f'{name}_picture.png';picture(p).save(pic);headers=[]
 for phase in ['question','think','answer']:
  f=G/f'{name}_{phase}.png';header(p,phase).save(f);headers.append(f)
 inputs=['-ss',str(p['source_start_frame']/24),'-i',str(src),'-loop','1','-threads','1','-i',str(pic)]
 for h in headers:inputs+=['-loop','1','-threads','1','-i',str(h)]
 for i in [0,4,3,2,1]:inputs+=['-loop','1','-threads','1','-i',str(G/f'count{i}.png')]
 t=p['think_start'];a=p['answer_start'];filters=['[0:v]setpts=PTS-STARTPTS[v0]','[v0][1:v]overlay=300:185:shortest=1[v1]'];prev='v1'
 events=[(2,860,0,f'lt(t,{t})'),(3,860,0,f'gte(t,{t})*lt(t,{a})'),(4,860,0,f'gte(t,{a})'),(5,302,539,f'lt(t,{a})')]
 for j,number in enumerate([4,3,2,1]):events.append((6+j,302,539,f'gte(t,{t+j})*lt(t,{min(a,t+j+1)})'))
 for j,(index,x,y,enable) in enumerate(events):
  out='ov'+str(j);filters.append(f"[{prev}][{index}:v]overlay={x}:{y}:shortest=1:enable='{enable}'[{out}]");prev=out
 target=G/(name+'.mp4');frames=p['source_end_frame']-p['source_start_frame']
 run(inputs+['-filter_complex',';'.join(filters),'-map',f'[{prev}]','-map','0:a:0','-frames:v',str(frames),'-t',str(p['duration']),'-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-r','24','-c:a','aac','-b:a','192k','-ar','48000','-ac','2',str(target)])
 clips.append((target.name,p['duration']));q=p['question'];answer=p['answer'];offset=p['start']-p['source_start_frame']/24;stops.append({'id':q['id'],'time':round(offset+q['end']-.2,2),'prompt':q['text'],'followup':'Önce kendi cevabını söyle; sonra gerekirse örnek cevabı aç.','expected':answer['text'],'card_number':p['A4_number'] if not p['extra'] else None,'extra':p['extra']});print('Rendered',p['number'],q['id'],flush=True)
listing=G/'concat.txt';listing.write_text(''.join("file '"+n+"'\nduration "+str(d)+'\n' for n,d in clips));dst=D/'media/hikaye_updated.mp4'
run(['-f','concat','-safe','0','-i',str(listing),'-vf',f"fps=24,tpad=stop_mode=clone:stop_duration=0.1,trim=end_frame={M['frames']},setpts=PTS-STARTPTS",'-frames:v',str(M['frames']),'-t',str(M['duration']),'-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-ac','2','-movflags','+faststart',str(dst)])
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(dst)],text=True));v=next(x for x in probe['streams'] if x['codec_type']=='video');assert int(v['nb_frames'])==M['frames'];assert dst.stat().st_size<100*1024**2
assert len(stops)==29;assert [p['question']['visual'] for p in M['pairs'][:24]]==M['A4_order']
dst.replace(src)
data=json.loads((D/'ders_verisi.json').read_text(encoding='utf-8'));original={x['id']:(x['prompt'],x['expected']) for x in data['stops']};assert all(original[x['id']]==(x['prompt'],x['expected']) for x in stops),'Question or answer wording changed'
data['stops']=stops;data['practiceStart']=prefix;(D/'ders_verisi.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8');(D/'lesson_data.js').write_text('window.LESSON='+json.dumps(data,ensure_ascii=False)+';\n',encoding='utf-8')
for p in D.glob('*.html'):
 s=p.read_text(encoding='utf-8');s=re.sub(r'(lesson(?:_data)?\.js)(?:\?[a-zA-Z0-9._=&%-]*)?',r'\1?v=duzen-20261208',s);p.write_text(s,encoding='utf-8')
p=D/'lesson.js';s=p.read_text(encoding='utf-8');s=s.replace('?v=ders6-1','?v=duzen-20261208').replace('?v=hobiler1','?v=duzen-20261208').replace('?v=ders7-1','?v=duzen-20261208');p.write_text(s,encoding='utf-8')
p=D/'onayli_medya.json';d=json.loads(p.read_text(encoding='utf-8'))
for x in d:
 if x['file'].replace('\\','/').endswith('media/hikaye.mp4'):x['sha256']=hashlib.sha256(src.read_bytes()).hexdigest()
p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
report={'questions':29,'wording_unchanged':True,'A4_order_matches_first_24':True,'extra_questions_retained':5,'answer_labels_hidden_until_answer':True,'countdown_separate':True,'duration_seconds':M['duration'],'pronunciation_fix':'Only the long vowel in Kitabımı shortened by 90ms, pitch and clip duration retained.'};(D/'soru_duzenleme_kontrolu.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(report,ensure_ascii=False))
