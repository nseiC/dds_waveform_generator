# Parte analógica: do código de 8 bits à tensão

[← Voltar ao início](../README.md) · [Parte digital](../fpga/README.md) · [Interface (GUI)](../GUI/README.md) · [Roda de fase (jogo)](https://nseic.github.io/dds_waveform_generator/jogo/)

A placa analógica recebe o barramento de 8 bits do FPGA, pelo GPIO da DE2-115, e o transforma
em tensão. São cinco blocos: o DAC0800 (saída em corrente), um conversor corrente-tensão
diferencial, um filtro de reconstrução, um amplificador de ganho ajustável e o estágio de saída.
A placa foi desenhada no Altium Designer e o circuito foi simulado no LTspice.

<table>
  <tr>
    <td width="50%"><img src="figuras/PCB.jpeg" alt="Placa analógica montada, com o DAC0800, o TL074 e o potenciômetro de ganho"></td>
    <td width="50%"><img src="figuras/Output%20.jpeg" alt="Osciloscópio mostrando um seno de 100 Hz com 5,08 V pico a pico"></td>
  </tr>
  <tr>
    <td align="center"><sub>Placa montada: DAC0800 (IC1), TL074 (U1) e o potenciômetro de ganho (VR1)</sub></td>
    <td align="center"><sub>Medida de 3 set. 2026: seno de 100,0 Hz, 5,08 V pico a pico (Tektronix TDS2002B)</sub></td>
  </tr>
</table>

## Cadeia de sinal

```mermaid
flowchart LR
    FPGA["FPGA<br/>DB7..DB0, 3,3 V"] --> DAC["DAC0800<br/>IOUT e IOUTB"]
    DAC --> IV["Conversor I→V<br/>diferencial<br/>U1A"]
    IV --> LPF["Filtro de reconstrução<br/>Sallen-Key 2ª ordem<br/>U1B"]
    LPF --> GAIN["Ganho ajustável<br/>inversor com VR1<br/>U1C"]
    GAIN --> BUF["Buffer<br/>U1D"]
    BUF --> OUT(["Saída J7"])
    REF["+10 V / 5 kΩ<br/>I_REF = 2 mA"] -.-> DAC
```

A ordem acima é a da placa (esquemático `OUTPUT_GEN.SchDoc`). Na primeira simulação
(`simulation/TCC.asc`), o ganho vem antes do filtro e o potenciômetro é o resistor de entrada do
inversor, em vez de ficar na realimentação. Para sinais dentro da faixa linear, a ordem do filtro
e do ganho não muda a resposta.

## Blocos

Os valores abaixo são os da placa montada, com os designadores do esquemático
`OUTPUT_GEN.SchDoc`. A placa não foi montada com os valores da primeira simulação
(`simulation/TCC.asc`): o subtrator tem 499 Ω, e não 1 kΩ, e o filtro tem 390 Ω e 2,2 nF, e não
48 Ω e 3,3 nF. Entre parênteses, os designadores e valores dessa simulação, quando diferentes. Os
valores montados são os nominais das peças; os resistores ainda não foram medidos um a um.

### 1. DAC0800: código → corrente

DAC multiplicador de 8 bits com saídas complementares em corrente. A referência de +10 V passa
por R2 = 5 kΩ (R8 na simulação) até o pino 14; o pino 15 vai ao terra por R1 = 5 kΩ (R9). Isso fixa
a corrente de referência:

$$
I_{REF} = \frac{10\ \text{V}}{5\ \text{k}\Omega} = 2\ \text{mA} \qquad
I_{OUT} = I_{REF}\cdot\frac{\text{código}}{256} \qquad
I_{OUT} + \overline{I_{OUT}} = I_{FS} = I_{REF}\cdot\frac{255}{256} \approx 1{,}992\ \text{mA}
$$

- Com VLC = 0 V, o limiar lógico é 1,4 V: as entradas aceitam direto os 3,3 V (LVTTL) do GPIO.
- **B1 é o MSB e B8 o LSB.** Na placa, o conector J1 liga DB7 em B1 e DB0 em B8.
- Capacitor de compensação de 100 nF entre COMP e V− (na simulação).
- Medido em 8 dez. 2026: I<sub>REF</sub> = 2,028 mA pela tensão sobre R2 e 2,030 mA pela excursão
  do subtrator ([detalhes](resultados/correcoes/README.md)).

### 2. Conversor corrente-tensão diferencial

Um amplificador de diferenças (U1A) com quatro resistores de 499 Ω, R3 a R6 (1 kΩ, R4 a R7, na
primeira simulação), recebe as duas saídas do DAC. Usar as duas dobra a excursão e deixa o sinal
simétrico em torno de zero. Na placa, Ī<sub>OUT</sub> (pino 2) entra pela entrada inversora, via R3,
e I<sub>OUT</sub> (pino 4) pela não inversora, via R4, com R5 ao terra e R6 na realimentação:

$$
V_{dif} = \left(\overline{I_{OUT}} - I_{OUT}\right)\cdot 499\ \Omega
\quad\Rightarrow\quad +0{,}994\ \text{V (código 0)} \ \ \text{a} \ \ -0{,}994\ \text{V (código 255)}
$$

Cada código vale 7,8 mV. Nas simulações, as duas saídas entram na ordem inversa, e
V<sub>dif</sub> = (I<sub>OUT</sub> − Ī<sub>OUT</sub>)·R: só o sinal muda. Nos ensaios, R6 tinha
um capacitor de 460 pF em paralelo (polo em 693 kHz, sobre metade do sinal).

### 3. Filtro de reconstrução

Sallen-Key passa-baixas de ganho unitário (U1B) com R7 = R9 = 390 Ω e C1 = C2 = 2,2 nF (48 Ω e
3,3 nF, R11, R12, C3 e C4, na primeira simulação). Com resistores e capacitores iguais, Q = 0,5:
são dois polos reais na mesma frequência.

$$
f_0 = \frac{1}{2\pi R C} \approx 185{,}5\ \text{kHz} \qquad
f_{-3\,\text{dB}} = f_0\sqrt{\sqrt{2}-1} \approx 119\ \text{kHz}
$$

A figura abaixo é a do filtro da primeira simulação (f<sub>0</sub> ≈ 1,00 MHz, −3 dB em 647 kHz).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../docs/img/filtro-dark.svg">
  <img src="../docs/img/filtro-light.svg" alt="Resposta em frequência do filtro da primeira simulação: plana até centenas de kHz, −3 dB em 647 kHz e −40 dB em 10 MHz" width="100%">
</picture>

O filtro tira os degraus da saída do DAC. As imagens do sinal aparecem em torno de
f<sub>clk</sub> = 10 MHz, onde o filtro montado atenua cerca de 69 dB (40 dB no da primeira
simulação). Na maior frequência que o FPGA aceita (262 kHz), o filtro montado atenua 9,5 dB e
atrasa 109° (0,6 dB no da primeira simulação): a banda de −3 dB vai até 119 kHz. Em baixa
frequência, o atraso é 2/ω<sub>0</sub> = 1,716 µs.

**Medido (9 dez. 2026)**, em protoboard com os mesmos valores e um TL074 do almoxarifado, de 1 a
300 kHz: −3 dB em 121,7 kHz (LTspice: 119,6 kHz), −90° em 176,9 kHz (180,4 kHz), e −10,88 dB e
−122,3° em 300 kHz (−11,23 dB e −119,1°); até cerca de 90 kHz, a diferença fica entre −0,01 e
−0,05 dB e dentro de ±1° ([detalhes](resultados/correcoes/README.md#resposta-em-frequência-do-filtro-9-dez-2026)).

### 4. Ganho ajustável

Amplificador inversor (U1C) com potenciômetro de 10 kΩ. Na placa, VR1 fica na realimentação e
R10 na entrada, e o ganho é G = −R<sub>VR1</sub>/R<sub>10</sub> (valor de R10 a confirmar). Na
primeira simulação, R10 = 10 kΩ fica na realimentação e o trecho 1–2 do potenciômetro é o
resistor de entrada:

$$
G = -\frac{R_{10}}{R_{1\text{–}2}} = -\frac{10\ \text{k}\Omega}{10\ \text{k}\Omega\,(1 - \theta/180)}
\quad\Rightarrow\quad G = -1{,}2 \ \text{com}\ \theta = 30
$$

### 5. Saída

O U1D é um seguidor de tensão que entrega o sinal à saída J7.

**Chip U1:** o TL074CN montado (em soquete) é de um lote comprado que se comporta como um
amplificador de cerca de 0,45 V/µs de *slew rate* (próximo do LM324, de mesma pinagem), e não como
um TL074 (13 V/µs). Ele é a causa da distorção observada nos ensaios; a correção é trocá-lo por um
TL074 de procedência confiável ([detalhes](resultados/correcoes/README.md#origem-da-distorção-9-dez-2026)).

A placa foi desenhada com um par complementar BC847/BC857 depois do seguidor, polarizado por
dois diodos LL4148 (classe AB), para aumentar a corrente de saída. Esse estágio foi retirado por
distorção e resultados inesperados nos ensaios, e a saída passou a ser tomada do seguidor.

### Alimentação e conectores

| Conector | Sinal |
|---|---|
| J1 | Barramento de dados DB0 a DB7, vindo do GPIO da DE2-115 |
| J3, J4 | +15 V e −15 V (TL074 e DAC0800) |
| J5 | +10 V (referência do DAC) |
| J2, J6 | GND |
| J7 | Saída analógica |

## Simulação no LTspice

A pasta `simulation/` tem o front-end completo no LTspice 26, alimentado pelos códigos que a
[simulação do VHDL](../fpga/README.md#testbenches) produziu para um seno de 1 kHz. Há duas
simulações:

- a **primeira** (`TCC.asc`, outubro de 2026), com valores que não são os da placa: 1 kΩ no
  subtrator, 48 Ω e 3,3 nF no filtro, ganho antes do filtro. Os resultados dela
  (`resultados/WAVEFORMS*.txt.gz`) não são mais usados no TCC;
- a **simulação com os valores montados** (`resultados/TCC_correto.txt`, dezembro de 2026), a
  mais fiel à placa: 499 Ω no subtrator e 390 Ω e 2,2 nF no filtro. É a da Seção 4.5 do TCC. O
  esquemático correspondente ainda não está no repositório; a ordem dos estágios, o ajuste do
  potenciômetro e o modelo dos amplificadores dela estão por confirmar.

| Arquivo | Conteúdo |
|---|---|
| `TCC.asc` | Esquemático da primeira simulação: DAC0800, conversor I→V, ganho, filtro e buffer (`.tran 5m`), com os nós `DIFFERENTIAL`, `INVERTER`, `FILTERED` e `BUFFERED` |
| `TCC.net` | Netlist exportada pelo LTspice |
| `DAC0800.lib`, `DAC0800.asy` | Macromodelo comportamental do DAC0800, feito a partir do datasheet da TI (SNAS538C), e o símbolo. Vem do repositório [LTSpice-behavioral-IC-lib](https://github.com/nseiC/LTSpice-behavioral-IC-lib/tree/main/DAC0800); a pasta completa, com as 34 verificações contra o datasheet e os exemplos, está copiada em [`modelos/DAC0800/`](modelos/DAC0800/). O TCC o descreve no Apêndice D |
| `SOURCES.lib`, `sources.asy` | Subcircuito `sources`: os 8 bits (PWL), ±15 V e +10 V |
| `FONTES.asc` | Esquemático das fontes que deu origem ao subcircuito `sources` |
| `pwl/` | PWL de cada bit, código por amostra e saída de um DAC ideal; detalhes em [`pwl/LEIAME.txt`](simulation/pwl/LEIAME.txt) |
| `resultados/` | `TCC_correto.txt`: simulação com os valores montados, exportada do LTspice (tabulada, CRLF; colunas `time`, `V(differential)`, `V(filtered)`, com passo de tempo variável); as figuras da Seção 4.5 do TCC saem dela. `filtro_ac.txt`: análise `.ac` do filtro montado (1 kHz a 1 MHz, ganho em dB e fase em graus), comparada com a resposta medida. `WAVEFORMS.txt.gz` e `WAVEFORMS_FFT.txt.gz`: formas de onda e FFT da primeira simulação |

<p align="center">
  <img src="figuras/LTspice_esquematico.png" alt="Esquemático da simulação no LTspice: fontes, DAC0800, conversor corrente-tensão, ganho, filtro e buffer" width="100%">
  <br><sub>Esquemático da primeira simulação: fontes dos estímulos (U7), DAC0800 (U1), conversor I→V (U2), ganho (U3), filtro (U4) e buffer (U5)</sub>
</p>

Estímulo: f = 1000 Hz no DDS (FTW = 429 496, ou 999,9983 Hz), 50 001 amostras a 10 MHz
(5 períodos), níveis de 0 e 3,3 V com bordas de 2 ns.

<details>
<summary><b>Como rodar</b></summary>

<br>

1. Instale os modelos na pasta de bibliotecas do LTspice (`%LOCALAPPDATA%\LTspice\lib`): os
   `.asy` em `sym/` e os `.lib` em `sub/`. Foi assim que a simulação foi rodada.
2. O esquemático usa um símbolo `POTENTIOMETER` que não vem com o LTspice e não está no
   repositório. O subcircuito é este:

   ```spice
   .SUBCKT POTENTIOMETER 1 2 3
   R1 1 2 {R-(Angle/180 * R)}
   R2 2 3 {Angle/180 * R}
   .ENDS POTENTIOMETER
   ```

3. O `SOURCES.lib` aponta para os PWL por caminho absoluto
   (`C:\users\nicholas\Desktop\TCC\pwl\bitN.txt`). Ajuste para o caminho de
   `analog/simulation/pwl/` na sua máquina.
4. Abra o `TCC.asc` e rode. Leva cerca de 1 min. O ponto de operação só sai por
   *pseudo-transient* (Newton direto e *Gmin stepping* falham), o que o LTspice faz sozinho.

No Linux o LTspice roda pelo Wine, e `ltspice -b TCC.net` roda em lote. Os resultados (`.raw`
de ~78 MB, `.fft`, `.log`) não vão para o Git.

</details>

### Resultados

Simulação com os valores montados (`TCC_correto.txt`), 5 ms (cinco períodos do seno de 1 kHz
vindo do VHDL). Os números saem de [`docs/gerar_figuras_tcc.py`](../docs/gerar_figuras_tcc.py):
as duas tensões são reamostradas a 100 MS/s e ajustadas por mínimos quadrados (nível DC,
fundamental e harmônicas até a 15ª, como na bancada). Os valores calculados usam 499 Ω e
I<sub>REF</sub> = 2 mA, com a convenção de sinal da simulação.

| Grandeza | Simulado | Calculado |
|---|---|---|
| Corrente de escala completa do DAC | — | 1,992 mA |
| Conversor I→V (`V(differential)`), códigos 1 a 255 | −0,988 a +0,996 V | −0,986 a +0,994 V |
| Código 128 no conversor | +3,90 mV | I<sub>REF</sub>/256 · 499 Ω = 3,90 mV |
| Fundamental no conversor | 1,984 V de pico a pico | 1,981 V de pico a pico |
| Saída filtrada (`V(filtered)`), invertida | 1,995 V de pico a pico (−1,001 a +0,993 V) | — |
| Ganho do conversor à saída filtrada | −1,006 | depende do potenciômetro |
| Frequência | 999,998 Hz | 999,998 Hz |
| Atraso em 1 kHz entre os dois nós | 1,762 µs | 2/ω₀ = 1,716 µs (só o filtro) |

No espectro (FFT dos 5 ms reamostrados, janela de Hann, resolução de 200 Hz):

| Componente | Conversor | Saída filtrada |
|---|---|---|
| Distorção harmônica total, 2ª a 15ª (quase só ímpares, da quantização em 8 bits; maior: 9ª, −73,3 dBc) | −70,3 dBc | −70,3 dBc |
| SINAD | 49,1 dB | 57,7 dB |
| Imagens da tabela em 1024·f ± f (1,023 e 1,025 MHz), o limite de 6,02·P | −60,4 dBc | −92,1 dBc |
| Imagens do clock em 10 MHz ± 1 kHz | −92,4 dBc | −132 dBc (perto do piso numérico) |

A primeira simulação (1 kΩ, 48 Ω e 3,3 nF) dava, no conversor, ±1,99 V e, na saída, 4,760 V de
pico a pico com ganho −1,2 e atraso de 321 ns; esses números não valem para a placa montada.

## Resultados em bancada

Medidas com o código final do FPGA (5 out. 2026), na saída da placa (antes do antigo estágio
classe AB) e na saída do subtrator, logo após o DAC. As telas, os pontos em CSV e a configuração
do osciloscópio de cada medida estão em [`resultados/`](resultados/README.md). As medidas
complementares de 8 e 9 dez. 2026 (alimentação, I<sub>REF</sub>, transferência estática, um evento
perto do meio da escala, a origem da distorção e a resposta medida do filtro) estão em
[`resultados/correcoes/`](resultados/correcoes/README.md).

| Medida | Resultado |
|---|---|
| Frequência | 0,7 a 12 ppm acima da calculada pela FTW, da ordem da resolução do contador e dentro da sua exatidão típica (±51 ppm); o desvio não foi separado entre o oscilador da placa e a base de tempo do osciloscópio |
| Seno de 10 Hz a 1 kHz na saída | THD de −43 a −50 dBc e SINAD de 34 a 37 dB, limitados pelo osciloscópio de 8 bits |
| Seno de 10 kHz na saída | distorção nos cruzamentos por zero, THD de −17,3 dBc (causa: o chip U1, ver abaixo) |
| Seno de 10 kHz no subtrator | limpo, THD de −46,8 dBc |
| Espectro até 50 MHz | maiores componentes em 1,46 MHz (−45,3 dBc) e 10,30 MHz (−45,7 dBc), de origem não identificada; as imagens em torno de 10 MHz ficam abaixo do limite da tela (−68,5 dBc) |
| Amplitude no subtrator | 2,1 V<sub>pp</sub>, cerca de metade dos 3,97 V<sub>pp</sub> da primeira simulação; explicada pelos resistores de 499 Ω montados, que dão 1,99 V de escala completa (2,018 V medidos em dezembro) |
| Transferência estática (dez. 2026) | I<sub>REF</sub> = 2,03 mA; −7,91 mV por código; não linearidade integral até 0,1 LSB; offset de −3,0 mV; monotônico, inclusive em 127→128 (8,0 mV) |
| Evento perto do meio da escala (dez. 2026) | em duas fases: o pino 4 do DAC desce cerca de 0,99 V por cerca de 1 µs, com o subtrator quase parado; quando o pino 4 volta, o subtrator cai cerca de 0,52 V e volta em rampa linear de cerca de 0,45 V/µs, a assinatura de um amplificador no limite de *slew rate* |
| Origem da distorção (dez. 2026) | o chip da placa: um lote comprado marcado TL074CN que se comporta como um amplificador de cerca de 0,45 V/µs (próximo do LM324), e não como um TL074 (13 V/µs). O filtro distorce na placa e em protoboard com chips desse lote, e fica limpo com um TL074 do almoxarifado. Não é o layout. Correção: trocar o chip (em soquete) |
| Filtro de reconstrução medido (dez. 2026) | em protoboard, com um TL074 do almoxarifado: −3 dB em 121,7 kHz (119,6 kHz no LTspice); até 90 kHz, a até 0,05 dB e 1° da simulação |

<table>
  <tr>
    <td width="50%"><img src="resultados/AB/seno_10kHz/seno_10kHz.png" alt="Seno de 10 kHz na saída da placa, com distorção nos cruzamentos por zero"></td>
    <td width="50%"><img src="resultados/subtrator/seno_10kHz/seno_10kHz.png" alt="Seno de 10 kHz na saída do subtrator, sem distorção"></td>
  </tr>
  <tr>
    <td align="center"><sub>Saída da placa, 10 kHz: distorção nos cruzamentos por zero</sub></td>
    <td align="center"><sub>Saída do subtrator, 10 kHz: limpo</sub></td>
  </tr>
</table>

Antes dessas medidas, um teste com tabelas que alternam um bit de cada vez achou o bit 2 do
barramento aberto no cabo ([detalhes](resultados/README.md#teste-dos-pesos-dos-bits)).

## Placa (Altium Designer)

O projeto `layout/TCC.PrjPcb` tem dois documentos: o esquemático `OUTPUT_GEN.SchDoc` e a placa
`PCB1.PcbDoc`. As imagens abaixo são do projeto aberto no KiCad (importado do Altium).

<p align="center">
  <img src="figuras/PCB_esquematico.png" alt="Esquemático da placa: conectores, DAC0800, as quatro seções do TL074, o potenciômetro VR1 e o par BC847/BC857" width="100%">
  <br><sub>Esquemático: conectores J1 a J7, DAC0800 (IC1), as quatro seções do TL074 (U1A a U1D) e VR1. O par Q1/Q2, com D1, D2, R11 e R12, é o estágio classe AB retirado da montagem.</sub>
</p>

<table>
  <tr>
    <td width="55%"><img src="figuras/PCB_layout.png" alt="Layout da placa, com as trilhas das duas faces"></td>
    <td width="45%"><img src="figuras/PCB_3D.png" alt="Vista 3D da placa com o DAC0800, o TL074 e o potenciômetro"></td>
  </tr>
  <tr>
    <td align="center"><sub>Layout: trilhas na face superior (vermelho) e na inferior (azul), com preenchimento de cobre</sub></td>
    <td align="center"><sub>Vista 3D da placa montada</sub></td>
  </tr>
</table>

| Arquivo | Conteúdo |
|---|---|
| `TCC.PrjPcb` | Projeto do Altium |
| `OUTPUT_GEN.SchDoc` | Esquemático da placa: DAC0800LCN, TL074, VR1, conectores e o par BC847/BC857, retirado da montagem |
| `PCB1.PcbDoc` | Layout da placa fabricada |
| `Project Outputs for TCC/` | Gerbers, furação e relatórios; o pacote para fabricação é `gerber.zip` (10 ago. 2026) |
| `TL074CPWRG4.IntLib` | Biblioteca integrada do TL074 |
| `esquematico.SchDoc`, `PCB.PcbDoc` | Versões anteriores, fora do projeto |
| `History/`, `__Previews/`, `Project Logs for TCC/` | Arquivos automáticos do Altium (backups locais, prévias e logs de ECO) |
| `TCC/` | Importação do projeto no KiCad (por enquanto, só o projeto e a biblioteca de símbolos) |

O projeto também usa a biblioteca `..\bibliotecas\BIBLIOTECA_GERAL.SchLib`, que fica fora do
repositório.

<details>
<summary><b>Fotos: esquemático, bancada e ligação com a DE2-115</b></summary>

<br>

<table>
  <tr>
    <td width="50%"><img src="figuras/Schematic.jpeg" alt="Esquemático OUTPUT_GEN no Altium Designer"></td>
    <td width="50%"><img src="figuras/Setup.jpeg" alt="Bancada: DE2-115, placa analógica, fontes de alimentação e osciloscópio"></td>
  </tr>
  <tr>
    <td align="center"><sub>Esquemático <code>OUTPUT_GEN.SchDoc</code> no Altium</sub></td>
    <td align="center"><sub>Bancada: DE2-115, placa analógica, fontes de ±15 V e +10 V e osciloscópio</sub></td>
  </tr>
  <tr>
    <td><img src="figuras/Connections.jpeg" alt="Cabo flat de 8 vias ligado ao GPIO da DE2-115"></td>
    <td><img src="figuras/test.jpeg" alt="Placa analógica em teste, com as alimentações conectadas"></td>
  </tr>
  <tr>
    <td align="center"><sub>Barramento de 8 bits saindo do GPIO da DE2-115</sub></td>
    <td align="center"><sub>Placa em teste</sub></td>
  </tr>
</table>

</details>

## Referências

- Texas Instruments. *DAC0800/DAC0802 8-Bit Digital-to-Analog Converters*, SNAS538C, 2013.
- Texas Instruments. *TL07xx Low-Noise FET-Input Operational Amplifiers*.
- R. P. Sallen, E. L. Key. "A practical method of designing RC active filters". *IRE Transactions on
  Circuit Theory*, 2(1), 1955.
- Analog Devices. *MT-085: Fundamentals of Direct Digital Synthesis (DDS)*.
