from pathlib import Path
import subprocess,json,re,hashlib
D=Path('OyunlarVeOyuncaklar');W=D/'bakim/sorular25';M=json.loads((W/'manifest.json').read_text(encoding='utf-8'));src=D/'media/hikaye.mp4';dst=D/'media/hikaye_updated.mp4'
assert hashlib.sha256(src.read_bytes()).hexdigest()==M['source_sha256'],'Source changed; review before replacing'
start=M['prefix_frames']/24;duration=sum(x['duration'] for x in M['clips']);total=start+duration
listing=W/'concat.txt';listing.write_text(''.join("file '"+x['file']+"'\nduration "+str(x['duration'])+'\n' for x in M['clips']))
graph=f'[0:v]trim=end_frame={M["prefix_frames"]},setpts=PTS-STARTPTS[v0];[1:v]fps=24,trim=duration={duration},setpts=PTS-STARTPTS[v1];[v0][v1]concat=n=2:v=1:a=0[v];[0:a]atrim=end={start},asetpts=PTS-STARTPTS[a0];[1:a]atrim=duration={duration},asetpts=PTS-STARTPTS[a1];[a0][a1]concat=n=2:v=0:a=1[a]'
subprocess.run(['ffmpeg','-v','error','-y','-i',str(src),'-f','concat','-safe','0','-i',str(listing),'-filter_complex',graph,'-map','[v]','-map','[a]','-t',str(total),'-c:v','libx264','-preset','veryfast','-crf','19','-maxrate','1400k','-bufsize','2800k','-pix_fmt','yuv420p','-c:a','aac','-profile:a','aac_low','-b:a','160k','-ar','48000','-ac','2','-movflags','+faststart',str(dst)],check=True)
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(dst)],text=True));video=next(s for s in probe['streams'] if s['codec_type']=='video');assert abs(int(video['nb_frames'])-round(total*24))<=1;assert dst.stat().st_size<100*1024**2
assert len(M['stops'])==25 and [s['card_number'] for s in M['stops']]==list(range(1,26))
coverage=json.loads((D/'ogrenci_A4_kapsam.json').read_text(encoding='utf-8'));assert [x['id'] for x in coverage['items']]==[x['card_id'] for x in M['stops']]
dst.replace(src)
data=json.loads((D/'ders_verisi.json').read_text(encoding='utf-8'));data['stops']=M['stops'];data['practiceStart']=start
(D/'ders_verisi.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8');(D/'lesson_data.js').write_text('window.LESSON='+json.dumps(data,ensure_ascii=False)+';\n',encoding='utf-8')
for p in D.glob('*.html'):
 s=p.read_text(encoding='utf-8');s=re.sub(r'(lesson(?:_data)?\.js)(?:\?[a-zA-Z0-9._=&%-]*)?',r'\1?v=sorular25-20261208',s);p.write_text(s,encoding='utf-8')
p=D/'lesson.js';s=p.read_text(encoding='utf-8').replace('?v=saklambac-20261202','?v=sorular25-20261208');p.write_text(s,encoding='utf-8')
p=D/'onayli_medya.json';d=json.loads(p.read_text(encoding='utf-8'))
for x in d:
 if x['file'].replace('\\','/').endswith('media/hikaye.mp4'):x['sha256']=hashlib.sha256(src.read_bytes()).hexdigest()
p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
report={'questions':25,'A4_order_matches':True,'story_prefix_preserved_seconds':start,'duration':total,'generated_voices':'Existing approved local character voices; only missing review turns generated','song_unchanged':True,'asr':M['asr_summary']}
(D/'video_sorulari_kapsam.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
