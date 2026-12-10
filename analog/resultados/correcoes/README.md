# Ensaios em bancada (8 a 10 dez. 2026)

[← Resultados em bancada](../README.md) · [← Parte analógica](../../README.md)

Ensaios feitos depois da defesa, para as correções da banca, seguindo as etapas 1 e 2.1 do
[roteiro](ROTEIRO.md) (8 dez.), com a resposta do filtro de reconstrução medida na placa (9 dez.)
e com o seno na saída da placa de 100 Hz a 250 kHz (9 dez.). O TCC trata destas medidas na Seção 4.6,
"Ensaios em bancada": "Alimentação, referência e transferência estática", "Resposta em frequência do
filtro de reconstrução" e "Saída do gerador". O circuito ensaiado é o da placa com os valores
montados, com a saída tomada do seguidor U1D no conector J7.

**Instrumentos:**
- multímetro de bancada Minipa MDM-8145A (True RMS), faixa de 40 V nas fotos;
- osciloscópio Tektronix TBS1102B, com pontas em 1X;
- fontes Instrutherm FA-3030: os dois canais de uma unidade deram ±15 V; um canal de uma segunda
  unidade deu os +10 V da referência;
- gerador de funções Politerm POL-40MAX (DDS, até 25 MHz), ligado à entrada do filtro da placa em 9 dez.;
- programa [osklink](../../../ferramentas/osklink) (cópia no repositório), que leu as capturas do
  osciloscópio pela USB na resposta do filtro e calculou o lock-in (`bode.py`).

## Pastas

| Pasta | Etapa | Conteúdo |
|---|---|---|
| [`01_alimentacao/`](01_alimentacao) | 1 | Fotos `1.jpeg` a `12.jpeg` do multímetro e das fontes (lista abaixo) |
| [`02_estatico/codigo_N/`](02_estatico) | 2.1 | Código N parado (N = 0, 1, 64, 127, 128, 192, 254 e 255), com a forma arbitrária carregada com `fpga/lut/teste_dc_N.txt`. `diff.jpeg`: foto do multímetro na saída do subtrator. `F000xCH1.CSV`: pino 2 do DAC (Ī<sub>OUT</sub>). `F000xCH2.CSV`: pino 4 do DAC (I<sub>OUT</sub>). `F000xTEK.JPG`: tela. `F000xTEK.SET`: configuração do osciloscópio |
| [`02_evento_2.2/`](02_evento_2.2) | 2.2 | Seno de 1 kHz, pino 4 do DAC (CH1) e saída do subtrator (CH2) a 1 µs/div e 500 ns/div (`sample_less_zoom`, `sample_zoom`, `average`). Não usado no TCC |
| [`03_filtro/`](03_filtro) | 9 dez. | Resposta em frequência do filtro de reconstrução da placa (390 Ω, 2,2 nF, U1B do TL074). `ensaio_2026-12-09_15-54-58.txt`: capturas brutas do [osklink](../../../ferramentas/osklink) (`sample.py`), 30 frequências de 1 a 300 kHz, cada uma com um bloco `# Frequencia: <f> Hz (CH1)` (entrada) e outro `(CH2)` (saída), seguidos de linhas `tempo (s),tensão (V);`. `_bode.csv`: resultado do lock-in (`bode.py` do osklink: f, A1, A2 em V de pico, mag_db, phase_deg, ciclos usados, fração cortada pela tela em cada canal, qualidade do ajuste senoidal, suspeito). `filtro_medido_x_ltspice.csv/.pdf/.png` e `comparar_filtro.py`: comparação com a simulação `.ac` (`../../../simulation/resultados/filtro_ac.txt`) |
| [`04_saida/ALL000n/`](04_saida) | 9 dez. | Seno na saída da placa (J7), de 100 Hz a 250 kHz (lista abaixo). `F000nCH1.CSV`: pontos do CH1. `F000nTEK.SET`: configuração. `F000nTEK.BMP`: tela, com a leitura do contador |

Os CSV das pastas `02_*` e `04_saida` são os do Save All do TBS1102B: metadados nas colunas 1 e 2;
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

I<sub>REF</sub> = 10,140 V / 5 kΩ = 2,028 mA, com o valor nominal de R2.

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

## Resposta em frequência do filtro (9 dez. 2026)

Filtro de reconstrução da própria placa (R7 = R9 = 390 Ω, C1 = C2 = 2,2 nF, U1B do TL074), com a
saída do subtrator desligada do filtro e o POL-40MAX ligado diretamente à entrada, no R7; seno de cerca
de 10 Vpp; 30 frequências em escala logarítmica de 1 a 300 kHz; CH1 na entrada e CH2 na saída do U1B, capturados pelo programa [osklink](../../../ferramentas/osklink) e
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

## Saída do gerador (9 dez. 2026)

Seno na saída da placa (conector J7), com VR1 ajustado para cerca de 1,96 Vpp em baixa frequência.
Osciloscópio TBS1102B: só o CH1, ponta 1X, acoplamento AC, *Sample*, sem limitação de banda, uma
captura por frequência (duas em 1 kHz). As escalas verticais são de ajuste fino (fora da sequência
1-2-5), e o seu ganho não foi calibrado. As telas indicam 10 dez. porque o relógio do osciloscópio
estava um dia adiantado. A frequência é a leitura do contador em cada tela.

| Pasta | Pedida | Contador (Hz) | Escala (V/div) | Períodos | V<sub>pp</sub> (V) | Resposta (dB) | Filtro calculado (dB) | THD 2ª–15ª (dBc) | SINAD (dB) |
|---|---|---|---|---|---|---|---|---|---|
| `ALL0001` | 100 Hz | 99,9975 | 0,32 | 2,5 | 1,958 | 0,00 | 0,00 | −47,1 | 36,6 |
| `ALL0000` | 1 kHz | 1 000,01 | 0,32 | 10 | 1,959 | referência | 0,00 | −46,4 | 36,6 |
| `ALL0002` | 1 kHz | 1 000,01 | 0,32 | 5 | 1,959 | 0,00 | 0,00 | −46,1 | 36,6 |
| `ALL0003` | 10 kHz | 10 000,0 | 0,32 | 10 | 1,946 | −0,05 | −0,03 | −46,4 | 32,5 |
| `ALL0004` | 50 kHz | 50 000,4 | 0,32 | 12,5 | 1,798 | −0,74 | −0,61 | −47,8 | 31,7 |
| `ALL0005` | 100 kHz | 100 000 | 0,32 | 5 | 1,554 | −2,01 | −2,22 | −46,4 | 30,2 |
| `ALL0006` | 150 kHz | 150 001 | 0,194 | 3,75 | 1,149 | −4,63 | −4,37 | −46,3 | 37,4 |
| `ALL0007` | 200 kHz | 200 001 | 0,13 | 5 | 0,818 | −7,58 | −6,70 | −46,6 | 35,3 |
| `ALL0008` | 250 kHz | 250 001 | 0,091 | 2,5 | 0,605 | −10,20 | −8,99 | −45,3 | 36,5 |

- **Ajuste:** nível DC, fundamental e harmônicas até a 15ª, com a frequência fixada na leitura do
  contador, porque três capturas têm menos de cinco períodos. Procurando a frequência a ±2 % da
  pedida, a amplitude, a THD e a SINAD mudam no máximo 0,05 dB. A resposta é a V<sub>pp</sub> em
  relação à de `ALL0000`; o filtro calculado é o Sallen-Key de 390 Ω e 2,2 nF.
- **Frequência:** o contador ficou de −9,3 a +11,7 ppm da frequência gerada (M·f<sub>clk</sub>/2³²),
  dentro da exatidão típica de ±51 ppm. A frequência fica confirmada na saída da placa até 250 kHz.
- **Resposta:** até 100 kHz, a saída acompanha o filtro (diferença de −0,13 a +0,20 dB em relação ao
  calculado; o filtro medido, interpolado, dá −0,05, −0,64 e −2,19 dB em 10, 50 e 100 kHz). A partir
  de 150 kHz, a saída cai 0,26, 0,89 e 1,21 dB a mais que o calculado e 0,42, 1,15 e 1,43 dB a mais
  que o medido (150, 200 e 250 kHz). As causas não foram separadas: banda dos estágios de ganho e de
  saída, que não entram na medida do filtro, e ganho das escalas finas, não calibradas, que mudaram
  nessas três capturas. A retenção de ordem zero tira menos de 0,01 dB em 250 kHz.
- **THD e SINAD limitadas pelo osciloscópio:** a THD (−45,3 a −47,8 dBc) não tem tendência com a
  frequência. O resíduo que limita a SINAD não é constante em mV, como seria um ruído da placa: 10 a
  17 mV eficazes a 0,32 V/div e 5,5, 5,0 e 3,2 mV a 0,194, 0,13 e 0,091 V/div, sempre cerca de 0,03
  a 0,05 divisão. A escala foi reduzida junto com a amplitude (o seno ocupou de 4,9 a 6,6 divisões
  em todas as capturas), por isso a SINAD não caiu. Um ruído da própria placa não passa, portanto, de
  cerca de 3 mV. A simulação prevê −70,3 dBc e 57,7 dB em 1 kHz, fora do alcance desse instrumento.
- **Falta:** medir a saída com um analisador de espectro (SFDR, harmônicas e imagens abaixo do piso
  do osciloscópio).

## Conclusão

- O DAC0800 e o subtrator funcionam como projetados, com os resistores de 499 Ω e I<sub>REF</sub>
  medida de 2,03 mA (etapas 1 e 2.1).
- O filtro de reconstrução da placa tem −3 dB em 121,7 kHz (119,4 kHz calculados) e segue a simulação
  a menos de 0,05 dB até cerca de 90 kHz.
- A saída da placa foi medida de 100 Hz a 250 kHz, com a frequência dentro de ±12 ppm e a resposta
  do filtro até 100 kHz. A THD (cerca de −46 dBc) e a SINAD (30 a 37 dB) medidas são as do
  osciloscópio de 8 bits.
- Falta: a medida com analisador de espectro. Os resistores não serão medidos um a um (etapa 7, por
  decisão do autor): os valores são os informados da montagem.

## Figuras

O script [`docs/gerar_figuras_tcc.py`](../../../docs/gerar_figuras_tcc.py) (função `correcoes()`)
desenha `bancada_estatico.pdf`, a partir das leituras do multímetro da etapa 2.1,
`filtro_medido.pdf`, a partir de `03_filtro/ensaio_2026-12-09_15-54-58_bode.csv` e da simulação
`.ac` do filtro, e `bancada_saida.pdf`, a partir dos CSV de `04_saida` e do mesmo `_bode.csv`, e
imprime os números citados acima.
