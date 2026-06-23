# Roteiro de apresentacao

## Abertura

Meu projeto mostra a aplicacao de filtros digitais para remover ruidos de audios e de uma imagem. A ideia principal e comparar o sinal antes e depois da filtragem, usando o dominio da frequencia para identificar onde o ruido aparece.

## Explicacao geral

Um sinal pode ser observado no dominio do tempo ou da frequencia. No tempo, enxergamos a forma do sinal amostra por amostra. Na frequencia, por meio da FFT, conseguimos ver quais componentes de frequencia estao mais presentes.

Quando o ruido e um tom, ele aparece como um pico no espectro. Entao o filtro e projetado para atenuar aquela frequencia ou uma faixa estreita em volta dela.

## Questao 1 - FIR

Na primeira parte, usei um filtro FIR rejeita-faixa para remover um ruido em torno de 7 kHz.

O filtro FIR foi projetado com janela de Kaiser. A vantagem dele e ser estavel e mais direto de entender, porque a saida depende de uma soma ponderada de amostras da entrada. A desvantagem e que ele pode precisar de uma ordem maior para atingir uma transicao estreita.

O grafico mostra a resposta em frequencia do filtro, o espectro do audio com ruido e o espectro depois da filtragem.

## Questao 2 - IIR Butterworth

Na segunda parte, usei um filtro IIR Butterworth rejeita-faixa para remover um ruido em torno de 12 kHz.

O IIR consegue obter uma atenuacao forte com ordem menor que um FIR equivalente. Como filtros IIR podem ter problemas numericos quando a ordem cresce, implementei em secoes de segunda ordem, usando `sos`.

Tambem usei filtragem para frente e para tras, com `sosfiltfilt`, para reduzir o atraso de fase.

## Questao 3 - Notch

Na terceira parte, usei um filtro notch para remover um tom em torno de 400 Hz.

O notch e apropriado quando o ruido esta muito concentrado em uma frequencia especifica. O parametro `Q` controla o quanto o filtro e estreito: quanto maior o `Q`, mais seletivo o filtro fica.

## Questao 5 - Imagem

Na quarta parte, trabalhei com uma imagem com listras. A imagem pode ser entendida como um sinal bidimensional. Ao aplicar FFT 2D, as listras aparecem como componentes fortes no dominio da frequencia.

Criei uma mascara notch direcional para reduzir essas componentes. O centro da FFT foi preservado porque ele contem informacoes importantes de baixa frequencia, como brilho medio e formas suaves da imagem.

## Fechamento

O resultado final mostra que a analise em frequencia ajuda a localizar ruidos periodicos e escolher o filtro adequado. Nos audios, os filtros reduzem tons especificos. Na imagem, a mascara no dominio da frequencia reduz o padrao de listras.

## Perguntas que podem aparecer

### Por que usar FFT?

Porque ela mostra as frequencias presentes no sinal. Isso facilita encontrar ruidos tonais e padroes periodicos.

### Qual a diferenca entre FIR e IIR?

O FIR nao usa realimentacao e costuma ser mais simples de controlar. O IIR usa realimentacao e pode atingir bons resultados com ordem menor, mas exige mais cuidado com estabilidade.

### Por que usar notch?

Porque o ruido estava concentrado em uma frequencia especifica.

### Por que preservar o centro da FFT da imagem?

Porque o centro carrega componentes de baixa frequencia importantes para a aparencia geral da imagem.

### Como provar que o filtro funcionou?

Comparando o espectro antes e depois. O pico do ruido fica reduzido, e os arquivos filtrados sao gerados pelos scripts.
