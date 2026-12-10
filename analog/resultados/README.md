# Resultados em bancada

[← Parte analógica](../README.md) · [← Início](../../README.md)

Capturas do osciloscópio dos ensaios da placa analógica com o código final do FPGA, feitos em
5 de outubro de 2026, ainda com o chip de amplificadores original. A frequência e a forma de onda foram escolhidas pela [GUI](../../GUI/README.md).
Os mesmos dados estão no TCC, na seção "Ensaios em bancada" e no Apêndice C.

As medidas complementares de 8 e 9 de dezembro de 2026 (alimentação, corrente de referência,
transferência estática, um evento perto do meio da escala, a origem da distorção, a resposta em
frequência do filtro e a saída da placa medida de 100 Hz a 250 kHz depois da troca do chip) estão
em [`correcoes/`](correcoes/README.md). Os dados desta pasta ficam como o registro da placa com o
chip original.

## Pontos de medida

| Pasta | Ponto da placa |
|---|---|
| [`AB/`](AB) | Saída do seguidor U1D, onde ficava o estágio classe AB (retirado). É hoje a saída da placa. VR1 ajustado para cerca de 0,67 V de pico a pico. |
| [`subtrator/`](subtrator) | Saída do amplificador de diferenças U1A, o conversor corrente-tensão logo após o DAC0800. |

**Condições:**
- **Osciloscópio:** Tektronix TBS1102B (100 MHz, 2 GS/s, 8 bits), em modo *sample* e com acoplamento AC. Cada captura no tempo tem 2500 pontos. As FFT são calculadas pelo osciloscópio sobre 2048 amostras, com janela retangular, e exportadas como 1024 raias, de 0 à metade da taxa de amostragem, em dBV (dB em relação a 1 V eficaz). A taxa de amostragem real de cada FFT é o intervalo entre raias do CSV vezes 2048; a tela mostra o valor nominal arredondado.
- **Placa:** sem o estágio classe AB, e com um capacitor de 460 pF em paralelo com R6 (realimentação do U1A), posto como teste para atenuar os picos de chaveamento do DAC. Com R6 = 499 Ω, o polo fica em 693 kHz; como só a corrente de Ī<sub>OUT</sub> passa por R6, ele age sobre metade do sinal: −0,07 dB em 100 kHz e −0,43 dB em 262 kHz na saída do subtrator, sem efeito nas frequências medidas.
- **Bit 2:** a linha do bit 2 do barramento, aberta no cabo junto ao JP5 (ver [Teste dos pesos dos bits](#teste-dos-pesos-dos-bits)), foi consertada antes destas medidas.
- **Data:** o relógio do osciloscópio estava um dia adiantado; as telas mostram 6 de outubro.

## Arquivos

Cada medida tem uma pasta com três arquivos de mesmo nome:

| Arquivo | Conteúdo |
|---|---|
| `<medida>.png` | Tela do osciloscópio (o BMP original convertido para PNG, sem perdas) |
| `<medida>.csv` | Pontos do canal 1. Metadados nas colunas 1 e 2; nas colunas 4 e 5, tempo (s) e tensão (V), ou frequência (Hz) e dB nas FFT |
| `<medida>.set` | Configuração do osciloscópio (pode ser recarregada nele) |

| Medida | O que é | Escala | Original no osciloscópio |
|---|---|---|---|
| `AB/seno_10Hz` | seno de 10 Hz | 100 mV/div, 25 ms/div | `F0000` |
| `AB/seno_100Hz` | seno de 100 Hz | 100 mV/div, 2,5 ms/div | `F0001` |
| `AB/seno_1kHz` | seno de 1 kHz | 100 mV/div, 500 µs/div | `F0002` |
| `AB/seno_10kHz` | seno de 10 kHz | 100 mV/div, 50 µs/div | `F0003` |
| `AB/rampa_100Hz` | onda triangular de 100 Hz | 100 mV/div, 2,5 ms/div | `F0004` |
| `AB/sinc_100Hz` | sinc de 100 Hz | 100 mV/div, 2,5 ms/div | `F0005` |
| `AB/ecg_100Hz` | forma arbitrária com o ECG, 100 Hz (dois batimentos por período) | 100 mV/div, 2,5 ms/div | `F0006` (`ecg@100Hz`) |
| `AB/fft_pico_harmonico` | FFT do seno de 100 Hz, até 2,5 kHz, a 5 050,5 S/s (a tela indica 5,00 kS/s) | 10 dB/div, 250 Hz/div (252,5 Hz/div no CSV) | `F0007` (`FFT@pico_harmonico`) |
| `AB/fft_aliasing` | FFT do seno de 100 Hz, até 50 MHz, a 100 MS/s | 10 dB/div, 5 MHz/div | `F0008` (`FFT@aliasing`) |
| `AB/fft_10kHz_subamostrado` | FFT do seno de 10 kHz amostrado a 2 525,25 S/s (a tela indica 2,50 kS/s) | 10 dB/div, 125 Hz/div (126,3 Hz/div no CSV) | `F0000` (`ALL0000`) |
| `subtrator/seno_10kHz` | seno de 10 kHz | 500 mV/div, 50 µs/div | `F0001` (`ALL0001`) |
| `subtrator/seno_20kHz` | seno de 20 kHz | 500 mV/div, 25 µs/div | `F0002` (`ALL0002`) |
| `subtrator/seno_30kHz` | seno de 30 kHz | 500 mV/div, 25 µs/div | `F0003` (`ALL0003`) |

<details>
<summary><b>Recuperação das capturas</b></summary>

<br>

O pendrive com as capturas foi retirado durante uma gravação e ficou com a FAT corrompida. Sete
pastas ficaram ilegíveis: `ecg@100Hz`, `FFT@aliasing`, `FFT@pico_harmonico`, `ALL0000` e
`ALL0001` a `ALL0003`.

O `fsck.vfat` salvou os blocos órfãos como `FSCK0000.REC` a `FSCK0027.REC`, em 7 grupos de 4: a
entrada da pasta, o CSV, o SET e o BMP. As entradas de pasta que sobraram guardam o nome, o
tamanho e a hora de gravação de cada arquivo. Com elas, os arquivos foram cortados no tamanho
original e associados à pasta certa: a entrada `..` de cada pasta aponta para `AB` ou para
`SUBTRATOR`.

As duas FFT renomeadas foram identificadas pelo conteúdo. A `FFT@pico_harmonico` é a de 0 a
2,5 kHz, e a `FFT@aliasing` é a de 0 a 50 MHz.

</details>

## Resultados

| Ponto | Pedida | Gerada pelo FPGA (Hz) | Contador do osciloscópio (Hz) | V<sub>pp</sub> (mV) | SINAD (dB) | THD (dBc) |
|---|---|---|---|---|---|---|
| Saída | 10 Hz | 9,99775 | — (abaixo do contador) | 549 | 35,6 | −50,4 |
| Saída | 100 Hz | 99,99843 | 99,9994 | 673 | 37,2 | −48,9 |
| Saída | 1 kHz | 999,99830 | 1 000,01 | 677 | 34,1 | −43,0 |
| Saída | 10 kHz | 9 999,9993 | 10 000,1 | 667 | 15,6 | −17,3 |
| Subtrator | 10 kHz | 9 999,9993 | 10 000,1 | 2 118 | 32,3 | −46,8 |
| Subtrator | 20 kHz | 19 999,9986 | 20 000,2 | 2 105 | 31,7 | −42,8 |
| Subtrator | 30 kHz | 29 999,9979 | 30 000,3 | 2 100 | 17,0 | −17,2 |

- **Frequência gerada:** é M·f<sub>clk</sub>/2³², com a palavra de sintonia M que o FPGA calcula.
- **Frequência:** todas as medidas ficaram entre 0,7 e 12 ppm acima da gerada. De 1 a 30 kHz, a resolução do contador (seis dígitos) é de 3 a 10 ppm, da ordem do próprio desvio. Em 100 Hz, a resolução é de 1 ppm, mas, com a mesma FTW, o seno, a onda triangular e a sinc ficaram 9,7, 0,7 e 8,7 ppm acima da gerada. Como o oscilador de 50 MHz da DE2-115 e a base de tempo do osciloscópio não foram medidos à parte, os dados não permitem atribuir o desvio a um ou a outro; mostram que a conversão Hz → FTW não acrescenta erro maior que cerca de 12 ppm, dentro da exatidão típica de ±51 ppm do contador do TBS1102B. Em 10 Hz, o ajuste de seno deu 9,99779 Hz, contra os 9,99775 Hz previstos: o truncamento da FTW (até 2,33 mHz) aparece nessa frequência.
- **SINAD e THD:** foram calculados a partir do CSV, ajustando a fundamental e as harmônicas até a 15ª. Até 1 kHz, a SINAD de 34 a 37 dB (ENOB de 5,4 a 5,9 bits) é limitada pelo próprio osciloscópio: a 100 mV/div, o ADC de 8 bits tem degraus de 4 mV, e isso já limita a medida a cerca de 45 dB. Os −70,3 dBc da [simulação](../README.md#resultados), calculados com o mesmo método e as mesmas harmônicas (2ª à 15ª), ficam fora do alcance desse instrumento.
- **Amplitude:** em 10 Hz, a amplitude menor vem do acoplamento AC do osciloscópio, com corte perto de 10 Hz. No subtrator, os 2,10 a 2,12 V<sub>pp</sub> são cerca de metade dos 3,97 V<sub>pp</sub> calculados com os resistores de 1 kΩ da primeira simulação. A causa são os resistores de 499 Ω montados (R3 a R6): com eles, a escala completa vale 1,99 V, e a medida estática de dezembro deu 2,018 V, com I<sub>REF</sub> = 2,03 mA ([correcoes/](correcoes/README.md)). Para o seno (códigos 1 a 255), a inclinação medida, 7,91 mV por código, prevê 2,01 V<sub>pp</sub>; os valores de outubro ficam de 4,5 a 5,4 % acima, um pouco além da exatidão de ganho do osciloscópio (±3 %); como a referência não foi medida em outubro, essa diferença restante não foi investigada.
- **Distorção nos cruzamentos por zero:** em 10 kHz, a saída se afasta do seno perto de cada cruzamento por zero, com desvios de até 92 LSB, e a THD vai a −17,3 dBc. No subtrator, o mesmo seno de 10 kHz está limpo (desvio médio abaixo de 1 LSB, THD de −46,8 dBc). O subtrator mostra outra distorção só em 30 kHz, perto do vale do seno. Os desvios da saída aparecem nos dois cruzamentos, mas só do lado abaixo do nível médio, e não crescem nas transições de 7 bits (63↔64, 191↔192). A causa, identificada em dezembro, é o chip da placa: um lote marcado TL074CN que se comporta como um amplificador de cerca de 0,45 V/µs ([correcoes/](correcoes/README.md#origem-da-distorção-9-dez-2026)). Com um TL074 do almoxarifado no lugar, a distorção sumiu, e a saída foi medida de 100 Hz a 250 kHz, com THD de cerca de −46 dBc e SINAD de 30 a 37 dB, valores limitados pelo osciloscópio ([correcoes/04_saida](correcoes/README.md#saída-com-o-tl074-substituído-9-dez-2026)).
- **Espectro até 50 MHz:** a 100 MS/s, a janela de 2048 amostras dura 20,48 µs (0,2 % do período de 100 Hz), e a raia de 0 Hz guarda o valor do seno durante a janela, e não a fundamental. Em relação à fundamental (−12,5 dBV, da amplitude ajustada na captura `seno_100Hz`), as maiores componentes estão em 1,46 MHz (−45,3 dBc) e 10,30 MHz (−45,7 dBc), de origem não identificada, cerca de 23 dB acima do limite inferior da tela (−68,5 dBc). As duas raias mais próximas de f<sub>clk</sub> = 10 MHz (9,96 e 10,01 MHz) ficam nesse limite: as imagens em f<sub>clk</sub> ± f<sub>out</sub> não aparecem com esse instrumento.
- **FFT a 2,5 kS/s nominais:** a taxa real é de 2 525,25 S/s (intervalo de 1,233 Hz entre raias × 2048). O seno de 10 kHz (10 000,1 Hz no contador) aparece rebatido em \|10 000,1 − 4 × 2 525,25\| ≈ 100,9 Hz, na raia de 101,1 Hz, e a harmônica k aparece em cerca de k × 100,9 Hz: a 3ª, a 5ª e a 6ª têm picos em 302, 504 e 605 Hz. É *aliasing* do próprio osciloscópio.

O script [`docs/gerar_figuras_tcc.py`](../../docs/gerar_figuras_tcc.py) lê estes CSV, imprime a
tabela acima e desenha as figuras de bancada do TCC (`bancada_*.pdf`).

## Telas

### Saída da placa (`AB/`)

<table>
  <tr>
    <td width="50%"><img src="AB/seno_10Hz/seno_10Hz.png" alt="Seno de 10 Hz na saída da placa"></td>
    <td width="50%"><img src="AB/seno_100Hz/seno_100Hz.png" alt="Seno de 100 Hz na saída da placa"></td>
  </tr>
  <tr>
    <td align="center"><sub>Seno de 10 Hz</sub></td>
    <td align="center"><sub>Seno de 100 Hz</sub></td>
  </tr>
  <tr>
    <td><img src="AB/seno_1kHz/seno_1kHz.png" alt="Seno de 1 kHz na saída da placa"></td>
    <td><img src="AB/seno_10kHz/seno_10kHz.png" alt="Seno de 10 kHz na saída da placa, com distorção nos cruzamentos por zero"></td>
  </tr>
  <tr>
    <td align="center"><sub>Seno de 1 kHz</sub></td>
    <td align="center"><sub>Seno de 10 kHz: distorção nos cruzamentos por zero</sub></td>
  </tr>
  <tr>
    <td><img src="AB/rampa_100Hz/rampa_100Hz.png" alt="Onda triangular de 100 Hz na saída da placa"></td>
    <td><img src="AB/sinc_100Hz/sinc_100Hz.png" alt="Sinc de 100 Hz na saída da placa"></td>
  </tr>
  <tr>
    <td align="center"><sub>Onda triangular de 100 Hz</sub></td>
    <td align="center"><sub>Sinc de 100 Hz</sub></td>
  </tr>
  <tr>
    <td><img src="AB/ecg_100Hz/ecg_100Hz.png" alt="Forma arbitrária com o ECG, 100 Hz, na saída da placa"></td>
    <td><img src="AB/fft_pico_harmonico/fft_pico_harmonico.png" alt="FFT do seno de 100 Hz até 2,5 kHz"></td>
  </tr>
  <tr>
    <td align="center"><sub>Forma arbitrária (ECG), 100 Hz: o contador mede 200 Hz (dois batimentos por período)</sub></td>
    <td align="center"><sub>FFT do seno de 100 Hz, até 2,5 kHz</sub></td>
  </tr>
  <tr>
    <td><img src="AB/fft_aliasing/fft_aliasing.png" alt="FFT do seno de 100 Hz até 50 MHz"></td>
    <td><img src="AB/fft_10kHz_subamostrado/fft_10kHz_subamostrado.png" alt="FFT do seno de 10 kHz amostrado a 2 525 S/s"></td>
  </tr>
  <tr>
    <td align="center"><sub>FFT do seno de 100 Hz, até 50 MHz</sub></td>
    <td align="center"><sub>FFT do seno de 10 kHz a 2 525 S/s (2,50 kS/s na tela): aliasing do osciloscópio</sub></td>
  </tr>
</table>

### Saída do subtrator (`subtrator/`)

<table>
  <tr>
    <td width="50%"><img src="subtrator/seno_10kHz/seno_10kHz.png" alt="Seno de 10 kHz na saída do subtrator"></td>
    <td width="50%"><img src="subtrator/seno_20kHz/seno_20kHz.png" alt="Seno de 20 kHz na saída do subtrator"></td>
  </tr>
  <tr>
    <td align="center"><sub>Seno de 10 kHz: limpo, ao contrário da saída</sub></td>
    <td align="center"><sub>Seno de 20 kHz</sub></td>
  </tr>
  <tr>
    <td><img src="subtrator/seno_30kHz/seno_30kHz.png" alt="Seno de 30 kHz na saída do subtrator, com distorção perto do vale"></td>
    <td></td>
  </tr>
  <tr>
    <td align="center"><sub>Seno de 30 kHz: distorção perto do vale</sub></td>
    <td></td>
  </tr>
</table>

## Teste dos pesos dos bits

Nos primeiros ensaios, o seno tinha um serrilhado que crescia com a frequência, e o código
antigo mostrava o mesmo efeito. Para achar a causa, foram usadas duas tabelas de teste em
[`fpga/lut/`](../../fpga/lut), carregadas na memória arbitrária pela GUI (**Arbitrária** →
**Abrir arquivo...** → **Enviar ao FPGA**):

| Tabela | Conteúdo |
|---|---|
| `teste_bits_1a4.txt` | 4 trechos; cada um alterna só um bit (1, 2, 3 e 4) em torno do código 128 |
| `teste_bits_todos.txt` | 8 trechos, um por bit (0 a 7); o do bit 7 alterna 64 ↔ 192 e serve de marcador |

Com um DAC correto, cada pulso tem o dobro da altura do anterior. O pulso do bit 2 não apareceu.
Com o DAC fora do soquete, a linha desse bit (JP5 pino 5, GPIO[4] → J1 pino 3 → DAC0800 pino 10)
não tinha nível lógico: estava aberta no cabo. Depois do conserto, as capturas acima não mostram
sinal do defeito. Agrupando o desvio pelo resto do código por 8, a diferença entre bit 2 = 1 e
bit 2 = 0 fica abaixo de 0,1 LSB, contra os 4 LSB que o defeito produziria.
