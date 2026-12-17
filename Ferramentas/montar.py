from pathlib import Path
import hashlib, struct, re, shutil, unicodedata
from PIL import Image, ImageDraw, ImageFont
import sys
r=Path(sys.executable).parent if getattr(sys,'frozen',False) else Path(__file__).resolve().parents[1]
src=r/'ROM/Kartia - The Word of Fate (USA).bin'
sha='e220c330b1497afa1143fb00cd63186e236c784503aca18827395359ed6a8fbc'
if hashlib.sha256(src.read_bytes()).hexdigest()!=sha: raise ValueError('Disco americano incompatível')
f=src.open("rb")
def read(lba,n=2048):
 f.seek(lba*2352)
 raw=f.read((n+2047)//2048*2352)
 return b"".join(raw[i+24:i+2072] for i in range(0,len(raw),2352))[:n]
files={}
def walk(rec,path=""):
 a,n=struct.unpack_from('<I4xI',rec,2)
 if rec[25]&2:
  raw=read(a,n);i=0
  while i<len(raw):
   size=raw[i]
   if not size:i=(i//2048+1)*2048;continue
   sub=raw[i:i+size];i+=size
   if sub[33]>1:walk(sub,path+"/"+sub[33:33+sub[32]].decode('ascii').split(';')[0])
 else:files[path]=(a,n)
walk(read(16)[156:190])
def blocks(b):
 for m in re.finditer(rb'\x0c\0\0\0..\0\0\xff\xff\xff\xff',b,re.S):
  a=m.start();limit=int.from_bytes(b[a+4:a+8],'little');z=a+12
  size=int.from_bytes(b[z:z+2],"little")
  if not 2<=size<limit-12 or size%2:continue
  offsets=struct.unpack_from(f"<{size//2}H",b,z)
  if sorted(offsets)!=list(offsets) or offsets[-1]>=limit-12:continue
  lines=[b[z+o:b.index(0,z+o)] for o in offsets]
  yield a,limit,lines

def texto(name):
 return (r/'Textos'/name).read_text(encoding='utf-8-sig').splitlines()
def unpack(b):
 p=0x2e7a8;buf=bytearray()
 while len(buf)<8192:
  t=b[p];p+=1
  if t>=128:buf+=bytes([b[p]])*(t-125);p+=1
  else:buf+=b[p:p+t+1];p+=t+1
 return buf,p
def pack(d):
 n=len(d);cost=[0]*(n+1);seq=[None]*n
 for i in range(n-1,-1,-1):
  k=min(128,n-i)
  best,l=min((cost[i+j]+1+j,j) for j in range(1,k+1))
  rep=1
  while rep<min(130,n-i) and d[i+rep]==d[i]:rep+=1
  if rep>=3 and cost[i+rep]+2<=best:
   cost[i]=cost[i+rep]+2;seq[i]=(rep,bytes([125+rep,d[i]]))
  else:cost[i]=best;seq[i]=(l,bytes([l-1])+d[i:i+l])
 i=0;out=bytearray()
 while i<n:
  l,s=seq[i];out+=s;i+=l
 return out
codes=dict(zip('ãáêéçÉíóõÁÓúàâ','#\u0024&@[\\]^_`{|}~',strict=True))
def fonte(b):
 d,p=unpack(b)
 assert p==0x2f519
 px=[v for k in d for v in (k&15,k>>4)]
 def addr(c):return 0x315b8+2*(ord(c)-32)
 def point(c):return b[addr(c)]+256*b[addr(c)+1]
 for i,(letter,slot) in enumerate(codes.items()):
  base=unicodedata.normalize('NFD',letter)[0]
  x,y=([(160+j*8,0) for j in range(10)]+[(232,16),(240,16),(248,16),(244,48)])[i]
  q=x+y*256
  for row in range(16):
   k=point(base)+row*256
   px[q+row*256:q+row*256+8]=px[k:k+8]
  if letter=='í':
   for row in (4,5):px[q+row*256:q+row*256+8]=[0]*8
  marks=['  11',' 11']
  if letter in 'ãõ':marks=[' 11 1','1 11 ']
  if letter in 'êâ':marks=['  1  ',' 1 1 ']
  if letter=='à':marks=[' 11','  11']
  if letter=='ç':marks=['  11','  1 ',' 11 ']
  if letter=='í':marks=['  1',' 1 ']
  top=12 if letter=='ç' else 1 if base.isupper() else 3
  for j,line in enumerate(marks):
   for h,c in enumerate(line):
    if c=='1':px[q+(top+j)*256+h+int(base.isupper())]=1
  b[addr(slot):addr(slot)+2]=bytes([x,y])
  for start in (0x31538,0x31677):
   b[start+ord(slot)-32]=b[start+ord(base)-32]
  widths[ord(slot)-30]=widths[ord(base)-30]
 for row in range(16):
  for left,right in [(16,48),(96,112),(128,160)]:
   px[row*256+left:row*256+right]=[0]*(right-left)
 def compact(pixels):
  return pack(bytes(x+16*y for x,y in zip(pixels[::2],pixels[1::2])))
 for j in range(16):
  px[(32+j)*256:(32+j)*256+12]=[0]*12
  px[(48+j)*256+200:(48+j)*256+216]=[0]*16
  px[(48+j)*256+224:(48+j)*256+232]=[0]*8
 px=[0 if v in (12,13) else v for v in px]
 payload=compact(px)
 print('Fonte',len(payload),p-0x2e7a8)
 assert len(payload)<=p-0x2e7a8
 struct.pack_into('<I',b,0x2e79c,len(payload)+16)
 b[0x2e7a8:p]=payload.ljust(p-0x2e7a8,b'\0')
 assert unpack(b)[0]==bytes(x+16*y for x,y in zip(px[::2],px[1::2]))
tables={'magias':(307268,101,307472,1017),'unidades':(308492,74,308640,742),'itens':(309384,253,309892,2796)}
def entries(b,t):
 a,n,p,size=t
 offs=struct.unpack_from(f'<{n}H',b,a)
 assert offs[0]==0 and list(offs)==sorted(offs) and offs[-1]<=size
 return [b[p+i:p+j].decode('ascii') for i,j in zip(offs,offs[1:])]
def names(buf):
 for key,(a,n,p,size) in tables.items():
  labels=doc('nomes.json')[key]
  assert len(labels)==n-1
  blob=bytearray()
  for i,s in enumerate(labels):
   assert s.strip(),(key,i)
   struct.pack_into('<H',buf,a+2*i,len(blob))
   blob+=encode(s)
  if len(blob)>size:raise ValueError(f'{key} excede a tabela em {len(blob)-size} bytes')
  struct.pack_into('<H',buf,a+2*(n-1),len(blob))
  buf[p:p+size]=blob.ljust(size,b'\0')
def encode(s):
 if any(c in codes.values() and c!='@' for c in s):raise ValueError('Símbolo reservado na fonte: '+s)
 return ''.join(codes.get(c,c) for c in s).encode('ascii')
def render(s,w,h,size,bold=False):
 while size>8:
  font=ImageFont.truetype('C:/Windows/Fonts/times'+('bd' if bold else '')+'.ttf',size)
  a,b,c,d=font.getbbox(s)
  if c-a<=w-4 and d-b<=h:break
  size-=1
 im=Image.new('L',(w,h))
 ImageDraw.Draw(im).text(((w-c-a)//2,(h-d-b)//2),s,255,font=font)
 return im
def abertura(buf):
 lines=texto('prologo.txt')
 assert len(lines)==26
 for i,line in enumerate(lines):
  pixels=render(line,420,16,16).tobytes()
  for y in range(16):
   q=462528+(y+i%15*16)*512+i//15*256
   v=[15 if p>=86 else 0 for p in pixels[420*y:420*y+420]]
   packed=bytes(x+16*z for x,z in zip(v[::2],v[1::2]))
   buf[q:q+105]=packed[:105]
   buf[q+128:q+233]=packed[105:]
 im=render('Qual história você vai jogar?',420,26,24,True).resize((420,21))
 pal=struct.unpack_from('<256H',buf,445748)
 dark=min(range(256),key=lambda i:sum((pal[i]>>j)&31 for j in (0,5,10)))
 for y in range(1,31):
  q=446272+y*450
  for x in range(35,415):buf[q+x]=buf[q+2+x%30]
 for dx,dy,color in [(3,2,dark),(0,0,183)]:
  for y in range(21):
   for x in range(420):
    if im.getpixel((x,y))>=90:buf[446272+(y+4+dy)*450+x+15+dx]=color
def locais(b):
 matches=list(re.finditer(rb'[^\0]+\0+',b[4:994]))
 for m,t in zip(matches,texto('locais.txt'),strict=True):
  v=encode(t.replace('|','\n'))
  if len(v)>=len(m[0]):raise ValueError((m[0],v))
  b[4+m.start():4+m.end()]=v.ljust(len(m[0]),b'\0')
def data(i):return read(*files[f'/D/D{i:04}.BIN'])
widths=[8,8,4,8,6,8,8,10,8,4,8,8,8,8,6,8,6,8,7,7,7,7,7,7,7,7,7,7,4,4,8,8,8,8,10,9,8,8,9,8,8,9,9,5,7,9,8,11,9,9,7,9,9,7,8,9,8,12,9,9,8,8,8,8,8,8,5,6,7,5,7,5,5,6,7,3,5,7,3,10,7,6,7,7,6,6,5,7,6,9,6,7,5,8,8,8,8]
def width(line):return sum(widths[k-30] for k in line)
import json
def pages(b):
 for a in range(0,len(b),2048):
  s=b[a:a+2048];start=struct.unpack_from('<I',s)[0];end=struct.unpack_from('<I',s,start)[0]
  assert start<end<2048
  group=[]
  for j in range(start,end,4):
   p=struct.unpack_from('<i',s,j)[0]
   if p==-1:
    yield a,group
    group=[]
   else:
    assert end<=p<2048
    group.append((j,s[p:s.index(0,p)].decode('ascii')))
  assert not group

def doc(name):
 return json.loads((r/'Textos'/name).read_text('utf8'))
def relatos(buf):
 last=-1
 for (a,g),lines in zip(pages(bytes(buf)),doc('relatos.json'),strict=True):
  if last!=a:
   last=a
   pos=struct.unpack_from('<I',buf,a+struct.unpack_from('<I',buf,a)[0])[0]
   buf[a+pos:a+2048]=bytes(2048-pos)
  for (off,_),t in zip(g,lines,strict=True):
   z=encode(t)+b'\0'
   assert pos+len(z)<=2048
   struct.pack_into('<I',buf,a+off,pos)
   buf[a+pos:a+pos+len(z)]=z
   pos+=len(z)
def menus(buf,items):
 for key,t in items.items():
  off=int(key);end=buf.index(0,off);v=encode(t)
  size=max(end-off,len(v))
  assert off+size<(end//4+1)*4 and not any(buf[end:off+size+1])
  buf[off:off+size]=v.ljust(size,b'\0')
translations={}
def scenes(buf,file):
 table=list(blocks(bytes(buf)))
 cursors=0
 for idx,(a,n,lines) in enumerate(table):
  ident=205 if file==204 else file
  ptlines=texto(f'{idx:04}.txt') if ident==205 and idx in (0,104) else translations[f'{ident}-{idx:04}']
  out=bytearray(2*len(lines));translated=[]
  for i,(en,pt) in enumerate(zip(lines,ptlines,strict=True)):
   struct.pack_into('<H',out,i*2,len(out))
   l,_,h=re.fullmatch(rb'([ \x1e]*)(.*?)(\x1f?)',en,re.S).groups()
   v=l+encode(pt)+h
   if file==212:assert sorted(re.findall(rb'%C.',en))==sorted(re.findall(rb'%C.',v))
   translated.append(v)
   out+=v+b'\0'
  assert len(out)<=n-12,(file,idx,len(out),n-12)
  buf[a+12:a+n]=out.ljust(n-12,b'\0')
  end=(a+struct.unpack_from('<I',buf,a-4)[0]) if file==204 else (table[idx+1][0] if idx+1<len(table) else len(buf))
  last=None
  for j in range(a+n,end-31,32):
   op,x,y,z=struct.unpack_from('<4I',buf,j)
   if op==15 and x>>28==2:
    last=x&0xffff
    assert last<len(lines)
   elif op==39 and last is not None:
    pos=x+width(translated[last])-width(lines[last])
    if file!=212 and pos!=x:
     struct.pack_into('<I',buf,j+4,max(24,min(pos,303)))
     cursors+=1
    last=None
 print(file,len(table),'blocos',cursors,'cursores ajustados')

def titulo(b):
 start=70640;im=Image.new('L',(96,80))
 for x,y,w,s in [(0,0,96,'Aperte um botão'),(0,16,32,'Iniciar'),(32,16,48,'Continuar'),(80,16,16,'VS'),(0,32,48,'Treino'),(48,32,48,'Arquivos'),(0,48,40,'Estéreo'),(40,48,32,'Mono'),(0,64,32,'Troca')]:
  font=ImageFont.truetype('C:/Windows/Fonts/timesbi.ttf',14)
  a,c,d,e=font.getbbox(s)
  pic=Image.new('L',(d-a+2,16))
  ImageDraw.Draw(pic).text((1-a,12),s,255,font=font,anchor='ls')
  if pic.width>w:pic=pic.resize((w,16),Image.Resampling.LANCZOS)
  im.paste(pic,(x+(w-pic.width)//2,y))
 orig=bytearray();p=start+16
 while len(orig)<3840:
  t=b[p];p+=1
  if t>=128:orig+=bytes([b[p]])*(t-125);p+=1
  else:orig+=b[p:p+t+1];p+=t+1
 for threshold in (46,75,100,125,150):
  pix=[0 if v<threshold else 15 if v>145 else 9 for v in im.tobytes()]
  buf=bytearray(x+y*16 for x,y in zip(pix[::2],pix[1::2]))
  for j in range(48,64):
   off=48*j+36
   buf[off:off+12]=orig[off:off+12]
  payload=pack(buf)
  if len(payload)<=1782:break
 print('Título',threshold,len(payload))
 assert len(payload)<=1782
 while len(payload)<1782:
  j=0
  while payload[j]>=128 or payload[j]==0:j+=2
  t=payload[j]
  payload[j:j+2]=bytes((0,payload[j+1],t-1))
 assert len(payload)==1782
 b[start+16:start+1798]=payload.ljust(1782,b'\0')

editTitle=True

def aviso(b):
 im=Image.new("L",(320,240))
 for y,size,s,col in [(64,20,"Antes de jogar",46),(99,14,"Conecte os fones estéreo",20),(116,14,"antes de iniciar o jogo para ouvir",46),(133,14,"o som surround nas batalhas.",48)]:
  a=render(s,246,size+2,size,True)
  im.paste(a.point(lambda v: col if v>95 else 0),(37,y))
 payload=pack(im.tobytes())
 target=7290-16
 assert len(payload)<=target
 while len(payload)+2<=target:
  assert payload[0]>=131
  payload[:2]=bytes([payload[0]-3,0,128,0]) if payload[0]>=131 else payload[:2]
  if payload[0]<131:break
 j=0
 while len(payload)+2<=target:
  if payload[j]>=131:
   payload[j:j+2]=bytes([128,payload[j+1],payload[j]-3,payload[j+1]])
  j+=2 if payload[j]>=128 else payload[j]+2
 j=0
 while len(payload)<target:
  while payload[j]>=128 or payload[j]==0:j+=2
  t=payload[j]
  payload[j:j+2]=bytes((0,payload[j+1],t-1))
 assert len(payload)==target
 b[10248+16:10248+7290]=payload
F={};B={};T={}
for i in range(256):
 j=(i<<1)^(0x11d if i&128 else 0)
 F[i]=j;B[i^j]=i
 x=i
 for _ in range(8):x=(x>>1)^(0xd8018001 if x&1 else 0)
 T[i]=x
def ecc(data,m,n,mult,inc):
 out=bytearray(2*m)
 for k in range(m):
  i=(k>>1)*mult+(k&1)
  a=b=0
  for _ in range(n):
   x=data[i];i=(i+inc)%(m*n)
   a=F[a^x];b^=x
  a=B[F[a]^b]
  out[k]=a;out[k+m]=a^b
 return out
def fix(s):
 assert s[15]==2 and not s[18]&32 and s[16:20]==s[20:24]
 v=0
 for x in s[16:2072]:v=(v>>8)^T[(v^x)&255]
 struct.pack_into('<I',s,2072,v)
 head=s[12:16];s[12:16]=bytes(4)
 s[2076:2248]=ecc(s[12:],86,24,2,86)
 s[2248:]=ecc(s[12:],52,43,86,88)
 s[12:16]=head
 return s
ed=r/'Edicoes';ed.mkdir(exist_ok=True)
patch=r/'Patches';patch.mkdir(exist_ok=True)
dest=ed/'Kartia-PTBR.bin'
changes={}
def edit(i,fn):
 l,size=files[f'/D/D{i:04}.BIN' if i else '/SLUS_006.31']
 old=read(l,size);new=bytearray(old)
 fn(new)
 assert len(new)==size
 for j in range(0,size,2048):
  chunk=new[j:j+2048]
  if old[j:j+2048]==chunk:continue
  pos=(l+j//2048)*2352
  f.seek(pos);raw=f.read(2352)
  assert fix(bytearray(raw))==raw
  s=bytearray(raw);s[24:24+len(chunk)]=chunk
  changes[pos]=(raw,fix(s))
def mapas(buf):
 from PIL import ImageFilter
 labels=texto('mapas.txt')
 if len(labels)!=36:raise ValueError('São necessárias 36 legendas para os mapas')
 for i,label in enumerate(labels):
  a=118784*i+114816
  assert buf[a:a+2] in (b'\xff\xff',b'\0\0')
  # As duas regiões de 240 x 12 usam a mesma paleta em ordem inversa.
  font=ImageFont.truetype('C:/Windows/Fonts/timesbd.ttf',14)
  x,y,x2,y2=font.getbbox(label)
  im=Image.new('L',(x2-x+2,y2-y))
  ImageDraw.Draw(im).text((1-x,-y),label,font=font,fill=255)
  im=im.resize((min(228,im.width),min(11,im.height)),Image.Resampling.LANCZOS)
  mask=Image.new('L',(240,12))
  mask.paste(im,((240-im.width)//2,(12-im.height)//2))
  shadow=mask.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
  for j,pic in enumerate((mask,shadow)):
   raw=[15-round(v*14/255) for v in pic.tobytes()]
   k=a+32+j*1440
   buf[k:k+1440]=bytes(x+y*16 for x,y in zip(raw[::2],raw[1::2]))

def registros():
 from cartelas import video
 for pos,(old,s) in sorted(changes.items()):yield pos,old,s
 yield from video(r,f,fix,files)

def build():
 changes.clear()
 translations.update(doc('cenas.json'))
 edit(0,fonte)
 edit(250,locais);edit(252,abertura)
 for file in (205,204,210,211,212,213):edit(file,lambda b:scenes(b,file))
 edit(208,relatos);edit(209,mapas);edit(401,titulo);edit(102,aviso)
 for key,items in doc('menus.json').items():edit(int(key),lambda b:(menus(b,items),names(b) if int(key)==300 else None))
 ppf=bytearray(b'PPF30\x02'+b'Kartia PT-BR - EUA SLUS-00631'.ljust(50)+bytes(4))
 tmp=dest.with_suffix('.tmp')
 shutil.copyfile(src,tmp)
 with tmp.open('r+b') as g:
  total=0
  for pos,old,s in registros():
   total+=1
   if total%10000==0:print(total,'setores processados',flush=True)
   g.seek(pos);g.write(s)
   j=0
   while j<len(s):
    if s[j]==old[j]:j+=1;continue
    end=min(j+255,len(s))
    if j<56 and old[56:2072]==s[56:2072]:end=56
    while s[end-1]==old[end-1]:end-=1
    ppf+=struct.pack('<QB',pos+j,end-j)+s[j:end]
    j=end
 tmp.replace(dest)
 dest.with_suffix('.cue').write_text('FILE "Kartia-PTBR.bin" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n',encoding='ascii')
 (patch/'Kartia-PTBR.ppf').write_bytes(ppf)
 with dest.open('rb') as check:print(total,'setores modificados',hashlib.file_digest(check,'sha256').hexdigest())

if __name__=='__main__':build()
