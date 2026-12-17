"""Altera a luminosidade da área do título em macroblocos STR v3."""
import re, math
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont

PADRAO = ['A jovem druida', 'Pacto de justiça', 'Em busca do caminho', 'A Guarda', 'Admiração', 'A promessa', 'O passado permanece', 'Dias de descanso', 'Sinal de diversão', 'Gentileza', 'A escolha do cavaleiro e a dela', 'Conspiração', 'A Original', 'A vitória final', 'Éden', 'Rumo à luz', 'Laços', 'Eternidade', 'Encontro', 'Verdades e mentiras', 'Defensora da lei', 'Guerra defensiva', 'O caminho dela', 'Indícios de corrupção', 'Parte do Éden', 'Arrependimento', 'O dia em que ela chorou', 'Riacho tranquilo', 'Silêncio', 'Inquisidor', 'Mente errante', 'A noiva do herege', 'Uma doce mentira', 'Correntes invisíveis', 'O fim do sonho', 'Despedida']
# VLC MPEG-1: sequência de zeros e magnitude de cada coeficiente.
VLC = {tuple(map(int,p.split(','))):v for p,v in (s.split(':') for s in
    "0,1:11 1,1:011 0,2:0100 2,1:0101 0,3:00101 4,1:00110 3,1:00111 7,1:000100 6,1:000101 1,2:000110 5,1:000111 2,2:0000100 9,1:0000101 0,4:0000110 8,1:0000111 13,1:00100000 0,6:00100001 12,1:00100010 11,1:00100011 3,2:00100100 1,3:00100101 0,5:00100110 10,1:00100111 16,1:0000001000 5,2:0000001001 0,7:0000001010 2,3:0000001011 1,4:0000001100 15,1:0000001101 14,1:0000001110 4,2:0000001111 0,11:000000010000 8,2:000000010001 4,3:000000010010 0,10:000000010011 2,4:000000010100 7,2:000000010101 21,1:000000010110 20,1:000000010111 0,9:000000011000 19,1:000000011001 18,1:000000011010 1,5:000000011011 3,3:000000011100 0,8:000000011101 6,2:000000011110 17,1:000000011111 10,2:0000000010000 9,2:0000000010001 5,3:0000000010010 3,4:0000000010011 2,5:0000000010100 1,7:0000000010101 1,6:0000000010110 0,15:0000000010111 0,14:0000000011000 0,13:0000000011001 0,12:0000000011010 26,1:0000000011011 25,1:0000000011100 24,1:0000000011101 23,1:0000000011110 22,1:0000000011111 0,31:00000000010000 0,30:00000000010001 0,29:00000000010010 0,28:00000000010011 0,27:00000000010100 0,26:00000000010101 0,25:00000000010110 0,24:00000000010111 0,23:00000000011000 0,22:00000000011001 0,21:00000000011010 0,20:00000000011011 0,19:00000000011100 0,18:00000000011101 0,17:00000000011110 0,16:00000000011111 0,40:000000000010000 0,39:000000000010001 0,38:000000000010010 0,37:000000000010011 0,36:000000000010100 0,35:000000000010101 0,34:000000000010110 0,33:000000000010111 0,32:000000000011000 1,14:000000000011001 1,13:000000000011010 1,12:000000000011011 1,11:000000000011100 1,10:000000000011101 1,9:000000000011110 1,8:000000000011111 1,18:0000000000010000 1,17:0000000000010001 1,16:0000000000010010 1,15:0000000000010011 6,3:0000000000010100 16,2:0000000000010101 15,2:0000000000010110 14,2:0000000000010111 13,2:0000000000011000 12,2:0000000000011001 11,2:0000000000011010 31,1:0000000000011011 30,1:0000000000011100 29,1:0000000000011101 28,1:0000000000011110 27,1:0000000000011111".split())}
AC = re.compile('000001[01]{16}|(?:'+'|'.join(VLC.values())+')[01]')
DC = [('00','01','10','110','1110','11110','111110','1111110','11111110'),
      ('100','00','01','101','110','1110','11110','111110','1111110')]
Q = [2,16,19,22,26,27,29,34,16,16,22,24,27,29,34,37,
     19,22,26,27,29,34,34,38,22,22,26,27,29,34,37,40,
     22,26,27,29,32,35,40,48,26,27,29,32,35,40,48,58,
     26,27,29,34,38,46,56,69,27,29,35,38,46,56,69,83]
Z = sorted(range(64),key=lambda i:(i//8+i%8,i if (i//8+i%8)%2 else -i))
C = [[math.cos((2*x+1)*u*math.pi/16)*(.5 if u else .5/math.sqrt(2))
      for x in range(8)] for u in range(8)]

@lru_cache(256)
def desenhar(titulo,final):
    if not titulo.strip() or len(titulo)>42 or re.search(r"[^ A-Za-zÀ-ÖØ-öø-ÿ0-9!?,.:'’()–—-]",titulo):
        raise ValueError('Use até 42 caracteres, letras latinas e pontuação simples.')
    for size in range(27,12,-1):
        fonte=ImageFont.truetype('C:/Windows/Fonts/timesbd.ttf',size)
        a,b,c,d=fonte.getbbox(titulo)
        if c-a<=300 and d-b<=34:break
    else:raise ValueError('Título largo demais. Encurte o texto.')
    im=Image.new('L',(320,40),241 if final else 13)
    ImageDraw.Draw(im).text(((320-c-a)//2,(40-d-b)//2),titulo,30 if final else 247,font=fonte)
    return im

@lru_cache(64)
def coeficientes(titulo,final):
    im=desenhar(titulo,final)
    fundo=im.getpixel((0,0))
    resultado=[]
    for x in range(0,320,8):
        for y in range(0,40,8):
            dados=im.crop((x,y,x+8,y+8)).tobytes()
            linha=[[sum((dados[8*j+i]-fundo)*v[i] for i in range(8)) for v in C] for j in range(8)]
            resultado.append([sum(linha[j][i%8]*C[i//8][j] for j in range(8)) for i in Z])
    return resultado

def delta(d):
    n=abs(d).bit_length()
    return DC[1][n]+(format(d if d>0 else (1<<n)-1+d,'0%db'%n) if n else '')

def ler(s):
    pos=0
    ref=[0,0,0]
    blocos=[]
    for i in range(30):
        canal=min(i%6,2)
        prefixos=DC[int(canal==2)]
        n=next(j for j,p in enumerate(prefixos) if s.startswith(p,pos))
        pos+=len(prefixos[n])
        if n:
            v=int(s[pos:pos+n],2)
            ref[canal]+=v if v>=1<<(n-1) else v+1-(1<<n)
        pos+=n
        inicio=pos
        total=0
        while not s.startswith('10',pos):
            pos=AC.match(s,pos).end()
            total+=1
        pos+=2
        blocos.append((ref[canal],inicio,pos,total))
    return blocos

def codificar(coef,q,corte):
    partes=[]
    anterior=0
    for i in range(1,64):
        valor=max(-511,min(511,round(coef[i]*8/(Q[Z[i]]*q))))
        if valor and abs(coef[i])>=corte:
            zeros=i-anterior-1
            codigo=VLC.get((zeros,abs(valor)))
            partes.append(codigo+str(int(valor<0)) if codigo else '000001'+format(zeros,'06b')+format(valor&1023,'010b'))
            anterior=i
    return ''.join(partes)+'10',len(partes)

def alterar(ops,titulo,final,q,livre,fade):
    # Salva o preditor de cada coluna antes e depois da área modificada.
    cols=[ler(s) for _,_,s in ops]
    dados=coeficientes(titulo,final)
    indices={14:0,15:5,16:1,17:6,20:2,21:7,22:3,23:8,26:4,27:9}
    for corte in (3,6,10,15,22,32,46,64,96,150,256,512,1024):
        novo=[]
        extra=0
        for x,((a,b,s),bl) in enumerate(zip(ops,cols)):
            pos=bl[11][2]
            out=[s[:pos]]
            dc=bl[11][0]
            for j in range(12,30):
                val,ac,fim,num=bl[j]
                if j in indices:
                    co=dados[10*x+indices[j]]
                    if fade<10:co=[v*fade/10 for v in co]
                    val=bl[11][0]+round(co[0]/8)
                    cod,n=codificar(co,q,corte)
                    extra+=n-num
                    out.extend((delta(val-dc),cod))
                    dc=val
                elif j%6<2:out.append(s[pos:fim])
                else:
                    out.extend((delta(val-dc),s[ac:fim]))
                    dc=val
                pos=fim
            out.append(s[pos:])
            novo.append((a,b,''.join(out)))
        if sum(len(t)-len(o) for (_,_,t),(_,_,o) in zip(novo,ops))<=livre:
            return novo,extra
    raise ValueError('Sem espaço para o título '+titulo)
