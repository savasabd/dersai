from pathlib import Path
import subprocess,hashlib,json
D=Path('OyunlarVeOyuncaklar');W=D/'bakim/saklambac';src=D/'media/hikaye.mp4';dst=D/'media/hikaye_fixed.mp4'
EXPECTED='47030e9d47c324b690712ab1fa050ee28c726fac563e50a1390b05d5c90b16fc'
assert hashlib.sha256(src.read_bytes()).hexdigest()==EXPECTED,'Source differs; stop without changes'
SPANS=[[6023, 6407], [8885, 8944], [12134, 12234], [13274, 13367]]
args=['ffmpeg','-v','error','-y','-i',str(src)]
for j in range(4):args+=['-i',str(W/f'crop{j}.mp4')]
filters=[];prev='0:v'
for j,(a,b) in enumerate(SPANS):
 filters.append(f'[{j+1}:v]scale=130:177:flags=lanczos,setpts=PTS-STARTPTS+{a}/24/TB[p{j}]')
 filters.append(f'[{prev}][p{j}]overlay=741:314:eof_action=pass:enable=gte(t\,{a}/24)*lt(t\,{b}/24)[v{j}]');prev=f'v{j}'
args+=['-filter_complex',';'.join(filters),'-map',f'[{prev}]','-map','0:a:0','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',str(dst)]
subprocess.run(args,check=True)
def audio(p):return subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-map','0:a:0','-c','copy','-f','hash','-hash','sha256','-'],text=True).strip()
assert audio(src)==audio(dst),'Audio changed'
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(dst)],text=True));assert int(next(x for x in probe['streams'] if x['codec_type']=='video')['nb_frames'])==16193
assert dst.stat().st_size<100*1024**2
dst.replace(src)
for p in D.glob('*.html'):
 s=p.read_text(encoding='utf-8');s=s.replace('media/hikaye.mp4','media/hikaye.mp4?v=saklambac-20261202');p.write_text(s,encoding='utf-8')
report={'corrected_intervals_frames':SPANS,'audio_unchanged':True,'frames':16193,'description':'Only the counting child rectangle is replaced; exactly two hands covering the eyes.'}
(W/'verification.json').write_text(json.dumps(report,indent=2))
