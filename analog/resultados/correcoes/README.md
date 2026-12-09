# Medidas complementares (8 e 9 dez. 2026)

[← Resultados em bancada](../README.md) · [← Parte analógica](../../README.md)

Medidas feitas depois da defesa, para as correções da banca, seguindo as etapas 1, 2.1 e 2.2 do
[roteiro](ROTEIRO.md) (8 dez.) e com o filtro de reconstrução ensaiado sozinho (9 dez.). A placa é
a mesma dos ensaios de outubro, ainda com o capacitor de 460 pF em paralelo com R6 (realimentação
do subtrator U1A) e com o chip original. O TCC trata destas medidas nas seções "Alimentação,
referência e transferência estática", "Evento perto do meio da escala", "Origem da distorção" e
"Resposta em frequência do filtro de reconstrução".

**Instrumentos:**
- multímetro de bancada Minipa MDM-8145A (True RMS), faixa de 40 V nas fotos;
- osciloscópio Tektronix TBS1102B, o mesmo de outubro, com pontas em 1X;
- fontes Instrutherm FA-3030: os dois canais de uma unidade deram ±15 V; um canal de uma segunda
  unidade deu os +10 V da referência;
- gerador de funções Politerm POL-40MAX (DDS, até 25 MHz), na entrada do filtro em 9 dez.

## Pastas

| Pasta | Etapa | Conteúdo |
|---|---|---|
| [`01_alimentacao/`](01_alimentacao) | 1 | Fotos `1.jpeg` a `12.jpeg` do multímetro e das fontes (lista abaixo) |
| [`02_estatico/codigo_N/`](02_estatico) | 2.1 | Código N parado (N = 0, 1, 64, 127, 128, 192, 254 e 255), com a forma arbitrária carregada com `fpga/lut/teste_dc_N.txt`. `diff.jpeg`: foto do multímetro na saída do subtrator. `F000xCH1.CSV`: pino 2 do DAC (Ī<sub>OUT</sub>). `F000xCH2.CSV`: pino 4 do DAC (I<sub>OUT</sub>). `F000xTEK.JPG`: tela. `F000xTEK.SET`: configuração do osciloscópio |
| [`02_evento_2.2/`](02_evento_2.2) | 2.2 | Seno de 1 kHz. `F000xCH1.CSV`: pino 4 do DAC (I<sub>OUT</sub>, a rede A do LTspice). `F000xCH2.CSV`: saída do subtrator. Três capturas: `sample_less_zoom` (1 µs/div, Sample), `sample_zoom` (500 ns/div, Sample) e `average` (500 ns/div, Average 128) |
| [`03_filtro/`](03_filtro) | 9 dez. | Resposta em frequência do filtro em protoboard (390 Ω, 2,2 nF, TL074 do almoxarifado). `ensaio_2026-12-09_15-54-58.txt`: capturas brutas do osklink (CH1 = entrada, CH2 = saída), 30 frequências de 1 a 300 kHz. `_bode.csv`: resultado do lock-in (f, A1, A2, mag_db, phase_deg, ciclos, corte, qualidade do ajuste). `filtro_medido_x_ltspice.csv/.pdf/.png` e `comparar_filtro.py`: comparação com a simulação `.ac` (`../../../simulation/resultados/filtro_ac.txt`) |

Os CSV das pastas `02_*` têm o mesmo formato dos de outubro (Save All do TBS1102B): metadados nas colunas 1 e 2;
tempo (s) e tensão (V) nas colunas 4 e 5; 2500 pontos por canal. Na pasta `codigo_254`, os
arquivos são `F0001*`; nas outras de `02_estatico`, `F0000*`.

## Etapa 1: alimentação e referência

Multímetro em V DC, ponta preta no GND da placa, placa ligada.

| Foto | Ponto | Medido |
|---|---|---|
| 1 | conector J4 (−15 V) | −15,024 V |
| 2 | conector J3 (+15 V) | +14,985 V |
| 3 | conector J5 (+10 V) | +10,123 V |
| 4 | TL074, pino 4 (V+) | +14,986 V |
| 5 | TL074, pino 11 (V−) | −15,023 V |
| 6 | DAC0800, pino 3 (V−) | −15,024 V |
| 7 | DAC0800, pino 13 (V+) | +14,983 V |
| 8 | DAC0800, pino 14 (V<sub>REF+</sub>) | 2,8 mV |
| 9 | DAC0800, pino 15 (V<sub>REF−</sub>) | 3,7 mV |
| 10 | fonte principal (±15 V) | cerca de 0,01 A por canal no mostrador |
| 11 | fonte da referência (canal da direita) | 9,9 V e 0,01 A no mostrador |
| 12 | tensão sobre R2 (do +10 V ao pino 14) | 10,140 V |

I<sub>REF</sub> = 10,140 V / 5 kΩ = 2,028 mA, com o valor nominal de R2, que ainda não foi medido.

## Etapa 2.1: transferência estática

Multímetro na saída do subtrator (U1A, pino 1 do TL074). Osciloscópio em DC, 25 ms/div,
200 mV/div (CH2 em 500 mV/div nos códigos 192, 254 e 255); as colunas dos pinos são a média dos
2500 pontos de cada CSV.

| Código | Subtrator, multímetro (V) | Previsto com 499 Ω e I<sub>REF</sub> = 2 mA (V) | Pino 2, CH1 (V) | Pino 4, CH2 (V) |
|---|---|---|---|---|
| 0 | +1,0059 | +0,994 | −1,021 | +0,003 |
| 1 | +0,9981 | +0,986 | −1,022 | −0,004 |
| 64 | +0,4994 | +0,495 | −1,021 | −0,514 |
| 127 | +0,0018 | +0,004 | −1,021 | −1,015 |
| 128 | −0,0062 | −0,004 | −1,021 | −1,023 |
| 192 | −0,5134 | −0,503 | −1,023 | −1,530 |
| 254 | −1,0034 | −0,986 | −1,022 | −2,020 |
| 255 | −1,0118 | −0,994 | −1,022 | −2,027 |

- Previsto: V = R·I<sub>REF</sub>·(255 − 2n)/256, com R = 499 Ω (R3 a R6). A tensão cai quando o
  código sobe, porque Ī<sub>OUT</sub> entra pela entrada inversora do U1A e I<sub>OUT</sub> pela não
  inversora.
- Excursão do código 0 ao 255: 2,018 V (prevista: 1,988 V). Daí R·I<sub>REF</sub> = 1,013 V e, com
  499 Ω, I<sub>REF</sub> = 2,030 mA, a 0,1 % do valor da etapa 1.
- Reta pelos extremos: −7,913 mV por código. Não linearidade integral até 0,1 LSB; offset (média
  dos códigos 0 e 255) de −3,0 mV. Monotônico; degraus de 7,8 mV (0→1), 8,0 mV (127→128) e
  8,4 mV (254→255).
- Pinos do DAC: o pino 2 fica em −R·I<sub>FS</sub> ≈ −1,01 V em qualquer código, e o pino 4 em
  −2R·I<sub>OUT</sub>, de 0 a −2,02 V (valores calculados com I<sub>REF</sub> = 2,03 mA), dentro da
  exatidão de ±3 % do osciloscópio.

## Etapa 2.2: evento perto do meio da escala

O roteiro previa a ondulação de 10 MHz com código parado; na bancada, foi investigado um evento de
distorção perto do meio da escala. Configuração: seno de 1 kHz (o contador indicou 1,00001 kHz); CH1
(amarelo) no pino 4 do DAC, ponta 1X, acoplamento AC, 200 mV/div; CH2 (azul) na saída do
subtrator, ponta 1X, acoplamento DC, 500 mV/div; disparo no CH1, borda de subida, −120 mV.

O tempo é contado a partir do disparo. Antes e depois do evento, a saída do subtrator fica a menos
de 10 mV de 0 V, perto dos níveis dos códigos 127 e 128. O evento tem duas fases, uma depois da
outra:

- **Fase 1** (de cerca de −1,3 a −0,3 µs): o pino 4 desce cerca de 0,99 V, numa exponencial com
  constante de tempo de 0,15 a 0,2 µs, e fica lá por cerca de 1,0 µs. Nesse intervalo, a saída do
  subtrator quase não se move (entre cerca de +20 e −60 mV).
- **Fase 2** (a partir de cerca de −0,3 µs): o pino 4 volta rapidamente ao nível anterior e, no
  mesmo instante, a saída do subtrator cai cerca de 0,52 V; depois volta em rampa linear, a cerca
  de 0,45 V/µs, durante cerca de 1,1 µs.
- A captura em Average 128 é igual à em Sample: o evento é determinístico e síncrono com a forma
  de onda. Não é o tempo de acomodação do DAC0800 (100 a 150 ns).
- A rampa linear é a assinatura de um amplificador no limite de *slew rate*: cerca de 0,45 V/µs,
  30 vezes menos que os 13 V/µs do TL074. A causa é o chip da placa (ver abaixo).
- Com o pino 4 em acoplamento AC e sem o pino 2 na mesma captura, não dá para ver como as duas
  correntes do DAC se dividem durante a fase 1.
- **A conferir:** fora do evento, os dois canais ficam parados (menos de 1 mV/µs ao longo de
  10 µs), enquanto o seno de 1 kHz varia cerca de 6 mV/µs perto do meio da escala. Confirmar qual
  tabela estava carregada nessas capturas (o seno ou `fpga/lut/teste_degrau_127_128.txt`).

## Origem da distorção (9 dez. 2026)

- Filtro isolado na própria placa (sem DAC, sem a saída do subtrator, sem os estágios seguintes),
  excitado pelo POL-40MAX: com seno de 60 kHz e 5,88 Vpp na entrada, a saída teve 3,28 Vpp, muito
  deformada (o filtro linear daria cerca de 5,3 Vpp). A distorção cresce com a frequência e com a
  amplitude. Só há uma foto da tela.
- O mesmo filtro em protoboard distorceu com o chip da placa e com outro chip do mesmo lote de
  compra, e ficou limpo com um TL074 do almoxarifado da universidade.
- LTspice do filtro montado com a mesma entrada: amplificador de 13 V/µs → 5,35 Vpp, THD 0,001 %;
  1 V/µs → THD 1,3 %; 0,5 V/µs → 4,09 Vpp, deformada, THD 12 %. Em 10 kHz e 2 Vpp, todos limpos.
- **Causa:** o lote de chips comprado, marcado TL074CN, que se comporta como um amplificador de
  cerca de 0,45 V/µs (próximo do LM324, de mesma pinagem), e não a placa nem o layout. Isso explica a
  distorção do filtro isolado, a rampa da etapa 2.2 (U1A) e a distorção de outubro nos cruzamentos
  por zero, de um lado só do ciclo. Correção: trocar o chip da placa (em soquete) por um TL074 de
  procedência confiável e repetir os ensaios da saída. **A conferir:** se a placa já recebeu o chip
  do almoxarifado e o resultado da saída em 10 kHz.

## Resposta em frequência do filtro (9 dez. 2026)

Filtro em protoboard com os valores da placa (R7 = R9 = 390 Ω, C1 = C2 = 2,2 nF) e o TL074 do
almoxarifado; seno de cerca de 10 Vpp do POL-40MAX; 30 frequências em escala logarítmica de 1 a
300 kHz; CH1 na entrada e CH2 na saída, capturados pelo programa osklink e
demodulados por lock-in (cada captura cortada num número inteiro de períodos, DC retirado, H = CH2/CH1).
O ajuste senoidal explicou mais de 99,94 % da energia de todas as capturas, sem corte pela tela.

| Grandeza | Medido | LTspice (`.ac`) | Calculado |
|---|---|---|---|
| −3 dB | 121,7 kHz | 119,6 kHz | 119,4 kHz |
| −90° | 176,9 kHz | 180,4 kHz | 185,5 kHz (f<sub>0</sub>) |
| Em 300 kHz | −10,88 dB, −122,3° | −11,23 dB, −119,1° | — |

- Até cerca de 90 kHz: diferença de −0,01 a −0,05 dB no ganho e dentro de ±1° na fase. Perda de
  até 0,05 dB até cerca de 10 kHz.
- Acima de 100 kHz: ganho medido 0,1 a 0,34 dB acima do simulado (a escala do CH2 mudou a partir de
  ~34 kHz, sem calibração entre canais: não dá para separar esse erro da tolerância dos
  componentes); fase até 3,3° mais atrasada em 300 kHz. A curva do LTspice coincide (a menos de
  0,2°) com a de um Sallen-Key com amplificador de produto ganho-banda de 10 MHz; com os ~3 MHz do
  TL074, o atraso a mais seria de 5,4° em 300 kHz.

## Figuras

O script [`docs/gerar_figuras_tcc.py`](../../../docs/gerar_figuras_tcc.py) (função `correcoes()`)
desenha `bancada_estatico.pdf`, a partir das leituras do multímetro da etapa 2.1,
`bancada_evento.pdf`, a partir dos CSV de `02_evento_2.2/sample_zoom` e `average`, e
`filtro_medido.pdf`, a partir de `03_filtro/ensaio_2026-12-09_15-54-58_bode.csv` e da simulação
`.ac` do filtro, e imprime os números citados acima.
