# Упаковка кадров в webp: python render/pack.py <папка с рендером>
import sys,json,os
from PIL import Image
from concurrent.futures import ThreadPoolExecutor as TP
S=sys.argv[1]; W,H=1240,1141
op=lambda p:Image.open(f'{S}/{p}.png').convert('RGBA')
F=list(range(4,95)); 
with TP(8) as ex: bb=list(ex.map(lambda f:op(f'hero/{f:03d}').getchannel('A').point(lambda v:255*(v>6)).getbbox(),F))
c=(min(b[0] for b in bb)-4,min(b[1] for b in bb)-4,min(W,max(b[2] for b in bb)+4),max(b[3] for b in bb)+4); cw,ch=c[2]-c[0],c[3]-c[1]; print('обрезка',c)
for d in('img/d','img/m'): os.makedirs(d,exist_ok=True)
def one(f):
    im=op(f'hero/{f:03d}').crop(c); im.resize((1040,round(1040*ch/cw)),3).save(f'img/d/{f}.webp',quality=74,method=5)
    if f%2==0: im.resize((660,round(660*ch/cw)),3).save(f'img/m/{f}.webp',quality=68,method=5)
with TP(8) as ex: list(ex.map(one,F))
def room(src,dst,w=1100,q=82):
    im=op(src); k=im.width/W; im.crop(tuple(round(v*k) for v in c)).resize((w,round(w*ch/cw)),3).save(f'img/{dst}.webp',quality=q,method=6)
for r in('kitchen','bedroom','bath','office'): room(f'{r}/072',r); room(f'{r}/094',r+'-n')
room('hero/072','living'); room('hero/094','living-n')
for p in('clay','blue','sand'): room(f'pal-{p}/072','pal-'+p)
for i,f in enumerate((4,22,37,72),1): room(f'hero/{f:03d}',f'step{i}',620,78)
for n,o in(('000','before'),('100','after')):
    im=op('eye/'+n).convert('RGB'); im.save(f'img/{o}.webp',quality=82,method=6); im.resize((900,504),3).save(f'img/{o}-m.webp',quality=78,method=6)
L=json.load(open(S+'/hero/lines.json')); L=[[[round((x*W-c[0])/cw*1000,1),round((y*H-c[1])/cw*1000,1)] for x,y in l] for l in L]
open('js/room.js','w',encoding='utf-8').write('/* создаёт render/pack.py: пропорции кадра и линии чертежа */\nconst ROOM='+json.dumps({'w':1000,'h':round(ch/cw*1000,1),'a':4,'b':72,'c':94,'lines':L},separators=(',',':'))+';\n')
sz=lambda d:round(sum(os.path.getsize(f'{d}/{x}') for x in os.listdir(d) if x.endswith('webp'))/1e6,2)
print('МБ: компьютер',sz('img/d'),'телефон',sz('img/m'),'остальное',sz('img'))
