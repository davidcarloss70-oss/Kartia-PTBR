"""Testes locais. Os textos reais nunca são gravados por esta suíte."""
import tempfile, shutil, unittest, json
from pathlib import Path
import montar as m
from projeto import Projeto

class Testes(unittest.TestCase):
    def test_projeto(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Projeto()
            self.assertGreater(len(p.rows),22000)
            for i,x in enumerate(p.rows):
                p.avaliar(i,x.pt)
            p.pasta=Path(tmp)/'Textos'
            shutil.copytree(m.r/'Textos',p.pasta)
            i=next(i for i,x in enumerate(p.rows) if x.sec=='Magias')
            orig=p.rows[i].pt
            with self.assertRaises(ValueError):p.aplicar(i,'x'*2000)
            with self.assertRaises(ValueError):p.aplicar(i,'%CW')
            with self.assertRaises(ValueError):p.aplicar(i,'[teste]')
            with self.assertRaises(ValueError):p.aplicar(i,'\n')
            p.aplicar(i,'Teste')
            self.assertIn(i,p.dirty)
            antes=m.r
            try:
                m.r=Path(tmp)
                bak=p.salvar()
                self.assertEqual(json.loads((bak/'nomes.json').read_text('utf8'))['magias'][0],orig)
                self.assertEqual(json.loads((p.pasta/'nomes.json').read_text('utf8'))['magias'][0],'Teste')
                p.aplicar(i,'Outra')
                (p.pasta/'nomes.json').write_text('{}','utf8')
                with self.assertRaises(ValueError):p.salvar()
            finally:
                m.r=antes
    def test_nomes(self):
        raw=m.data(300);b=bytearray(raw)
        m.names(b)
        for k,tab in m.tables.items():
            a,n,start,size=tab
            out=m.entries(b,tab)
            self.assertEqual([s.encode('ascii') for s in out],[m.encode(t) for t in m.doc('nomes.json')[k]])
            self.assertEqual(b[start+size],raw[start+size])
    def test_copias(self):
        a=list(m.blocks(m.data(204)));b=list(m.blocks(m.data(205)))
        self.assertEqual(len(a),225)
        self.assertEqual([x[2] for x in a],[x[2] for x in b])
if __name__=='__main__':unittest.main()
