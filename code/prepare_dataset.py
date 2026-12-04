"""Validate sources and prepare private 20-JPG tasks for the corrected Day 20 lab."""
import argparse,csv,hashlib,json,re,shutil,subprocess,tempfile
from pathlib import Path
from urllib.parse import urlparse,parse_qs
from PIL import Image,ImageDraw
FIELDS='clip_id video_file source_type url_or_owner licence_or_consent recorded_date location start_time scene conditions overlap note'.split()
SCENES=['giao_lo_den','vach_ro','hem_vach_mo','nhieu_bien']
def source_key(row):
 url=row['url_or_owner'].strip();u=urlparse(url)
 if 'youtu' in u.netloc:
  return 'youtube:'+ (u.path.strip('/') if u.netloc=='youtu.be' else parse_qs(u.query).get('v',[u.path])[0])
 return url if row['source_type']=='creative_commons' else row['video_file']
def check_sources(rows):
 errors=[];seen=set();ids=set()
 if len(rows)!=10:errors.append('Need exactly 10 source rows')
 if sum(r.get('overlap')=='yes' for r in rows)!=2:errors.append('Need exactly 2 overlap clips')
 for r in rows:
  cid=r.get('clip_id','?')
  for k in ['clip_id','video_file','source_type','url_or_owner','licence_or_consent','start_time','scene','conditions']:
   if not r.get(k,'').strip():errors.append(cid+': missing '+k)
  if r.get('source_type') not in ['tu_quay','dashcam_nguoi_than','creative_commons']:errors.append(cid+': invalid source_type')
  if 'PENDING' in r.get('note',''):errors.append(cid+': pending verification')
  if not re.fullmatch(r'\d{2}:\d{2}:\d{2}(?:\.\d+)?',r.get('start_time','')):errors.append(cid+': invalid start_time')
  key=source_key({k:r.get(k,'') for k in FIELDS})
  if key and key in seen:errors.append(cid+': duplicate source video')
  seen.add(key)
  if cid in ids:errors.append(cid+': duplicate clip_id')
  ids.add(cid)
 for tag in SCENES:
  if sum(tag in r.get('scene','').split(';') for r in rows)<2:errors.append('Need >=2 clips with '+tag)
 return errors

def check_frames(folder,clip):
 paths=sorted(folder.glob('*.jpg'));errors=[]
 expected=[f'3kings_{clip}_{i:03}.jpg' for i in range(1,21)]
 if [p.name for p in paths]!=expected:errors.append(clip+': need exactly 20 sequential JPG filenames')
 seen=set()
 for p in paths:
  with Image.open(p) as im:
   if im.width!=1280:errors.append(p.name+': width must be 1280')
   digest=hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()
  if digest in seen:errors.append(p.name+': duplicate decoded frame')
  seen.add(digest)
 return errors

def sheet(folder,clip):
 image=Image.new('RGB',(1280,4*164),'#17252f');d=ImageDraw.Draw(image)
 for i,p in enumerate(sorted(folder.glob('*.jpg'))):
  with Image.open(p) as im:
   im.thumbnail((256,144));image.paste(im,(i%5*256,i//5*164))
  d.text((i%5*256+4,i//5*164+146),f'{clip} f{i:02} / JPG {i+1:03}',fill='white')
 image.save(folder.parent/(clip+'_contact_sheet.jpg'))

def main():
 p=argparse.ArgumentParser();p.add_argument('action',choices=['check','prepare','selftest']);p.add_argument('--sources',type=Path,default=Path('sources.csv'));p.add_argument('--frames',type=Path,default=Path('frames'));p.add_argument('--ffmpeg',default='ffmpeg');a=p.parse_args()
 if a.action=='selftest':
  rows=[]
  for i in range(10):rows.append(dict(clip_id=f'c{i+1:02}',video_file=f'raw/v{i+1:02}.mp4',source_type='creative_commons',url_or_owner=f'https://www.youtube.com/watch?v=test{i}',licence_or_consent='CC BY',start_time='00:00:00',scene=SCENES[i%4],conditions='day',overlap='yes' if i<2 else 'no',note=''))
  assert not check_sources(rows)
  rows[1]['url_or_owner']='https://youtu.be/test0?t=10';assert any('duplicate source' in x for x in check_sources(rows))
  with tempfile.TemporaryDirectory() as t:
   folder=Path(t)
   for i in range(20):Image.new('RGB',(1280,720),(i*11,30,60)).save(folder/f'3kings_c01_{i+1:03}.jpg')
   assert not check_frames(folder,'c01')
   shutil.copyfile(folder/'3kings_c01_001.jpg',folder/'3kings_c01_020.jpg');assert any('duplicate' in x for x in check_frames(folder,'c01'))
  print('PASS: source uniqueness, layout, names, widths, duplicate decoded pixels');return
 with a.sources.open(newline='',encoding='utf-8-sig') as f:
  reader=csv.DictReader(f);missing=set(FIELDS)-set(reader.fieldnames or [])
  if missing:raise SystemExit('Missing columns: '+','.join(sorted(missing)))
  rows=list(reader)
 errors=check_sources(rows)
 if errors:print(json.dumps({'status':'HOLD','errors':errors},ensure_ascii=False,indent=2));raise SystemExit(1)
 if a.action=='prepare':
  # Validate all inputs before any extraction. Never silently reuse/overwrite frames.
  for row in rows:
   if not Path(row['video_file']).is_file():raise SystemExit('Missing video: '+row['video_file'])
   folder=a.frames/row['clip_id']
   if folder.exists() and list(folder.iterdir()):raise SystemExit('Nonempty output: '+str(folder))
  for row in rows:
   folder=a.frames/row['clip_id'];folder.mkdir(parents=True,exist_ok=True)
   subprocess.run([a.ffmpeg,'-nostdin','-hide_banner','-loglevel','error','-n','-ss',row['start_time'],'-i',row['video_file'],'-vf','fps=5,scale=1280:-2','-frames:v','20','-q:v','2',str(folder/f"3kings_{row['clip_id']}_%03d.jpg")],check=True)
   errors+=check_frames(folder,row['clip_id']);sheet(folder,row['clip_id'])
 else:
  for row in rows:errors+=check_frames(a.frames/row['clip_id'],row['clip_id'])
 print(json.dumps({'status':'FAIL' if errors else 'PASS','errors':errors},indent=2));raise SystemExit(bool(errors))
if __name__=='__main__':main()
