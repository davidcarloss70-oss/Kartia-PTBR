# Kartia – The Word of Fate | PT-BR · Beta 0.2

Tradução de fãs da edição americana de PlayStation **SLUS-00631**. Projeto de [davidcarloss70-oss](https://github.com/davidcarloss70-oss). Tradução inicial assistida por modelo local inglês–português, com adaptação, revisão parcial e programação pelo ChatGPT/Codex.

![Iniciar e Continuar](Capturas/00-Titulo.png) ![Rota de Toxa](Capturas/09-Toxa.png)

## Como jogar

1. Faça uma cópia do seu arquivo BIN americano original. Confira o SHA-256 abaixo.
2. Baixe o [patch PPF3](https://github.com/davidcarloss70-oss/Kartia-PTBR/raw/refs/heads/main/Patches/Kartia-PTBR.ppf) e aplique uma única vez à cópia do BIN com um programa compatível com PPF3.
3. Use uma cópia do CUE que aponte para o BIN modificado. Abra esse CUE no emulador e inicie sem carregar um estado antigo. O aviso “Antes de jogar” e as opções “Iniciar” e “Continuar” identificam esta versão.

- SHA-256 do BIN original `e220c330b1497afa1143fb00cd63186e236c784503aca18827395359ed6a8fbc`
- SHA-256 do BIN com a beta `dbd17cad2b6b8305f61604fdac3aba52c8bcc652ad237c5a7b503a8c8bfd84fd`

## Conteúdo e limites

O compilador processa 225 blocos das campanhas de Toxa e Lacryma e 73 de batalhas, tutoriais e arena. São 19.671 entradas contando nomes, repetições, linhas vazias e quebras. Os blocos duplicados do disco são atualizados juntos. A contagem não representa uma porcentagem de conclusão.

Também foram trabalhados 166 trechos narrativos, 245 registros de interface, comandos, objetivos e salvamento, 36 cartões de tempo e lugar, o aviso de som, o menu inicial, o prólogo e a seleção de protagonista.

**A revisão está em andamento.** Ainda há inglês em títulos gráficos de capítulos, nomes de itens e magias e partes da interface. Podem ocorrer traduções literais, falas incompletas, problemas de concordância e termos inconsistentes. A fonte reutiliza símbolos para representar 14 letras acentuadas. Outros acentos podem faltar. Conferir os símbolos, as cores e as posições dos ícones nos tutoriais.

A abertura e o início das duas rotas foram testados no PCSX ReARMed, até as cenas de Garum e Rimzan. Campanhas completas, batalhas, tutoriais, finais e salvamento ainda precisam de testes. Ao relatar um erro, inclua a rota, o capítulo, o emulador e uma captura.

## Editar e compilar no Windows

Use Python 3.11, Pillow e as fontes Times New Roman do Windows. Coloque o arquivo original em `ROM/Kartia - The Word of Fate (USA).bin`. A pasta ROM é local e deve ser criada após clonar o repositório.

```powershell
python -m pip install Pillow
python Ferramentas/montar.py
python Ferramentas/verificar.py
```

A montagem substitui os arquivos gerados em Edicoes e Patches, recalcula EDC/ECC dos setores alterados e produz o BIN, CUE e PPF. A verificação compara o resultado da aplicação do PPF3 à cópia gerada.

Edite os arquivos UTF-8 de Textos sem mudar a quantidade de linhas de cada bloco. 0000.txt e 0104.txt contêm as duas primeiras cenas. As demais estão em cenas.json, por arquivo e índice de bloco. Preserve os códigos de cor dos tutoriais. menus.json usa deslocamentos fixos. Em locais.txt a barra vertical separa linhas. relatos.json contém os textos de transição. O repositório não inclui o disco do jogo.
