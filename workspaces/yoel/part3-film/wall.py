"""The wall of small pictures and what the app said about each: LAB PARTS decisions.csv OUT"""
import sys,json,csv,numpy as np,tifffile;from PIL import Image
lab,parts,dec,out=sys.argv[1:];o=json.load(open(parts+'/rects.json'))['order'];d={r['case']:r['tool_said'] for r in csv.DictReader(open(dec))};ids=sorted(d)
assert set(o)=={i for i in ids if d[i]=='review'}
S=Image.new('RGB',(2160,1320))
for n,i in enumerate(ids):
    a=tifffile.imread(f'{lab}/images/{i}.tif').astype(float);lo,hi=np.percentile(a,(1,99));a=((a-lo)/(hi-lo)).clip(0,1)*255
    S.paste(Image.fromarray(a.astype('uint8')).convert('RGB').resize((180,120),Image.LANCZOS),(n%12*180,n//12*120))
S.save(out+'/wall.jpg',quality=92);json.dump({'ids':ids,'said':[d[i] for i in ids],'order':o},open(out+'/wall.json','w'))
