# Kartia – The Word of Fate | PT-BR · Beta 0.5

Tradução de fãs da edição americana de PlayStation **SLUS-00631**. Projeto de [davidcarloss70-oss](https://github.com/davidcarloss70-oss). Tradução inicial assistida por modelo local inglês–português, com adaptação, revisão parcial e programação pelo ChatGPT/Codex.

![Iniciar e Continuar](Capturas/00-Titulo.png) ![Rota de Toxa](Capturas/09-Toxa.png)

## Como jogar

1. Faça uma cópia do seu arquivo BIN americano original. Confira o SHA-256 abaixo.
2. Baixe o [patch PPF3](https://github.com/davidcarloss70-oss/Kartia-PTBR/raw/refs/heads/main/Patches/Kartia-PTBR.ppf) e aplique uma única vez à cópia do BIN com um programa compatível com PPF3.
3. Use uma cópia do CUE que aponte para o BIN modificado. Abra esse CUE no emulador e inicie sem carregar um estado antigo. O aviso “Antes de jogar” e as opções “Iniciar” e “Continuar” identificam esta versão.

- SHA-256 do BIN original `e220c330b1497afa1143fb00cd63186e236c784503aca18827395359ed6a8fbc`
- SHA-256 do BIN com a beta `392c8ebaa0f192985492a466229141a2b8e5415ef590cf8102b2a860e422f6fd`

## Conteúdo e limites

O compilador processa 225 blocos das campanhas de Toxa e Lacryma e 73 de batalhas, tutoriais e arena. São 19.671 entradas contando nomes, repetições, linhas vazias e quebras. Os blocos duplicados do disco são atualizados juntos. A contagem não representa uma porcentagem de conclusão.

A beta 0.5 inclui 166 trechos narrativos, 674 registros de interface, 285 linhas de arquivo de capítulos, 36 locais e cartões de tempo, o aviso de áudio, as opções do título, o prólogo e a escolha do protagonista. O editor soma 22.389 linhas, incluindo as tabelas de 252 itens, 100 magias e 73 unidades. Nomes próprios foram preservados e alguns termos abreviados para caber.

A beta 0.4 revisa diálogos e relatos, traduz as 36 legendas dos mapas e apresenta os títulos dos 36 capítulos e a numeração dos episódios em português. Uma faixa cobre o texto original nos vídeos.

![Capítulo 1 de Lacryma](Capturas/13-Encontro.png)

## Edição de títulos na beta 0.5

Em **Vídeos**, escolha Toxa ou Lacryma na lista pelo nome da campanha e pelo número do capítulo. Digite o título, confira a prévia, pressione Enter, salve com Ctrl+S e use **Gerar jogo e patch**. O editor ajusta o tamanho da fonte e atualiza as duas partes da animação. A prévia mostra apenas a linha editável. A compressão do vídeo pode suavizar as letras.

São 36 títulos em `Textos/capitulos.txt`. O máximo é de 42 caracteres por linha, sujeito à largura. Use o texto de referência para recuperar o título padrão. Mantenha `Ferramentas/cartelas.dat` junto ao projeto. A numeração dos capítulos e dos episódios continua fixa.

Exemplo de teste no emulador com “A última missão”. O patch distribuído mantém “Encontro”.

![Título de teste no emulador](Capturas/14-Titulo-personalizado.png)

## Editor em português

Baixe o projeto inteiro em **Code → Download ZIP**, extraia os arquivos e coloque seu BIN original em `ROM/Kartia - The Word of Fate (USA).bin`. No Windows, abra **KartiaTradutor.exe** na raiz. O executável contém Python e as bibliotecas necessárias. Mantenha as pastas Textos e Ferramentas junto ao editor. O [guia do editor](LEIA-ME.txt) explica os atalhos e as cópias de segurança.

- Pesquise por trecho, protagonista ou bloco. A comparação usa o inglês extraído da sua própria imagem.
- Edite e pressione Enter. O editor indica o espaço disponível, estima a largura das falas e confere variáveis e códigos.
- Salve com Ctrl+S. A versão anterior dos arquivos modificados fica em Backups.
- Use **Gerar jogo e patch** para reconstruir a partir do disco original e conferir o PPF.

![Cena de Lacryma](Capturas/11-Lacryma.png) ![Cena de Posha](Capturas/12-Posha.png)

## O que ainda precisa de teste

A revisão automática percorreu os registros editáveis. A revisão de sentido e de contexto foi parcial. Podem restar traduções literais, erros de gênero, abreviações e termos inconsistentes. Ainda pode haver textos em inglês fora das tabelas catalogadas. A fonte reutiliza símbolos para 14 letras acentuadas. Confira especialmente variáveis numéricas, ícones, cores e nomes nos menus e no treino.

A abertura e o começo de ambas as rotas foram testados no PCSX ReARMed. A validação técnica inclui leitura dos blocos duplicados, limites de texto, gravação com backup, reconstrução das tabelas de nomes e comparação SHA-256 entre o resultado do patch e o BIN gerado. Campanhas completas, finais, salvamento e todos os cenários de combate ainda não foram verificados. Para relatar um erro, inclua a rota, o capítulo, o emulador e uma captura.

## Editar e compilar no Windows

Use Python 3.11, Pillow e as fontes Times New Roman do Windows. Coloque o arquivo original em `ROM/Kartia - The Word of Fate (USA).bin`. A pasta ROM é local e deve ser criada após clonar o repositório.

```powershell
python -m pip install Pillow
python Ferramentas/testes.py
python Ferramentas/editor.py
python Ferramentas/montar.py
python Ferramentas/verificar.py
```

A montagem substitui os arquivos gerados em Edicoes e Patches, recalcula EDC/ECC dos setores alterados e produz o BIN, CUE e PPF. A verificação compara o resultado da aplicação do PPF3 à cópia gerada.

Edite os arquivos UTF-8 de Textos sem mudar a quantidade de linhas de cada bloco. 0000.txt e 0104.txt contêm as duas primeiras cenas. As demais estão em cenas.json, por arquivo e índice de bloco. Preserve os códigos de cor dos tutoriais. menus.json usa deslocamentos fixos. Em locais.txt a barra vertical separa linhas. relatos.json contém os textos de transição. nomes.json contém as três tabelas de nomes. O repositório não inclui o disco do jogo.

Para empacotar o editor novamente no Windows com Python 3.11 e Pillow instalados, execute a partir da raiz do projeto. O executável ficará em dist. Copie-o à raiz antes de usar.

```powershell
python -m pip install pyinstaller
python -m PyInstaller --onefile --windowed --noupx --name KartiaTradutor Ferramentas/editor.py
```
