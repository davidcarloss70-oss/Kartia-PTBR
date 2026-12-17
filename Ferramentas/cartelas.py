"""Insere somente as faixas dos títulos nos fluxos STR v3 do disco americano."""
from array import array
import struct,zlib
from pathlib import Path

def swap(raw):
 a=array('H',raw);a.byteswap()
 return a.tobytes()
def bits(raw):
 return format(int.from_bytes(swap(raw),'big'),f'0{len(raw)*8}b')
def octets(s):
 return swap(int(s.ljust((len(s)+31)//32*32,'0'),2).to_bytes((len(s)+31)//32*4,'big'))

def carregar(root):
 raw=zlib.decompress((root/'Ferramentas'/'cartelas.dat').read_bytes())
 stop=4+struct.unpack_from('<I',raw)[0]
 p=stop
 planos=[]
 while p<len(raw):
  quantidade,fim,n=struct.unpack_from('<IIB',raw,p);p+=9
  ops=[]
  for _ in range(n):
   inicio,ate,num=struct.unpack_from('<IIH',raw,p);p+=10
   size=(num+31)//32*4
   ops.append((inicio,ate,bits(raw[p:p+size])[:num]))
   p+=size
  planos.append((quantidade,fim,ops))
 assert p==len(raw)
 return struct.iter_unpack('<IHH',raw[4:stop]),planos

def video(root,f,fix,arquivos,titulos=None):
 from titulos import PADRAO,alterar,desenhar
 if titulos is None:titulos=(root/'Textos/capitulos.txt').read_text('utf-8-sig').splitlines()
 if len(titulos)!=36:raise ValueError('Esperados 36 títulos de capítulos.')
 editar={}
 for j,t in enumerate(titulos):
  if t==PADRAO[j]:continue
  desenhar(t,j%18==17)
  for sufixo in ('0A','1A' if j==29 else '1'):
   l,n=arquivos[f"/V/V{'AB'[j//18]}{j%18+1:02}{sufixo}.BIN"]
   for setor in range(l,l+n//2048):editar[setor]=j
 frames,planos=carregar(root)
 cache={}
 for lba,id,size in frames:
  f.seek(lba*2352)
  sectors=[]
  while True:
   pos=f.tell();s=f.read(2352)
   if not s or pos-lba*2352>2352*20:raise ValueError('Setor de vídeo ausente')
   if s[18]&32 or (s[18]==0 and not any(s[24:2072])):continue
   assert s[24:28]==b'\x60\x01\x01\x80'
   i,n,frame=struct.unpack_from('<HHI',s,28)
   assert i==len(sectors)
   if not i:primeiro=frame
   assert frame==primeiro
   sectors.append((pos,s))
   if i+1==n:break
  assert size<=n*2016
  cap=editar.get(lba) if len(planos[id][2])==20 else None
  chave=(id,cap)
  if chave not in cache:
   raw=b''.join(x[56:2072] for _,x in sectors)
   assert raw[6:8]==b'\x03\x00'
   count,end,ops=planos[id]
   if cap is not None:
    usados=end+sum(len(v)-(b-a) for a,b,v in ops)
    ops,extra=alterar(ops,titulos[cap],cap%18==17,raw[4],(n*2016-8)*8-usados,min(10,(primeiro-89)//2 if primeiro>90 else 76-primeiro))
    count+=extra
   src=bits(raw[8:(end+31)//32*4+8])
   out=[];ptr=0
   for start,last,part in ops:
    out.extend((src[ptr:start],part));ptr=last
   out.append(src[ptr:end])
   payload=struct.pack('<H',(count+63)//64*32)+raw[2:8]+octets(''.join(out))
   if cap is None:assert len(payload)==size
   assert len(payload)<=n*2016
   cache[chave]=payload
  payload=cache[chave]
  size=len(payload)
  for j,(pos,old) in enumerate(sectors):
   s=bytearray(old)
   struct.pack_into('<I',s,36,size)
   s[44:52]=payload[:8]
   chunk=payload[j*2016:(j+1)*2016]
   s[56:56+len(chunk)]=chunk
   if old!=s:yield pos,old,fix(s)
