# Projeto recomendado para entrega - PDS

## Observacao sobre datas

No ambiente atual, a data e 23/06/2026. O enunciado `laboratorio-pds-02-2026-1.docx` informa apresentacao ate 22/06/2026 e avaliacao final em 23/06/2026. Como o prazo citado por voce foi 29/06/2026, este plano assume que a entrega/certificado pode ser finalizada ate 29/06/2026.

## Titulo

Sistema de reducao de ruidos em sinais de audio e imagem usando filtros digitais

## Ideia central

Criar uma entrega integrada a partir do que ja existe no workspace: filtros digitais para remover tons indesejados em audios e listras em imagens. O projeto demonstra o fluxo completo de Processamento Digital de Sinais:

1. carregar um sinal com ruido;
2. analisar o espectro;
3. projetar um filtro adequado;
4. aplicar o filtro;
5. comparar antes e depois;
6. gerar arquivos finais para demonstracao.

## Por que este projeto e factivel

- O workspace ja possui scripts funcionais para as questoes 1, 2, 3 e 5.
- Os dados necessarios ja estao presentes: arquivos `.wav` e `imagem_listras.png`.
- Os scripts ja geram graficos e arquivos filtrados.
- O nivel tecnico fica coerente com o curso: FFT, espectro, filtros FIR, IIR, notch e filtragem em imagem.
- Evita um escopo arriscado, como microcontrolador, sensor fisico e ventoinha, que exigiria hardware, montagem, depuracao e mais tempo.

## Escopo recomendado

### Parte 1 - Audio com filtro FIR

Arquivo: `Questao 1/Sound_Ruido_01.wav`

Objetivo: remover um tom de ruido em torno de 7 kHz usando filtro FIR rejeita-faixa.

Entregas:

- resposta em frequencia do filtro;
- espectro do audio com ruido;
- espectro do audio filtrado;
- arquivo `Sound_Filtrado.wav`.

### Parte 2 - Audio com filtro IIR Butterworth

Arquivo: `Questao 2/Sound_Ruido_02.wav`

Objetivo: remover um tom de ruido em torno de 12 kHz usando filtro IIR Butterworth rejeita-faixa.

Entregas:

- resposta em frequencia do filtro;
- espectro do audio com ruido;
- espectro do audio filtrado;
- arquivo `Sound_Filtrado_IIR.wav`.

### Parte 3 - Audio com filtro notch

Arquivo: `Questao 3/Sound_Ruido_03.wav`

Objetivo: remover um tom de ruido em torno de 400 Hz usando filtro notch IIR.

Entregas:

- resposta em frequencia do notch;
- espectro do audio com ruido;
- espectro do audio filtrado;
- arquivo `Sound_Filtrado_Notch.wav`.

### Parte 4 - Imagem com ruido de listras

Arquivo: `Questao 5/imagem_listras.png`

Objetivo: remover listras horizontais usando uma mascara notch no dominio da frequencia.

Entregas:

- imagem original com ruido;
- espectro 2D da imagem;
- mascara do filtro;
- imagem filtrada;
- comparacao de variacoes de parametros.

## O que fica fora do escopo

- Projeto com microcontrolador, LM35 e ventoinha.
- Criar filtros para arquivos que nao estao no workspace, como `Sound_Ruido_04.wav`, `imagem_sal_pimenta.png` ou `imagem_ruido.png`.
- Interface grafica.
- Slides sofisticados. O enunciado diz que a apresentacao consiste em executar os scripts e explicar o procedimento.

## Entrega final sugerida

Organizar a entrega com estes itens:

- `README.md` explicando o projeto e como executar;
- scripts finais das questoes 1, 2, 3 e 5;
- imagens `.png` geradas pelos scripts;
- audios filtrados `.wav`;
- um roteiro curto de apresentacao;
- opcional: notebook `laboratorio_pds_02.ipynb` como material de estudo.

## Cronograma acelerado ate 29/06/2026

### 23/06/2026

- Conferir o workspace.
- Validar que os scripts executam.
- Definir o projeto integrado.

### 24/06/2026

- Criar ou revisar o `README.md`.
- Padronizar explicacoes: FFT, FIR, IIR, notch e mascara no dominio da frequencia.
- Garantir que todos os caminhos funcionem no Windows.

### 25/06/2026

- Melhorar o notebook ou gerar um roteiro de apresentacao.
- Separar os resultados principais em uma pasta de entrega.
- Escrever explicacoes simples para cada grafico.

### 26/06/2026

- Rodar tudo do zero.
- Conferir se os arquivos de saida foram gerados.
- Testar a fala da apresentacao.

### 27/06/2026

- Treinar a explicacao tecnica.
- Preparar respostas para perguntas provaveis do professor.
- Ajustar graficos/legendas, se necessario.

### 28/06/2026

- Revisao final.
- Criar pacote de entrega.
- Fazer uma simulacao completa: executar scripts e explicar resultados.

### 29/06/2026

- Entrega/apresentacao.

## Roteiro simples de apresentacao

1. "Meu projeto aplica filtros digitais para remover ruidos de audios e imagens."
2. "Primeiro analiso o sinal no dominio da frequencia, porque tons e padroes periodicos aparecem como picos no espectro."
3. "Para os audios, usei filtros rejeita-faixa: FIR, IIR Butterworth e notch."
4. "O FIR tem resposta finita ao impulso e foi projetado para atenuar a faixa em torno do tom de ruido."
5. "O IIR Butterworth atinge grande atenuacao com ordem menor, mas precisa de cuidado numerico; por isso usei segunda ordem em cascata."
6. "O notch e indicado quando o ruido esta concentrado em uma frequencia bem especifica."
7. "Na imagem, as listras horizontais aparecem no espectro 2D; por isso apliquei uma mascara notch direcional."
8. "Depois de filtrar, comparo o espectro antes e depois e gero os arquivos finais."

## Conceitos que voce precisa dominar minimamente

- Sinal no tempo versus sinal na frequencia.
- FFT como ferramenta para enxergar frequencias dominantes.
- Decibel como escala logaritmica de magnitude.
- Filtro FIR: mais estavel e intuitivo, normalmente com ordem maior.
- Filtro IIR: pode ser mais eficiente, mas exige cuidado com estabilidade/numerica.
- Filtro notch: remove uma frequencia especifica.
- Imagem como sinal 2D.
- Mascara no dominio da frequencia.

## Perguntas provaveis e respostas curtas

### Por que usar FFT?

Porque o ruido tonal aparece como pico no dominio da frequencia, facilitando identificar onde o filtro deve atuar.

### Por que rejeita-faixa?

Porque o objetivo e remover uma faixa estreita de frequencias sem eliminar todo o restante do sinal.

### Qual a diferenca entre FIR e IIR?

O FIR usa apenas amostras atuais/passadas da entrada e tende a ser mais simples de controlar. O IIR tambem usa realimentacao, podendo obter transicoes mais fortes com menor ordem.

### Por que usar notch?

Porque o ruido da questao 3 esta concentrado em uma frequencia especifica, entao um notch remove esse tom de forma direta.

### Por que preservar o centro da FFT na imagem?

Porque o centro contem componentes de baixa frequencia, como brilho medio e formas suaves. Remover essa regiao degradaria muito a imagem.

## Proximo passo recomendado

Criar um `README.md` curto e um roteiro de apresentacao a partir deste plano. Depois, rodar todos os scripts e deixar a pasta de entrega pronta.
