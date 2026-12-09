# Roteiro de medições para as correções da banca

Medições complementares da placa analógica para a versão final do TCC (dezembro de 2026). Cada etapa indica o item da banca a que responde: **O** = Osmar Tormena Júnior, **K** = Roberto Krauss Martinez. Este roteiro passou por duas revisões independentes, uma do ponto de vista do instrumento e do procedimento e outra do circuito e dos valores esperados.

| Etapa | O que mede | Itens | Tempo |
|---|---|---|---|
| P | Preparação do osciloscópio, da fonte e do pendrive | — | 30 min |
| 0 | Identificação, fotos, origem das tensões, terra | K27, K38, K39, O28 | 15 min |
| 1 | Alimentação e corrente de referência | O32, K48 | 15 min |
| 2 | Códigos estáticos e ondulação de 10 MHz | O32, K48, K57 | 25 min |
| 3 | Resposta em frequência do filtro | K47, K36, K37, K31 | 40 min |
| 4 | Ganho, seguidor e saída até 262 kHz; outras formas | K47, O31, K56 | 25 min |
| 5 | Resposta ao degrau do filtro | K37 | 15 min |
| 6 | Distorção em 10 kHz **com** o capacitor de 460 pF | O33 | 40 min |
| 7 | Placa desligada: resistores, VR1, retirada do capacitor | K38, O28, O32 | 25 min |
| 8 | Distorção em 10 kHz **sem** o capacitor | O28, K45, O33 | 25 min |
| 9 | Carga e impedância de saída | K35 | 30 min |
| 10 | Ruído e teto do osciloscópio nas condições de outubro | K57 | 20 min |

**Total realista: 4h30 a 5h.** Se faltar tempo, a ordem é **P, 0, 1, 2, 6, 3** (nesta, pelo menos 1 kHz, 100 kHz, 185,5 kHz e 262 143 Hz), **7, 8, 4, 9, 5, 10**. A **9.4** (que gira o VR1) é sempre a última coisa que mexe na placa.

---

## Antes de sair de casa

**Levar:**
- notebook com a interface e o Quartus Programmer;
- DE2-115 e o `.sof` do projeto;
- a placa e todos os cabos (J1, J3, J4, J5, J2/J6, J7);
- fonte PS-5000;
- osciloscópio TBS1102B com **duas pontas iguais** (10X), uma **ponta 1X** (ou uma comutável) e, se houver, uma **terceira ponta** ou um cabo para a entrada **EXT TRIG**;
- multímetro ET-2042F com pontas e um par de garras jacaré;
- pendrive testado;
- resistores de carga de **47 ou 51 Ω** (1/4 W ou mais) e **1 kΩ**, com fios curtos;
- ferro de solda, malha dessoldadora e lupa (ou a câmera do celular);
- fita crepe e caneta para marcar cabos e pontas;
- esta folha.

**Tabelas de teste em `fpga/lut/`** (1024 linhas, um código por linha, carregadas como forma **Arbitrária**):

| Arquivo | Conteúdo | Uso |
|---|---|---|
| `teste_dc_0.txt` … `teste_dc_255.txt` (0, 1, 64, 127, 128, 192, 254, 255) | o mesmo código nas 1024 posições | saída parada em DC (etapas 2, 7) |
| `teste_degrau_96_160.txt` | metade 96, metade 160 | degrau de 0,5 V em A (etapa 5) |
| `teste_degrau_0_255.txt` | metade 0, metade 255 | degrau de escala completa (etapa 5) |
| `teste_degrau_127_128.txt` | metade 127, metade 128 | 1 código, **os 8 bits mudam** (etapa 6) |
| `teste_degrau_128_129.txt` | metade 128, metade 129 | 1 código, **só 1 bit muda** (controle da etapa 6) |

### Pontos de prova
As saídas dos quatro amplificadores caem em **pinos de canto** do TL074 (DIP-14). O U1B e o U1D são seguidores, então os pinos 6 e 7 são o mesmo nó, e o 13 e o 14 também.

| Nó | Onde tocar | O que é |
|---|---|---|
| **A**: subtrator | TL074 **pino 1** | saída do conversor corrente-tensão (U1A), entrada do filtro |
| **B**: filtro | TL074 **pino 7** (ou o 6, mesmo nó) | saída do Sallen-Key (U1B) |
| **C**: ganho | TL074 **pino 8** | saída do inversor com VR1 (U1C) |
| **D**: saída | TL074 **pino 14** (ou o 13) = **J7 pino 2** | saída do seguidor (U1D), vai ao conector |
| **MSB** | DAC0800 **pino 5** (B1 = DB7) | bit mais significativo: sobe quando o código passa de 127 para 128 |
| **GND** | J2 ou J6 pino 1, se estiver livre; senão **J7 pino 1** (fora da etapa 9) ou **DAC pino 1** (VLC, ligado ao GND) | terra da placa |

**Polaridades:** o nó A **diminui** quando o código aumenta: V_A = 499 Ω × (Ī_OUT − I_OUT). B segue A. **C e D são invertidos em relação a A** (o U1C inverte), então D cresce com o código.

### Regras para o dia todo
1. **Não mexa no VR1 até a 9.4.** Se mexer sem querer, anote.
2. **Para salvar:** aperte **Single** (Run/Stop → Single Seq). Em Average, espere completar as N aquisições e a aquisição parar. Só então **Save All**. Depois volte a Run.
3. **Espere a mensagem de gravação sumir** antes de mexer em qualquer ajuste. Nunca tire o pendrive com "Please wait…" na tela: em outubro isso corrompeu o pendrive e 7 pastas tiveram de ser recuperadas. **Copie o pendrive para o notebook ao fim de cada etapa.**
4. **Anote a pasta ALLxxxx** de cada captura na tabela da etapa. Sem isso não dá para saber depois o que é cada arquivo.
5. **O sinal nunca pode sair da tela** (o CSV satura onde a tela corta). Regra prática: **pico a pico no máximo em 7 divisões**, conferido no Measure → Pk-Pk.
6. **Mesma escala vertical** dentro de cada comparação (aberto × carga, com × sem capacitor). Trocar de escala acrescenta até ±3 % de erro de ganho.
7. **Segurança, com a placa ligada:**
   - Ponta de prova **com gancho**, presa ou solta com a placa desligada quando o pino vizinho for perigoso.
   - **Nunca encoste a ponta do multímetro** nos pinos **13, 14 ou 3 do DAC** nem nos pinos **4 ou 11 do TL074**. Os vizinhos (B8 do FPGA, VREF+, a entrada + do U1C no GND, o R5 de 499 Ω) queimam com um escorregão.
   - As tensões de alimentação se medem nos conectores J3, J4 e J5, onde os dois pinos são o mesmo nó.
8. **Gatilho:** com sinal, **Normal**, nível em **cerca de +30 % da amplitude** (por exemplo +0,3 V no nó A), não em 0 V, que é onde ficam os picos da transição 127↔128. **Sem sinal** (código parado ou ponta em curto), **Auto**, conferindo antes de salvar que o traço está mudando. Se o traço aparecer duplicado em Sample, use Trigger Coupling = **Noise Reject**.
9. Anote o horário de início de cada etapa e qualquer coisa estranha.

---

## Etapa P: preparação (30 min)

**Osciloscópio:**
- [ ] **Default Setup** e depois a configuração base: Acquire **Sample**; os dois canais em **DC**, **BW Limit Off**, **Invert Off**, V/div em **Coarse**; Math e Zoom desligados.
- [ ] **Data e hora** certas (Utility → Options). Em outubro o relógio estava um dia adiantado.
- [ ] Configure o botão **Save** como **Save All** (Save/Recall → Save All → botão Save = salvar tudo em arquivos).
- [ ] **Marque as pontas** com fita (CH1, CH2) e **compense cada uma no canal em que vai ser usada** (PROBE COMP: quadrada de 1 kHz sem pico nem arredondamento). Não troque mais.
- [ ] Confira no menu de cada canal a atenuação **igual à da ponta** (10X).
- [ ] **Save All de teste**, aberto no notebook: confira que existem `F0000CH1.CSV` e `F0000CH2.CSV` com 2500 pontos. O Save All só grava os canais que estão ligados na tela.

**Fonte, antes de ligar a placa:**
- [ ] Ajuste **+15 V, −15 V e +10 V** com as saídas em vazio.
- [ ] Ajuste o **limite de corrente em cerca de 100 mA** por saída.
- [ ] **Confira com o multímetro a tensão e a polaridade na ponta de cada cabo.**
- [ ] **Marque os cabos** com fita (+15, −15, +10, GND). J3, J4 e J5 são conectores iguais, e trocar +15 com −15 destrói o TL074 e o DAC.
- [ ] Desligue as saídas, conecte a placa e religue. Grave a DE2-115 e conecte a interface.

**Condições, para anotar:**

| Item | Anotação |
|---|---|
| Ponta do CH1 (modelo, 1X/10X, banda impressa) | |
| Ponta do CH2 (modelo, 1X/10X, banda) | |
| Ponta 1X (modelo, banda em 1X) | |
| Fonte: canais usados para +15, −15, +10; limites; comum ligado ao terra da tomada? | |
| Notebook na bateria ou no carregador? | |
| Temperatura ambiente (aproximada) | |

## Etapa 0: identificação, fotos e terra (15 min)
*Responde a K27 (variante do DAC), K38 (circuito como medido, origem das tensões, terra, lista de materiais), K39 (variante do TL074) e O28.*

- [ ] **Fotos da placa como está hoje**, frente e verso, com luz boa.
- [ ] **Close das marcações:** DAC0800 (a foto antiga mostra **DAC0800LCN**), TL074 (o sufixo muda a fase esperada na etapa 3), VR1 (103/B10K = 10 kΩ; 104 = 100 kΩ) e os resistores SMD. Três dígitos (391) indicam 5 %; quatro dígitos (3900) ou EIA-96 (68A = 499 Ω) indicam 1 %.
- [ ] **Capacitor de 460 pF:** onde está soldado (sobre R6?), SMD ou PTH, marcação. O 460 pF foi medido ou é o nominal de 470 pF?
- [ ] **C3 e C4:** valor, se tiverem marcação.
- [ ] **Ligação U1D → J7** feita quando o classe AB saiu: fio direto do pino 14 ao J7? Algum resistor em série? Quais peças foram retiradas (Q1, Q2, D1, D2, R11, R12)?
- [ ] **JP5 pino 2 da DE2-115** (clock de 10 MHz para o osciloscópio): tem fio ligado? Está acessível?
- [ ] **Retorno de terra**, com tudo desligado: multímetro em continuidade entre o GND da placa (J2/J6) e o GND do JP5 (pino 12) da DE2-115. Anote por qual fio o terra volta e se há outro caminho (comum da fonte, USB do notebook).

| Item | Anotação |
|---|---|
| Marcação do DAC | |
| Marcação do TL074 | |
| Marcação do VR1 | |
| Marcações dos resistores (R3–R7, R9, R10, R1, R2) | |
| Capacitor (local, tipo, valor) | |
| C3, C4 | |
| Ligação U1D → J7 | |
| Peças do classe AB retiradas | |
| JP5 pino 2: ligado? acessível? | |
| Origem de +15, −15 e +10 V (fonte, canal) e ligação dos comuns | |
| Caminho do GND até a DE2-115 | |

## Etapa 1: alimentação e corrente de referência (15 min)
*Responde a O32 e K48 (o Osmar pediu: medir +10 V, R1/R2 e I_REF).*

Placa ligada, DE2-115 gravada, interface conectada. Multímetro em V DC, ponta preta no GND da placa.

| Medida | Onde | Esperado | Medido |
|---|---|---|---|
| +15 V | J3, lado da solda | +15 V | |
| −15 V | J4, lado da solda | −15 V | |
| +10 V | J5, lado da solda | +10,00 V | |
| VREF− | DAC **pino 15** | ≈ 0 V | |
| Corrente de cada saída da fonte (+15, −15, +10) | display da PS-5000 | — | |

**I_REF direto.** O nó de +10 V só alimenta o resistor da referência, então a corrente que sai do +10 V é exatamente I_REF.
1. Desligue o +10 V. Multímetro em **mA DC** (escala de 20 mA, ponta vermelha no borne de mA), **em série** entre a saída de +10 V da fonte e o J5.
2. Religue e anote **I_REF** = ______ mA (esperado **2,00 mA**).
3. Com o amperímetro no lugar, anote **V(J5)** com um segundo multímetro, se houver: ______ V.
4. Desligue, tire o amperímetro, **volte a ponta vermelha para o borne de V** e religue o J5 direto.

Conferência depois: I_REF = (V(J5) − V(pino 15)) / R2, com R2 medido na etapa 7.

## Etapa 2: códigos estáticos e ondulação de 10 MHz (25 min)
*Responde a O32 e K48 (amplitude pela metade) e a K57 (ondulação de 10 MHz atribuída sem medição).*

### 2.1 Transferência DC do DAC e do subtrator
Na interface: forma **Arbitrária**, frequência **1000 Hz**, carregue `teste_dc_N.txt` e envie.
- **Mantenha o CH1 no nó A** (DC, 500 mV/div, 1 ms/div, gatilho **Auto**). Antes de ler o multímetro, **confirme uma linha reta** no nível esperado: se o envio falhar, o nó A mostra a média de um seno, perto de 0 V, que se confunde com os códigos 127 e 128.
- Multímetro em V DC nos nós **A**, **B** e **D**. Nos códigos 127 e 128 use a **escala manual de 200 mV** (resolução de 0,1 mV) e leia na ordem **127 → 128 → 127**, para ver a deriva.

| Código | Esperado em A (V) | A (V) | Faixa | B (V) | D (V) |
|---|---|---|---|---|---|
| 0 | +0,994 | | | | |
| 1 | +0,986 | | | | |
| 64 | +0,495 | | | | |
| 127 | +0,004 | | | | |
| 128 | −0,004 | | | | |
| 127 (de novo) | +0,004 | | | | |
| 192 | −0,503 | | | | |
| 254 | −0,986 | | | | |
| 255 | −0,994 | | | | |

O esperado usa os 499 Ω do subtrator e I_REF = 2 mA: um código vale 7,8 mV no nó A.

**Conferências:**
- **A(0) − A(255) ≈ +1,99 V.** Em outubro o subtrator deu cerca de 2,1 Vpp: qualquer valor entre 1,9 e 2,2 V é compatível com 499 Ω. **Se der cerca de 4 V, pare e me avise**: nesse caso os resistores são de 1 kΩ e a metade de outubro tem outra causa.
- **A(127) − A(128) ≈ +7,8 mV**, com A **diminuindo** sempre que o código aumenta (monotonicidade na transição 127→128).
- **B ≈ A** (o filtro tem ganho 1 em DC).
- **D cresce com o código** (o U1C inverte): D(255) − D(0) de cerca de +0,65 V, se o ganho continuar o de outubro (~0,32).

### 2.2 Ondulação de 10 MHz sem sinal
Com `teste_dc_128.txt` carregada, a saída fica parada. O que aparecer é o *clock* passando para a saída, mais o ruído.
- **Gatilho Auto.** Confira que o traço muda antes de salvar.
- Ponta **10X**, com **mola de terra ou fio curto**, BW Limit **Off**, **100 ns/div**, **acoplamento AC**, a menor escala que não corte (20 a 50 mV/div na tela, ou seja, 2 a 5 mV/div na entrada).
- Nó **D**: ponta no J7 pino 2, terra no J7 pino 1.
- Nó **A**: terra no ponto de GND mais próximo do U1 (DAC pino 1, ou um fio curto soldado num pad de GND).

| Captura | Ponta | Escala | Pasta |
|---|---|---|---|
| D, Sample | 10X | | |
| D, Sample | 1X (5 mV/div), complemento | | |
| A, Sample | 10X | | |
| **Captação:** ponta e terra juntos no GND da placa, placa e DE2-115 funcionando, mesma escala | 10X | | |

**Average sincronizado com o *clock* (só se o JP5 pino 2 estiver acessível):** uma ponta na entrada **EXT TRIG**, com o gancho no **JP5 pino 2** e o terra no **JP5 pino 12**. Trigger: Source = **Ext** (ou Ext/5), subida, nível de cerca de **+1,5 V** (ajuste conforme a atenuação), modo **Normal**. Assim, **Average 128** em D e em A → Save All de cada. Essa ponta liga o terra da DE2-115 ao do osciloscópio: anote. **Sem disparo pelo *clock*, não faça Average aqui**, porque a média com fase aleatória apaga a ondulação. Faça três capturas Sample seguidas, cada uma com Single.

| Captura sincronizada | Pasta |
|---|---|
| D, Average 128 | |
| A, Average 128 | |

## Etapa 3: resposta em frequência do filtro (40 min)
*Responde a K47 (filtro não medido), K36 e K37 (valores e critério do filtro) e K31.*

O próprio gerador é a fonte. **CH1 no nó A** (entrada do filtro), **CH2 no nó B** (saída). A razão CH2/CH1 cancela o DAC, o subtrator e o capacitor de 460 pF, e sobra só o filtro.

**Configuração:** as duas pontas em 10X, **500 mV/div nos dois canais em todas as frequências** (assim a calibração vale para todos os pontos), DC, BW Limit Off, gatilho no CH1, subida, nível **+0,3 V**, Acquire **Average 16** com Single. A média tira o ruído e os degraus de 100 ns; o erro de fase que ela introduz é igual nos dois canais.

**Calibração dos canais** (as duas pontas no **mesmo nó**: **CH1 no pino 7 e CH2 no pino 6**, que são o nó B), seno, 500 mV/div nos dois:

| Calibração | f | Pasta |
|---|---|---|
| CH1 = CH2 = nó B | 1 000 Hz | |
| CH1 = CH2 = nó B | 20 000 Hz | |
| CH1 = CH2 = nó B | 262 143 Hz | |

**Varredura:** forma **Seno**; ajuste a base de tempo e faça Save All. Anote também o Pk-Pk dos dois canais pelo Measure.

| f (Hz) | Base | Razão esperada | Ganho | Fase ideal | Fase com TL074 | CH1 Pk-Pk | CH2 Pk-Pk | Pasta |
|---|---|---|---|---|---|---|---|---|
| 1 000 | 500 µs | 1,000 | 0,00 dB | −0,6° | −0,6° | | | |
| 5 000 | 100 µs | 0,999 | −0,01 dB | −3,1° | −3,2° | | | |
| 10 000 | 50 µs | 0,997 | −0,03 dB | −6,2° | −6,4° | | | |
| 20 000 | 25 µs | 0,989 | −0,10 dB | −12,3° | −12,7° | | | |
| 50 000 | 10 µs | 0,932 | −0,61 dB | −30,2° | −31,3° | | | |
| 80 000 | 5 µs | 0,843 | −1,48 dB | −46,7° | −48,6° | | | |
| 100 000 | 5 µs | 0,775 | −2,22 dB | −56,7° | −59,3° | | | |
| 120 000 | 5 µs | 0,705 | −3,04 dB | −65,8° | −69,1° | | | |
| 150 000 | 2,5 µs | 0,605 | −4,37 dB | −77,9° | −82,2° | | | |
| 185 500 | 2,5 µs | 0,500 | −6,02 dB | −90,0° | −95,3° | | | |
| 200 000 | 2,5 µs | 0,462 | −6,70 dB | −94,3° | −100,0° | | | |
| 230 000 | 2,5 µs | 0,394 | −8,09 dB | −102,2° | −108,6° | | | |
| 262 143 | 2,5 µs | 0,334 | −9,53 dB | −109,4° | −116,5° | | | |

Esperado: filtro montado (390 Ω, 2,2 nF, f₀ = 185,5 kHz, Q = 0,5, −3 dB em ~120 kHz). A coluna "com TL074" considera o amplificador do U1B com 3 MHz de GBW. Em 262 kHz o CH2 ocupa só ~1,3 div a 500 mV/div; com 2500 pontos em média, o ajuste ainda dá a amplitude a ~0,1 %.

**Conferência na hora:** em **185,5 kHz** o CH2 deve ter **metade** do CH1 e **cerca de 95° de atraso** (90° do filtro e 5° do TL074). Se estiver muito diferente, anote: pode ser que o capacitor não seja de 2,2 nF, e a medida vai mostrar o valor real.

**Extras:**
- [ ] **Imagens do *clock*:** em 262 143 Hz, uma captura a mais em **Sample** (CH1 = A, CH2 = B, 500 mV/div, 2,5 µs/div). Esperado: a imagem perto de 9,74 MHz visível em A e ausente em B. Pasta: ______
- [ ] **Escala fina (opcional, se sobrar tempo):** repita 150, 185,5, 230 e 262 143 Hz com o CH2 em 200 mV/div (100 mV/div em 262 kHz), mantendo o Pk-Pk ≤ 7 div. Calibre essas escalas com as duas pontas no nó B: em 150 kHz, CH2 em 500 e depois em 200 mV/div; em 262 143 Hz, CH2 em 200 e depois em 100 mV/div.

## Etapa 4: ganho, seguidor e saída até 262 kHz; outras formas (25 min)
*Responde a K47 (cadeia completa) e a O31/K56. Em outubro a saída foi medida só até 10 kHz, e a triangular, a sinc e a arbitrária só em 100 Hz.*

**4.1 Seno.** **CH1 no nó B**, **CH2 no nó D**, pontas em 10X, DC, Acquire **Sample**, com Single. Esperado: **D ≈ −0,32 × B**, quase plano até 262 kHz (cerca de −0,1 dB e 11° a mais de atraso em 262 kHz). Em 262 kHz, D ≈ 0,21 Vpp: use **50 mV/div** no CH2.

| f (Hz) | Base | CH1 | CH2 | Pasta |
|---|---|---|---|---|
| 1 000 | 500 µs | | | |
| 10 000 | 50 µs | | | |
| 20 000 | 25 µs | | | |
| 30 000 | 25 µs | | | |
| 50 000 | 10 µs | | | |
| 100 000 | 5 µs | | | |
| 262 143 | 2,5 µs | | | |

**4.2 Triangular, sinc e arbitrária (ECG)**, CH1 = A, CH2 = D, 10X, Sample. Anote a frequência do contador do osciloscópio. Com o filtro montado, a triangular de 100 kHz sai arredondada (a 3.ª harmônica, em 300 kHz, cai ~11 dB): é esperado.

| Forma | 1 kHz | 10 kHz | 100 kHz |
|---|---|---|---|
| Triangular | | | |
| Sinc | | | |
| Arbitrária (recarregue `ecg_1024x8.mif`) | | | |

Estas capturas em 10X servem para THD e SINAD em 10X. Para comparar com outubro, use as capturas em 1X das etapas 6, 8 e 10.

## Etapa 5: resposta ao degrau do filtro (15 min)
*Responde a K37 (Q = 0,5 contra Butterworth: resposta no tempo) e mostra o filtro acima de 262 kHz, que o gerador não alcança.*

Forma **Arbitrária**, `teste_degrau_96_160.txt`, **1000 Hz** (cada patamar dura 500 µs). **CH1 no nó A**, **CH2 no nó B**, 10X, DC, BW Limit Off.
- **100 mV/div** nos dois (degrau de 0,5 V = 5 div), **2,5 µs/div**, borda perto da 2.ª divisão.
- Gatilho no CH1, nível 0 V. **Average 128**, com Single. Disparar na própria borda alinha as repetições.
- Depois `teste_degrau_0_255.txt` em **500 mV/div**.

"Subida" e "descida" se referem ao **nó A**, que sobe quando o código desce (160 → 96).

| Degrau | Borda em A | Pasta |
|---|---|---|
| 96↔160 | subida | |
| 96↔160 | descida | |
| 0↔255 | subida | |
| 0↔255 | descida | |

**Esperado:** subida de 10 a 90 % de **2,9 µs**; atraso de 50 % (desde o cruzamento de A) de **~1,6 µs** com o capacitor (~1,5 µs sem ele); **nenhum sobressinal visível** (Q = 0,5; mesmo com ±10 % nos capacitores, fica abaixo de 0,1 %). Da derivada desse degrau eu tiro o |H(f)| até a faixa de MHz.

## Etapa 6: distorção em 10 kHz, COM o capacitor (40 min)
*Responde a O33: localizar o estágio e testar se a causa é a transição 127↔128.*

**Como o defeito aparecia em outubro** (reanálise do CSV `AB/seno_10kHz`): uma **rampa de 2 a 3 µs**, de cerca de 0,2 V no nó D, terminando num **salto rápido** (até 0,4 µs). Aparecia uma vez **antes do cruzamento de subida** e outra **depois do de descida**, idêntica em todo período. Um salto tão rápido não passa pelo Sallen-Key, que tem subida de 2,9 µs: se ele aparecer só em C ou D, a causa está no U1C ou no U1D.

### 6.1 Gatilho comum pelo MSB
Para todos os nós ficarem na **mesma referência de tempo**, dispare pelo bit mais significativo:
- Com a placa desligada, prenda uma ponta (ligada ao **EXT TRIG**) no **pino 5 do DAC** (B1 = DB7), com o terra em J2/J6 ou no DAC pino 1. Os vizinhos (pinos 4 e 6) não estragam nada se encostar.
- Trigger: Source = **Ext** (ponta 10X, nível ≈ +0,15 V) ou **Ext/5** (ponta 1X, nível ≈ +1,5 V). **Subida = código 127 → 128** (A descendo); **Descida = 128 → 127**.
- Mantenha a mesma posição horizontal em todos os pares, nesta etapa e na 8.
- **Se não houver EXT TRIG:** dispare no CH1, com a inclinação escolhida pela polaridade. Para A e B, "código subindo" é **descida**; para C e D, **subida**. Anote a inclinação de cada captura e **não faça as capturas (c) em Average**.

### 6.2 Pares de nós
Seno de **10 000 Hz**, VR1 sem mexer, pontas em 10X, DC, BW Limit Off. Para cada par:
- **(a)** **50 µs/div** (5 períodos, como em outubro), Sample. **Duas capturas seguidas**, cada uma com Single.
- **(b)** Zoom de **2,5 µs/div** na transição **127 → 128** (gatilho MSB em subida) e depois na **128 → 127** (descida), Sample.
- **(c)** O mesmo zoom em **Average 64**, só com o gatilho pelo MSB. A deformação ligada à transição se repete no mesmo ponto e sobrevive à média; o ruído some.

| Par (CH1, CH2) | (a) 1 | (a) 2 | (b) 127→128 | (b) 128→127 | (c) 127→128 | (c) 128→127 |
|---|---|---|---|---|---|---|
| A, B | | | | | | |
| B, C | | | | | | |
| C, D | | | | | | |

### 6.3 Teste da ponta (a carga da ponta 1X pode ser a causa)
Em outubro a saída foi medida com ponta **1X** (~100 pF) direto no seguidor U1D, a configuração mais sensível a carga capacitiva. CH2 fixo no **nó C** em 10X; no CH1, o **nó D (J7 pino 2)**, na configuração de outubro: **AC, 100 mV/div, 50 µs/div, Sample**.

| Captura | Pasta |
|---|---|
| CH1 = D com ponta **1X** (menu em 1X) | |
| CH1 = D com ponta **10X** (menu em 10X), mesma configuração | |
| CH1 = D em **Peak Detect**, 25 µs/div, 10X | |

**Se a deformação aparecer só com a ponta 1X, a causa é a carga da ponta.**

### 6.4 Teste do mecanismo: 8 bits contra 1 bit
Num seno, "código 128" e "saída perto de 0 V" acontecem sempre juntos. Só um degrau de 1 código separa as duas causas. Forma **Arbitrária**, **1000 Hz**:
- CH1 = **A** com ponta **1X**, **5 mV/div**, DC (um código = 7,8 mV); CH2 = **D** em 10X, **20 mV/div**.
- Gatilho no CH1 (ou no MSB), no próprio degrau.
- Para cada tabela: **250 ns/div** e **2,5 µs/div**, em Sample e em Average 64.

| Tabela | 250 ns Sample | 250 ns Avg 64 | 2,5 µs Sample | 2,5 µs Avg 64 |
|---|---|---|---|---|
| `teste_degrau_127_128.txt` (8 bits mudam) | | | | |
| `teste_degrau_128_129.txt` (1 bit muda) | | | | |

**Se D mostrar a rampa e o salto só na 127↔128, a causa é a comutação de todos os bits do DAC. Se mostrar nas duas, é o estágio operando perto de 0 V.**

### 6.5 Mais capturas com o capacitor
- [ ] **Referência em 1 kHz**, seno, par A, D: (a) **250 µs/div** e (b) **25 µs/div** no cruzamento.
- [ ] **Picos de chaveamento no subtrator:** nó A sozinho, seno de 10 kHz, **250 ns/div** na transição 127→128 (gatilho MSB), Sample e Average 64.
- [ ] **Referência do capacitor em alta frequência:** CH1 = A, CH2 = B, 10X, **500 mV/div** nos dois, Average 16, seno de **1 kHz** (500 µs/div) e de **262 143 Hz** (2,5 µs/div). Esta captura é a comparação da etapa 8.

| Captura | Pasta |
|---|---|
| Ref. 1 kHz (a) | |
| Ref. 1 kHz (b) | |
| Picos em A, Sample | |
| Picos em A, Average 64 | |
| A, B em 1 kHz (com o capacitor) | |
| A, B em 262 kHz (com o capacitor) | |

**Copie o pendrive para o notebook agora.**

## Etapa 7: placa desligada: resistores, VR1 e capacitor (25 min)
*Responde a K38 (lista de materiais), O28 (capacitor) e O32 (resistores).*

1. **Desligue a fonte e a DE2-115.** **Não solte o J1** (os fios do barramento são soltos, e religar fora de ordem embaralha os bits, como o defeito do bit 2 em outubro). Solte só o **J5** (para medir R2 sem a fonte em paralelo). J3 e J4 podem ficar ligados, com a fonte desligada.
2. Multímetro em Ω. **Não gire o VR1.** Meça **cada resistor nas duas polaridades**: se as leituras diferirem mais de 1 %, há junção em paralelo; anote as duas.

| Componente | Entre | Texto | Montado (informado) | Medido (+) | Medido (−) |
|---|---|---|---|---|---|
| R2 (referência) | J5 e DAC pino 14 | 5 kΩ | 5 kΩ | | |
| R1 | DAC pino 15 e GND | 5 kΩ | 5 kΩ | | |
| R3 | DAC pino 2 e TL074 pino 2 | 1 kΩ | 499 Ω | | |
| R4 | DAC pino 4 e TL074 pino 3 | 1 kΩ | 499 Ω | | |
| R5 | TL074 pino 3 e GND | 1 kΩ | 499 Ω | | |
| R6 (com o capacitor) | TL074 pinos 2 e 1 | 1 kΩ | 499 Ω | | |
| **R7 + R9** | TL074 **pinos 1 e 5** | 96 Ω | **780 Ω** | | |
| R10 (entrada do U1C) | TL074 pinos 7 e 9 | 10 kΩ | ? | | |
| **VR1 na posição atual** | TL074 pinos 9 e 8 | — | — | | |

R7 e R9 separados só se a ilha do nó entre eles for fácil de achar. O valor total do VR1 não dá para medir na placa (o cursor está ligado a um extremo); vale a marcação da etapa 0.

3. **Continuidade das alimentações** (ainda desligado): J3 ↔ TL074 pino 4 e DAC pino 13; J4 ↔ TL074 pino 11 e DAC pino 3.
4. **Capacitor:**
   - [ ] Foto no lugar.
   - [ ] **Retire o capacitor de 460 pF.**
   - [ ] Se o multímetro medir capacitância: meça primeiro com as pontas abertas (residual = ______ pF), depois o capacitor (______ pF), com pontas curtas, e subtraia.
   - [ ] **Confira com a lupa** que não ficou ponte de solda entre os pinos 1, 2 e 3 do TL074 nem no R6.
   - [ ] Meça R6 de novo: ______ Ω.
5. **Religar:**
   - Limite de corrente em **cerca de 50 mA**.
   - Confira a **polaridade de cada cabo** com a placa desconectada.
   - Desligue, conecte e ligue.
   - Compare as correntes com as da etapa 1.
   - Teste rápido: `teste_dc_0` e `teste_dc_255` no nó A devem repetir a 2.1.

**Daqui em diante a placa fica sem o capacitor.**

## Etapa 8: distorção em 10 kHz, SEM o capacitor (25 min)
*Responde a O28 ("se possível, repita os 10 kHz sem o capacitor"), K45 e O33.*

Mesma configuração da etapa 6 (gatilho pelo MSB, mesma posição horizontal), seno de **10 000 Hz**.

| Par (CH1, CH2) | (a) 1 | (a) 2 | (b) 127→128 | (b) 128→127 | (c) 127→128 | (c) 128→127 |
|---|---|---|---|---|---|---|
| A, B | | | | | | |
| C, D | | | | | | |
| B, C (se der tempo) | | | | | | |

| Captura | Pasta |
|---|---|
| D como em outubro: ponta 1X, AC, 100 mV/div, 50 µs/div, Sample | |
| D igual, com ponta 10X | |
| Picos em A, 250 ns/div, Sample | |
| Picos em A, 250 ns/div, Average 64 | |
| A, B em 1 kHz, 500 mV/div, Average 16 (sem o capacitor) | |
| A, B em 262 143 Hz, 500 mV/div, Average 16 (sem o capacitor) | |

**Efeito do capacitor:** eu comparo a razão **A(262 kHz)/A(1 kHz)** com a da etapa 6.5. Esperado: cerca de **−0,43 dB com o capacitor e ~0 dB sem ele**. O capacitor só filtra a corrente de R6, metade do sinal, com polo em 693 kHz.

Se der tempo, repita aqui a **6.4** (degraus 127↔128 e 128↔129).

## Etapa 9: carga e impedância de saída (30 min)
*Responde a K35 (desempenho com 50 Ω, corrente do TL074, impedância de saída, resposta em frequência com carga).*

Meça os resistores de carga **com os fios incluídos**: R_50 = ______ Ω; R_1k = ______ Ω.

**Configuração:** **CH1 (10X) no J7 pino 2**, terra no **J7 pino 1**; **CH2 (10X) no nó C** (pino 8), antes do seguidor e não afetado pela carga. **Escalas e base fixas para as três cargas** de cada frequência. Average 16, com Single. A carga vai direto nos pinos do J7.

**9.1 a 9.3, com o VR1 como está:**

| f | Base | Escalas CH1 / CH2 | Aberto | 1 kΩ | 50 Ω | Observação (ceifamento? deformação?) |
|---|---|---|---|---|---|---|
| 1 kHz | 500 µs | | | | | |
| 10 kHz | 50 µs | | | | | |
| 100 kHz | 5 µs | | | | | |
| 262 143 Hz | 2,5 µs | | | | | |

Eu calculo **Z_out = R_L × [(D/C)_aberto / (D/C)_carga − 1]**. A referência no nó C cancela a deriva da amplitude entre capturas. Estimativa grosseira para um seguidor TL074: ~0,03 Ω em 1 kHz, ~3 Ω em 100 kHz e ~9 Ω em 262 kHz. Em 1 e 10 kHz a queda com 50 Ω pode ficar abaixo do que o osciloscópio resolve; o resultado vira um limite superior, o que também vale.

**9.4 (por último, porque gira o VR1):**
- [ ] **Foto do VR1 antes de girar.**
- [ ] Em 1 kHz, ajuste o VR1 para **4,76 Vpp em aberto** (o caso do Krauss). Se o VR1 no máximo não chegar lá, deixe no máximo e anote o Vpp: ______. Com R10 = 10 kΩ, o ganho máximo é ~1, ou ~2,1 Vpp.
- [ ] Capture aberto, 1 kΩ e 50 Ω, em **1 kHz** e em **10 kHz**. Deixe a carga de 50 Ω **no máximo 1 minuto** e veja se o TL074 esquenta. Ceifar com 50 Ω em amplitude alta é esperado e é um resultado.

| f | Vpp em aberto | Aberto | 1 kΩ | 50 Ω | Observação |
|---|---|---|---|---|---|
| 1 kHz | | | | | |
| 10 kHz | | | | | |

## Etapa 10: ruído e teto do osciloscópio nas condições de outubro (20 min)
*Responde a K57. A SINAD de outubro foi de 34 a 37 dB até 1 kHz, 8 a 11 dB abaixo dos ~45 dB que o texto atribui ao osciloscópio, e o resto foi atribuído a "ruído e ondulação de 10 MHz" sem medição.*

VR1 de volta, se possível, à posição de outubro: saída de ~0,67 Vpp em 1 kHz. Se não der, anote o Vpp.
**Configuração de outubro no nó D (J7 pino 2, terra no J7 pino 1):** ponta **1X**, **AC**, **100 mV/div**, BW Off, **500 µs/div**.

| Captura | Gatilho | Pasta |
|---|---|---|
| `teste_dc_128` (ruído da placa nas condições de outubro), Sample | **Auto** | |
| Seno de 1 kHz, Sample (Single), 1.ª | Normal, CH1 | |
| Seno de 1 kHz, Sample (Single), 2.ª | Normal, CH1 | |
| Seno de 1 kHz, **Average 128** | Normal, CH1 (ou MSB) | |
| **Captação:** ponta e terra juntos no J7 pino 1 (GND), placa e DE2-115 funcionando, cabo na mesma posição | **Auto** | |
| **Ponta em curto** (presa ao próprio jacaré), 100 mV/div | **Auto** | |
| Ponta em curto, 500 mV/div (escala do subtrator em outubro) | **Auto** | |

A diferença entre a SINAD em Sample e em Average separa o que é aleatório (ruído, ondulação fora de sincronia) do que é determinístico (distorção).

**Se o laboratório tiver um gerador de funções analógico:** um seno limpo de **1 kHz e 0,67 Vpp** no CH1, na mesma configuração (1X, AC, 100 mV/div, 500 µs/div, Sample). Isso dá o **teto real de SINAD do osciloscópio com sinal**, que a ponta em curto não mostra. Pasta: ______

---

## Depois das medições
1. Copie tudo para `analog/resultados/correcoes/`, com uma subpasta por etapa (`P_preparacao`, `00_identificacao`, `01_alimentacao`, `02_estatico`, …), **sem renomear** as pastas ALLxxxx.
2. Passe as tabelas preenchidas para `analog/resultados/correcoes/anotacoes.md`. Uma foto de cada folha também serve. Junte as fotos.
3. Escreva umas linhas sobre **o que você viu no estágio classe AB** antes de tirá-lo (pedido do Osmar, O34).

A análise é minha:
- ajuste dos CSVs e correção pela calibração dos canais;
- ganho e fase do filtro, de onde saem f₀, Q e os valores reais de C1 e C2;
- |H(f)| pelo degrau;
- localização e mecanismo da distorção;
- Z_out;
- decomposição da SINAD.

Com isso eu reescrevo as Seções 3.7 e 4.6 e as figuras.

---

## Etapa 3A: filtro em montagem aranha, com gerador de funções (acrescentada em 09/12/2026)
*Responde a K47, K36, K37 e K31 com o filtro fora da placa, e ao O33 por comparação com o filtro da placa.*

Contexto: o autor montou o mesmo filtro em protoboard e ele não apresentou a distorção vista na placa. A causa atribuída é o **layout do filtro na placa**: C1 e C2 longe do U1B, com trilhas longas nos nós de alta impedância, perto do barramento de dados. Esta etapa documenta isso com medida.

**Antes de montar:** meça com o multímetro os dois resistores (esperado 390 Ω) e, se ele medir capacitância, os dois capacitores (esperado 2,2 nF). Anote o TL07x usado (marcação completa) e o **modelo do gerador de funções**.

**Montagem:** uma seção do TL074 como seguidor; R7 e R9 em série na entrada não inversora; C2 do nó R7/R9 até a saída; C1 da entrada não inversora ao terra. Tudo junto, com terminais curtos. Desacoplamento de 100 nF em +15 V e −15 V, no próprio pino do CI, e um ponto de terra único.

**Medição:** CH1 na **entrada do filtro** (no próprio R7, e não no conector do gerador, porque a saída de 50 Ω do gerador forma divisor com a entrada do filtro); CH2 na **saída** (pino do seguidor). As duas pontas em 10X, DC, mesma escala sempre que possível, Average 16, Single antes de salvar. Gerador com seno de ~2 Vpp, a mesma amplitude da saída do subtrator.

- [ ] **Calibração:** as duas pontas no mesmo ponto (entrada), em 1 kHz e em 262 kHz → Save All de cada.
- [ ] **Varredura:** Save All em cada frequência; anote também o Pk-Pk dos dois canais e a frequência do contador.

| f | Razão esperada | Ganho | Fase | Pasta |
|---|---|---|---|---|
| 1 kHz | 1,000 | 0,00 dB | −0,6° | |
| 5 kHz | 0,999 | −0,01 dB | −3,1° | |
| 10 kHz | 0,997 | −0,03 dB | −6,2° | |
| 20 kHz | 0,989 | −0,10 dB | −12,3° | |
| 50 kHz | 0,932 | −0,61 dB | −30,2° | |
| 80 kHz | 0,843 | −1,48 dB | −46,7° | |
| 100 kHz | 0,775 | −2,22 dB | −56,7° | |
| 120 kHz | 0,705 | −3,04 dB | −65,8° | |
| 150 kHz | 0,605 | −4,37 dB | −77,9° | |
| 185,5 kHz | 0,500 | −6,02 dB | −90,0° | |
| 200 kHz | 0,462 | −6,70 dB | −94,3° | |
| 230 kHz | 0,394 | −8,09 dB | −102,2° | |
| 262 kHz | 0,334 | −9,53 dB | −109,4° | |
| 300 kHz | 0,277 | −11,2 dB | −116,5° | |
| 400 kHz | 0,177 | −15,0 dB | −130,2° | |
| 500 kHz | 0,121 | −18,4 dB | −139,3° | |
| 700 kHz | 0,066 | −23,7 dB | −150,3° | |
| 1 MHz | 0,033 | −29,6 dB | −159,0° | |
| 2 MHz | 0,0085 | −41,4 dB | −169,4° | |

Acima de 300 kHz o CH2 fica pequeno. Baixe a escala dele para o sinal ocupar a tela e, depois, repita a calibração com as duas pontas na entrada **nas escalas usadas**. Com o TL074 (≈ 3 MHz de GBW), a fase acima de ~150 kHz sai alguns graus mais atrasada que a da tabela (cerca de −95° em 185,5 kHz). Perto de 1 a 2 MHz, um Sallen-Key com amplificador real costuma parar de atenuar (o sinal passa pelo C2 até a saída). Se isso aparecer, é um resultado, não um erro.

- [ ] **Distorção em 10 kHz (comparação com a placa):** seno de 10 kHz, ~2 Vpp, CH2 na saída, 50 µs/div, **Sample** → Save All. Esperado: sem os picos no cruzamento por zero.
- [ ] **Mesmo ponto na placa:** com a placa ligada, seno de 10 kHz pelo gerador DDS, **nó B** (pino 7 do TL074, saída do filtro da placa), ponta 10X, 50 µs/div, Sample → Save All. É o par "com o layout" × "sem o layout".
- [ ] **Degrau (opcional):** onda quadrada de 1 kHz e ~0,5 Vpp na entrada, CH1 entrada, CH2 saída, 2,5 µs/div, Average 64. Esperado: subida de 10 a 90 % em ~2,9 µs, sem sobressinal.

Salve em `analog/resultados/correcoes/03_filtro_aranha/`, uma subpasta por frequência.
