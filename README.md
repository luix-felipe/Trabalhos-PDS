# Projeto PDS - Remocao de ruidos em audio e imagem

Este workspace organiza um projeto de Processamento Digital de Sinais baseado no laboratorio PDS 02.

O objetivo e demonstrar como identificar ruidos no dominio da frequencia, projetar filtros digitais e comparar os sinais antes e depois da filtragem.

## Projeto escolhido

**Sistema de reducao de ruidos em sinais de audio e imagem usando filtros digitais.**

O projeto usa quatro partes:

- Questao 1: filtro FIR rejeita-faixa em audio.
- Questao 2: filtro IIR Butterworth rejeita-faixa em audio.
- Questao 3: filtro notch IIR em audio.
- Questao 5: filtro notch direcional em imagem no dominio da frequencia.

Esse escopo e factivel porque todos os arquivos de entrada necessarios ja estao no workspace e os scripts geram graficos e arquivos de saida automaticamente.

## Como preparar o ambiente

No Windows PowerShell, dentro da pasta do projeto:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Se a `.venv` nao existir:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Como executar tudo

Pelo PowerShell:

```powershell
.\executar_questoes.ps1
```

Ou pelo Prompt de Comando:

```bat
executar_questoes.bat
```

Os executores usam padroes `Quest* 1`, `Quest* 2`, `Quest* 3` e `Quest* 5`, evitando erro por causa do acento no nome das pastas.

## Resultados gerados

### Questao 1 - FIR

Entrada:

- `Quest* 1/Sound_Ruido_01.wav`

Saidas:

- `Quest* 1/Sound_Filtrado.wav`
- `Quest* 1/filtro_fir_resultados.png`

Resumo tecnico:

- ruido em torno de 7 kHz;
- filtro FIR rejeita-faixa;
- atenuacao minima especificada: 50 dB;
- faixa de rejeicao usada: 6 kHz a 8 kHz.

### Questao 2 - IIR Butterworth

Entrada:

- `Quest* 2/Sound_Ruido_02.wav`

Saidas:

- `Quest* 2/Sound_Filtrado_IIR.wav`
- `Quest* 2/filtro_iir_resultados.png`

Resumo tecnico:

- ruido em torno de 12 kHz;
- filtro IIR Butterworth rejeita-faixa;
- uso de secoes de segunda ordem para estabilidade numerica;
- aplicacao com `sosfiltfilt` para evitar atraso de fase.

### Questao 3 - Notch IIR

Entrada:

- `Quest* 3/Sound_Ruido_03.wav`

Saidas:

- `Quest* 3/Sound_Filtrado_Notch.wav`
- `Quest* 3/filtro_notch_resultados.png`

Resumo tecnico:

- ruido em torno de 400 Hz;
- filtro notch IIR;
- fator de qualidade `Q = 10`;
- largura de banda aproximada de 40 Hz.

### Questao 5 - Listras em imagem

Entrada:

- `Quest* 5/imagem_listras.png`

Saidas:

- `Quest* 5/imagem_listras_filtrada.png`
- `Quest* 5/filtro_listras_resultados.png`
- `Quest* 5/resultados_variacoes/comparacao_variacoes.png`
- `Quest* 5/resultados_variacoes/resumo_variacoes.csv`

Resumo tecnico:

- a imagem e tratada como um sinal bidimensional;
- a FFT 2D mostra o padrao periodico das listras;
- uma mascara notch direcional reduz as componentes associadas as listras;
- o centro da FFT e preservado para manter brilho medio e formas suaves.

## Como explicar em poucas palavras

O ruido tonal aparece como um pico no espectro de frequencias. Por isso, primeiro analisamos o sinal no dominio da frequencia, depois projetamos um filtro que rejeita a faixa onde o ruido esta concentrado. Nos audios foram usados filtros FIR, IIR Butterworth e notch. Na imagem, foi usada uma mascara no dominio da frequencia para reduzir as listras.

## Arquivos de apoio

- `PROJETO_CERTIFICADO_PDS.md`: proposta completa, cronograma e justificativa do escopo.
- `ROTEIRO_APRESENTACAO.md`: fala curta para apresentar o projeto.
- `laboratorio_pds_02.ipynb`: notebook de estudo e experimentacao.
