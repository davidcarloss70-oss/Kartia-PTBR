"""Testes locais. Os textos reais nunca são gravados por esta suíte."""
import tempfile, shutil, unittest, json
from pathlib import Path
import montar as m
from projeto import Projeto

class Testes(unittest.TestCase):
    def test_videos(self):
        from titulos import desenhar, PADRAO
        p=Projeto()
        ids=[i for i,x in enumerate(p.rows) if x.sec=='Vídeos']
        self.assertEqual(len(ids),36)
        self.assertEqual([p.rows[i].en for i in ids],PADRAO)
        for i in ids:
            x=p.rows[i]
            self.assertEqual(desenhar(x.pt,x.key%18==17).size,(320,40))
        for val in ('','🚩','M'*42):
            with self.assertRaises(ValueError):p.avaliar(ids[0],val)
        p.aplicar(ids[18],'A última missão')
        self.assertEqual(p.docs['capitulos.txt'][18],'A última missão')

    def test_arquivos_de_video(self):
        from unittest.mock import patch
        import cartelas
        # Verifica os dois nomes de arquivo de cada capítulo no índice do disco.
        with patch.object(cartelas,'carregar',return_value=([],[])):
            self.assertEqual(list(cartelas.video(m.r,None,None,m.files,['Teste']*36)),[])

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
