"""Leitura, validação e gravação do projeto Kartia."""
import json, re, struct, datetime, shutil, os
from collections import defaultdict
from dataclasses import dataclass
import montar as m

@dataclass
class Linha:
    sec: str
    grupo: str
    numero: str
    en: str
    ref: object
    key: object
    origem: str
    limite: int = 0
    largura: int = 0

    @property
    def pt(self):
        return self.ref[self.key]

class Projeto:
    def __init__(self):
        self.pasta = m.r/'Textos'
        self.rows = []
        self.docs = {}
        self.grupos = defaultdict(list)
        self.limites = {}
        self.arquivos = {}
        def ler(nome):
            p = self.pasta/nome
            self.arquivos[nome] = p.read_bytes()
            raw = self.arquivos[nome].decode('utf-8-sig')
            self.docs[nome] = json.loads(raw) if nome.endswith('.json') else raw.splitlines()
            return self.docs[nome]
        def incluir(*args):
            linha = Linha(*args)
            self.grupos[linha.grupo].append(len(self.rows))
            self.rows.append(linha)
        textos = ler('cenas.json')
        for arq in (205,210,211,212,213):
            for idx,(_,n,vs) in enumerate(m.blocks(m.data(arq))):
                grupo=f'{arq}-{idx:04}'
                nome='cenas.json'
                if arq==205 and idx in (0,104):
                    nome=f'{idx:04}.txt'
                    linhas=ler(nome)
                else:
                    linhas=textos[grupo]
                sec={205:'Toxa' if idx<104 else 'Lacryma',210:'Batalhas',211:'Batalhas',212:'Treino',213:'Arena'}[arq]
                if len(linhas)!=len(vs):raise ValueError('Número de linhas incorreto em '+grupo)
                # O montador só mantém os espaços iniciais e as aspas de controle.
                self.limites[grupo]=n-12-sum(3+len(v)-len(v.lstrip(b' '+bytes([30])))+int(v.endswith(bytes([31]))) for v in vs)
                for j,v in enumerate(vs):
                    en=v.strip(b' '+bytes([30,31])).decode('ascii')
                    incluir(sec,grupo,str(j),en,linhas,j,nome,0,246)
        for k,items in ler('menus.json').items():
            b=m.data(int(k))
            for off in items:
                a=int(off);z=b.index(0,a)
                en=b[a:z].decode('ascii')
                cap=z-a
                if a%4==0 and b[z:z+4-cap%4]==bytes(4-cap%4):cap+=3-cap%4
                incluir('Menus','Menu '+k,off,en,items,off,'menus.json',cap)
        b=m.data(300)
        for k,items in ler('nomes.json').items():
            self.limites[k]=m.tables[k][3]
            for j,en in enumerate(m.entries(b,m.tables[k])):
                incluir(k.title(),k,str(j),en,items,j,'nomes.json',0,94)
        b=m.data(208)
        for i,((a,g),linhas) in enumerate(zip(m.pages(b),ler('relatos.json'),strict=True)):
            grupo=f'Relato {a//2048:02}'
            start=struct.unpack_from('<I',b,a+struct.unpack_from('<I',b,a)[0])[0]
            self.limites[grupo]=self.limites.get(grupo,2048-start)-len(g)
            for j,(_,en) in enumerate(g):
                incluir('Relatos',grupo,f'{i}.{j}',en,linhas,j,'relatos.json',0,182)
        locais=ler('locais.txt')
        for j,z in enumerate(re.finditer(rb'[^\0]+\0+',m.data(250)[4:994])):
            incluir('Locais','Locais',str(j),z[0].rstrip(b'\0').decode().replace('\n','|'),locais,j,'locais.txt',len(z[0])-1)
        prologo=ler('prologo.txt')
        for j in range(len(prologo)):
            incluir('Prólogo','Abertura',str(j),'Texto gráfico do prólogo',prologo,j,'prologo.txt',76)
        from titulos import PADRAO
        titulos=ler('capitulos.txt')
        if len(titulos)!=36:raise ValueError('Esperados 36 títulos de vídeos.')
        for j,t in enumerate(PADRAO):
            incluir('Vídeos','Toxa' if j<18 else 'Lacryma',str(j%18+1),t,titulos,j,'capitulos.txt',42)
        mapas=ler('mapas.txt')
        for j in range(len(mapas)):
            incluir('Mapas','Toxa' if j<18 else 'Lacryma',str(j%18+1),'Legenda gráfica do mapa',mapas,j,'mapas.txt',36)
        self.base=[row.pt for row in self.rows]
        self.dirty=set()
        self.history=[]
        self.usage={g:sum(len(self.rows[i].pt) for i in self.grupos[g]) for g in self.limites}

    def avaliar(self,i,s):
        row=self.rows[i]
        if '\n' in s or '\r' in s or any(ord(x)<32 for x in s):raise ValueError('Edite uma linha por vez.')
        if not s.strip() and self.base[i].strip():raise ValueError('Esta linha não pode ficar vazia.')
        if row.sec=='Vídeos':
            from titulos import desenhar
            desenhar(s,row.key%18==17)
        elif row.sec not in ('Prólogo','Mapas'):
            try: m.encode(s.replace('|','\n') if row.sec=='Locais' else s)
            except (ValueError,UnicodeError):
                raise ValueError('Letra não disponível ou símbolo reservado. Acentos aceitos: '+''.join(m.codes))
            tokens=r'%C.|%\d*[a-zA-Z]|@'
            if re.findall(tokens,s)!=re.findall(tokens,self.base[i]):raise ValueError('Mantenha as variáveis e cores na mesma ordem.')
        if row.limite and len(s)>row.limite:raise ValueError(f'Excede o limite de {row.limite} caracteres.')
        if row.grupo in self.limites:
            saldo=self.limites[row.grupo]-self.usage[row.grupo]+len(row.pt)-len(s)
            if saldo<0:raise ValueError(f'Faltam {-saldo} bytes no bloco. Encurte outra linha primeiro.')
            return f'{saldo} bytes livres no bloco'
        return f'{row.limite-len(s)} caracteres livres'

    def largura(self,i,s):
        row=self.rows[i]
        if not row.largura:return ''
        sem=re.sub(r'%C.', '',s)
        w=sum(m.widths[ord(c)-30] if 32<=ord(c)<=126 else 7 for c in sem)
        return f'{w} px estimados'+(' • conferir largura' if w>row.largura else '')

    def aplicar(self,i,s,registrar=True):
        row=self.rows[i]
        if s==row.pt:return
        self.avaliar(i,s)
        if registrar:self.history.append((i,row.pt))
        if row.grupo in self.usage:self.usage[row.grupo]+=len(s)-len(row.pt)
        row.ref[row.key]=s
        if s==self.base[i]:self.dirty.discard(i)
        else:self.dirty.add(i)

    def salvar(self):
        if not self.dirty:return None
        nomes={self.rows[i].origem for i in self.dirty}
        for nome in nomes:
            if (self.pasta/nome).read_bytes()!=self.arquivos[nome]:
                raise ValueError('Arquivo modificado fora do editor. Reabra o projeto antes de continuar: '+nome)
        pasta=m.r/'Backups'/datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')
        pasta.mkdir(parents=True)
        for nome in nomes:shutil.copy2(self.pasta/nome,pasta/nome)
        try:
            for nome in nomes:
                doc=self.docs[nome]
                s=json.dumps(doc,ensure_ascii=False,indent=1) if nome.endswith('.json') else '\n'.join(doc)+'\n'
                tmp=self.pasta/(nome+'.tmp')
                tmp.write_bytes(s.encode('utf8'))
                os.replace(tmp,self.pasta/nome)
        except Exception:
            for nome in nomes:shutil.copy2(pasta/nome,self.pasta/nome)
            raise
        for nome in nomes:self.arquivos[nome]=(self.pasta/nome).read_bytes()
        self.base=[row.pt for row in self.rows]
        self.dirty.clear()
        self.history.clear()
        return pasta
