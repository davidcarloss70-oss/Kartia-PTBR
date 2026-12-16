from pathlib import Path
import struct,hashlib
import sys
r=Path(sys.executable).parent if getattr(sys,'frozen',False) else Path(__file__).resolve().parents[1]
src=r/'ROM/Kartia - The Word of Fate (USA).bin'
patch=(r/'Patches/Kartia-PTBR.ppf').read_bytes()
assert patch[:6]==b'PPF30\x02' and patch[56:60]==bytes(4)
h=hashlib.sha256()
with src.open('rb') as f:
 i=60
 while i<len(patch):
  pos,n=struct.unpack_from('<QB',patch,i);i+=9
  assert n and pos>=f.tell() and i+n<=len(patch)
  while pos>f.tell():
   block=f.read(min(pos-f.tell(),2**20))
   assert block
   h.update(block)
  assert len(f.read(n))==n
  h.update(patch[i:i+n]);i+=n
 for block in iter(lambda:f.read(2**20),b''):h.update(block)
with (r/'Edicoes/Kartia-PTBR.bin').open('rb') as f:
 check=hashlib.sha256()
 for block in iter(lambda:f.read(2**20),b''):check.update(block)
assert h.digest()==check.digest()
print("PPF e BIN conferidos",h.hexdigest())
