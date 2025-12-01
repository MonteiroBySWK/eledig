# NOMENCLATURA DE PINOS E ORIGEM DOS BITS

## 📋 ÍNDICE

1. [Introdução](#introdução)
2. [Convenções de Nomenclatura](#convenções-de-nomenclatura)
3. [Mapeamento de Componentes](#mapeamento-de-componentes)
4. [Origem dos Bits BIT0 e BIT1](#origem-dos-bits-bit0-e-bit1)
5. [Fluxo de Dados Completo](#fluxo-de-dados-completo)
6. [Referências Cruzadas](#referências-cruzadas)

---

## 🎯 INTRODUÇÃO

Este documento detalha a nomenclatura dos pinos utilizados nos arquivos CSV de tabelas-verdade, estabelecendo uma correspondência direta com os pinos físicos dos circuitos integrados conforme especificados nos datasheets e no diagrama do circuito Genius.

**Objetivo:** Permitir a implementação física do circuito na Nota 3, fornecendo os nomes exatos dos pinos para montagem e debug.

---

## 📝 CONVENÇÕES DE NOMENCLATURA

### Padrão Geral
- **Pinos de Entrada:** Nomeados conforme função (ex: `MEM0`, `Sel_A`, `BTN_VERMELHO`)
- **Pinos de Saída:** Prefixo `Q` para saídas de estado, `MUX_` para saídas processadas
- **Sinais Lógicos:** `_MEM` para memória, `_BTN` para botões, `_OUT` para saídas finais

### Notação de Bits
- **BIT0 ou A:** Bit menos significativo (LSB - Least Significant Bit)
- **BIT1 ou B:** Bit mais significativo (MSB - Most Significant Bit) em sistema de 2 bits

---

## 🔌 MAPEAMENTO DE COMPONENTES

### 1. **74HC4040 - Contador Binário de 12 Estágios**

**Função no circuito:** Geração pseudo-aleatória e endereçamento de sequência

| Pino Físico | Nome no CSV | Descrição | Uso no Circuito |
|-------------|-------------|-----------|-----------------|
| 10 | CLK | Clock Input | Entrada de pulsos de clock |
| 9 | Q0 | A_MEM_Q0 | **BIT0 da cor aleatória** |
| 7 | Q1 | A_MEM_Q1 | **BIT1 da cor aleatória** |
| 6 | Q2 | A_MEM_Q2 | Endereçamento |
| 5 | Q3 | A_MEM_Q3 | Endereçamento |
| 11 | RESET | Reset assíncrono | Reset do sistema |

**IMPORTANTE:** Q0 e Q1 são a **origem primária** dos bits de cor no modo geração.

---

### 2. **74HC574 - Octal D-Type Flip-Flop**

**Função no circuito:** Memória da sequência correta

| Pino Físico | Nome no CSV | Descrição | Uso no Circuito |
|-------------|-------------|-----------|-----------------|
| 2 | D0 | Data Input 0 | Conectado a Q0 do contador |
| 3 | D1 | Data Input 1 | Conectado a Q1 do contador |
| 11 | CP | Clock Pulse | Armazena na borda de subida |
| 19 | Q0 | MEM0 | **Bit 0 armazenado** |
| 18 | Q1 | MEM1 | **Bit 1 armazenado** |
| 1 | OE | Output Enable | Habilitação (ativo baixo) |

**IMPORTANTE:** MEM0 a MEM7 representam a **sequência de cores** armazenada.

---

### 3. **74HC153 - Multiplexador Dual 4-para-1**

**Função no circuito:** Seleciona qual par de bits da memória será lido

**⚠️ IMPORTANTE:** O 74HC153 possui **DOIS multiplexadores** no mesmo CI:
- **Multiplexador 1:** Processa bits pares (MEM0, MEM2, MEM4, MEM6) → saída MUX_A
- **Multiplexador 2:** Processa bits ímpares (MEM1, MEM3, MEM5, MEM7) → saída MUX_B

| Pino Físico | Nome no Circuito | Nome CSV | Uso no Circuito |
|-------------|------------------|----------|-----------------|
| **MULTIPLEXADOR 1** | | | |
| 6 | MEM0 | MEM0 | MUX1 entrada 0 - memória par |
| 5 | MEM2 | MEM2 | MUX1 entrada 1 - memória par |
| 4 | MEM4 | MEM4 | MUX1 entrada 2 - memória par |
| 3 | MEM6 | MEM6 | MUX1 entrada 3 - memória par |
| 7 | MUX_A | MUX_A | **Saída MUX1** → vai para decodificador |
| 1 | 1E | - | Enable MUX1 (ativo baixo) |
| **MULTIPLEXADOR 2** | | | |
| 10 | MEM1 | MEM1 | MUX2 entrada 0 - memória ímpar |
| 11 | MEM3 | MEM3 | MUX2 entrada 1 - memória ímpar |
| 12 | MEM5 | MEM5 | MUX2 entrada 2 - memória ímpar |
| 13 | MEM7 | MEM7 | MUX2 entrada 3 - memória ímpar |
| 9 | MUX_B | MUX_B | **Saída MUX2** → vai para decodificador |
| 15 | 2E | - | Enable MUX2 (ativo baixo) |
| **SELEÇÃO** | | | |
| 14 | A | Sel_A | Seleção bit 0 (Ponteiro Q0) |
| 2 | B | Sel_B | Seleção bit 1 (Ponteiro Q1) |

**Tabela de Seleção:**
```
Sel_B Sel_A | MUX_A (saída 1Y) | MUX_B (saída 2Y)
------------|------------------|------------------
0     0     | MEM0             | MEM1
0     1     | MEM2             | MEM3
1     0     | MEM4             | MEM5
1     1     | MEM6             | MEM7
```

---

### 4. **74HC139 - Decodificador Dual 2-para-4**

**Função no circuito:** Ativa LED correspondente à cor

| Pino Físico | Nome no Circuito | Nome CSV | Uso no Circuito |
|-------------|------------------|----------|-----------------|
| 2 | MUX_A | MUX_A | Bit 0 da cor (LSB) |
| 3 | MUX_B | MUX_B | Bit 1 da cor (MSB) |
| 4 | RED | Y0 | **LED Vermelho** (ativo baixo) |
| 5 | GREEN | Y1 | **LED Verde** (ativo baixo) |
| 6 | BLUE | Y2 | **LED Azul** (ativo baixo) |
| 7 | YELLOW | Y3 | **LED Amarelo** (ativo baixo) |

**Mapeamento de Cores:**
```
MUX_B MUX_A | LED Ativo
------------|------------
0     0     | Vermelho
0     1     | Verde
1     0     | Azul
1     1     | Amarelo
```

---

### 5. **74HC85 - Comparador de Magnitude 4-bit**

**Função no circuito:** Compara ponteiro vs nível para determinar modo de operação

| Pino Físico | Nome no CSV | Descrição | Uso no Circuito |
|-------------|-------------|-----------|-----------------|
| 10 | A0 | Ponteiro | Ponteiro LSB |
| 12 | A1 | - | Ponteiro bit 1 |
| 9 | B0 | Nivel | Nível LSB |
| 11 | B1 | - | Nível bit 1 |
| 7 | QA<B | QA<B | **Modo Exibição** (Ponteiro < Nível) |
| 6 | QA=B | FIM_SEQ | **Fim da Sequência** (Reset) |
| 5 | QA>B | QA>B | Não utilizado |

---

### 6. **74HC86 - Porta XOR (Detector de Erro)**

**Função no circuito:** Compara bit a bit a memória com o botão pressionado

| Pino Físico | Nome no CSV | Descrição | Uso no Circuito |
|-------------|-------------|-----------|-----------------|
| 1 | 1A | MUX_A | Bit 0 da Memória (via MUX) |
| 2 | 1B | Jogador_BIT0 | Bit 0 do Botão |
| 3 | 1Y | - | Erro Bit 0 |
| 4 | 2A | MUX_B | Bit 1 da Memória (via MUX) |
| 5 | 2B | Jogador_BIT1 | Bit 1 do Botão |
| 6 | 2Y | - | Erro Bit 1 |

**Lógica de Erro:**
`Erro = (MUX_A XOR Jogador_BIT0) OR (MUX_B XOR Jogador_BIT1)`
| 9 | B0 | Input B bit 0 | Nível LSB |
| 11 | B1 | Input B bit 1 | Nível bit 1 |
| 14 | B2 | Input B bit 2 | Nível bit 2 |
| 1 | B3 | Input B bit 3 | Nível MSB |
| 5 | QA>B | Output A>B | A maior que B |
| 6 | QA=B | Output A=B | A igual a B |
| 7 | QA<B | Output A<B | **A menor que B** |

**Lógica de Modos:**
```
Comparação        | Modo        | Ação
------------------|-------------|------------------------
Ponteiro < Nível  | EXIBIÇÃO    | MUX seleciona MEMÓRIA
Ponteiro >= Nível | RESPOSTA    | MUX seleciona JOGADOR
```

---

### 6. **Matriz de Diodos (D1-D8)**

**Função no circuito:** Codifica botões pressionados em código binário

| Entrada | Nome no CSV | Descrição | Diodos Conectados | Saída Binária |
|---------|-------------|-----------|-------------------|---------------|
| - | SW0_Vermelho | Botão Vermelho | Nenhum | `OUT = 00` |
| - | SW1_Verde | Botão Verde | D1 → OUT_BIT0 | `OUT = 01` |
| - | SW2_Azul | Botão Azul | D2 → OUT_BIT1 | `OUT = 10` |
| - | SW3_Amarelo | Botão Amarelo | D1 + D2 | `OUT = 11` |

| Saída | Nome no CSV | Descrição | Origem |
|-------|-------------|-----------|--------|
| - | OUT_BIT0 | Bit 0 do botão | Diodos D1, D3, D5, D7 (LSB) |
| - | OUT_BIT1 | Bit 1 do botão | Diodos D2, D4, D6, D8 (MSB) |

**IMPORTANTE:** Esta é a **origem dos bits do jogador** que serão comparados com a memória.

---

### 7. **74HC86 - Porta XOR Quad**

**Função no circuito:** Detecta erro comparando memória vs jogador (Tabela 2 do relatório)

| Pino Físico | Nome no CSV | Descrição | Uso no Circuito |
|-------------|-------------|-----------|-----------------|
| 1 | - | XOR1 Input A | Q0_MEM (bit 0 memória) |
| 2 | - | XOR1 Input B | OUT_BIT0_BTN (bit 0 jogador) |
| 3 | - | XOR1 Output | Erro no bit 0 |
| 4 | - | XOR2 Input A | Q1_MEM (bit 1 memória) |
| 5 | - | XOR2 Input B | OUT_BIT1_BTN (bit 1 jogador) |
| 6 | - | XOR2 Output | Erro no bit 1 |

| Saída Final | Nome no CSV | Descrição |
|-------------|-------------|-----------|
| - | ERROR_OUT | Resultado final (0=Acerto, 1=Erro) |

**Lógica XOR:**
```
MEM | BTN | XOR | Resultado
----|-----|-----|----------
 0  |  0  |  0  | ACERTO
 0  |  1  |  1  | ERRO
 1  |  0  |  1  | ERRO
 1  |  1  |  0  | ACERTO
```

**Porta OR final:** `ERROR_OUT = XOR_BIT0 OR XOR_BIT1`

---

## 🔍 ORIGEM DOS BITS BIT0 E BIT1

### **Contexto de Origem**

Os bits BIT0 e BIT1 aparecem em **três contextos distintos** no circuito:

#### 1. **Geração Aleatória (Contador 74HC4040)**
```
Origem: Pinos Q0 e Q1 do contador 74HC4040
├─ BIT0 ← Q0 (pino 9)
└─ BIT1 ← Q1 (pino 7)

Uso: Gera valor pseudo-aleatório para nova cor na sequência
Momento: Durante gravação de nova etapa do jogo
```

#### 2. **Memória (Flip-Flop 74HC574)**
```
Origem: Pinos Q0 e Q1 do flip-flop 74HC574
├─ Q0_MEM ← Armazenamento de D0 (que veio de Q0 do contador)
└─ Q1_MEM ← Armazenamento de D1 (que veio de Q1 do contador)

Uso: Mantém a cor correta que o jogador deve acertar
Momento: Durante exibição e validação da resposta
```

#### 3. **Entrada do Jogador (Matriz de Diodos)**
```
Origem: Matriz de diodos D1-D8 conectada aos botões SW0-SW3
├─ OUT_BIT0 ← Resultado da matriz de diodos ímpares (D1, D3, D5, D7)
└─ OUT_BIT1 ← Resultado da matriz de diodos pares (D2, D4, D6, D8)

Uso: Codifica qual botão o jogador pressionou
Momento: Durante resposta do jogador
```

### **Fluxo de Transformação**

```
FASE 1: GERAÇÃO
┌─────────────────┐
│  74HC4040       │  Clock → Contagem → Q0, Q1 (bits aleatórios)
│  (Contador)     │
└────────┬────────┘
         │
         ▼
FASE 2: ARMAZENAMENTO
┌─────────────────┐
│  74HC574        │  D0←Q0, D1←Q1 → Armazena → Q0_MEM, Q1_MEM
│  (Memória)      │
└────────┬────────┘
         │
         ▼
FASE 3: SELEÇÃO DE FONTE
┌─────────────────────────────────┐
│  74HC153 (Multiplexador)        │
│  ┌──────────────┬──────────────┐│
│  │   MEMÓRIA    │   JOGADOR    ││
│  │  (Q0_MEM,    │  (OUT_BIT0,  ││
│  │   Q1_MEM)    │   OUT_BIT1)  ││
│  └──────────────┴──────────────┘│
│          │                       │
│          └───► 1Y (saída)        │
└──────────────┬──────────────────┘
               │
               ▼
FASE 4: DECODIFICAÇÃO VISUAL
┌─────────────────┐
│  74HC139        │  A←BIT0, B←BIT1 → Decodifica → Y0-Y3 (LEDs)
│  (Decoder)      │
└─────────────────┘

FASE 5: VALIDAÇÃO (apenas modo RESPOSTA)
┌─────────────────┐
│  74HC86 (XOR)   │  Q0_MEM ⊕ OUT_BIT0 → Compara bits
│  + 74HC32 (OR)  │  Q1_MEM ⊕ OUT_BIT1 → ERROR_OUT
└─────────────────┘
```

---

## 🌊 FLUXO DE DADOS COMPLETO

### **Modo EXIBIÇÃO (Ponteiro < Nível)**
```
1. Contador 74HC4040 gera valor aleatório → Q0, Q1
2. Flip-flop 74HC574 armazena valor → Q0_MEM, Q1_MEM
3. Comparador 74HC85 detecta: Ponteiro < Nível → QA<B = 1
4. Multiplexador 74HC153 seleciona: Entrada MEMÓRIA (Q0_MEM, Q1_MEM)
5. Decodificador 74HC139 aciona: LED correspondente (Y0-Y3)
6. Jogador visualiza e memoriza a cor
```

### **Modo RESPOSTA (Ponteiro >= Nível)**
```
1. Jogador pressiona botão → SW0/SW1/SW2/SW3
2. Matriz de diodos codifica → OUT_BIT0, OUT_BIT1
3. Comparador 74HC85 detecta: Ponteiro >= Nível → QA<B = 0
4. Multiplexador 74HC153 seleciona: Entrada JOGADOR (OUT_BIT0, OUT_BIT1)
5. Decodificador 74HC139 aciona: LED correspondente (feedback visual)
6. Detector de erro 74HC86 compara:
   ├─ Q0_MEM ⊕ OUT_BIT0 → Erro bit 0?
   ├─ Q1_MEM ⊕ OUT_BIT1 → Erro bit 1?
   └─ ERROR_OUT = Erro bit 0 OR Erro bit 1
7. Se ERROR_OUT = 0 → ACERTO (avança ponteiro)
   Se ERROR_OUT = 1 → GAME OVER (reset ponteiro e nível)
```

---

## 📚 REFERÊNCIAS CRUZADAS

### Arquivos CSV Gerados

| Arquivo CSV | Componente | Pinos Documentados |
|-------------|------------|--------------------|
| `table_MULTIPLEXER_4_TO_1.csv` | 74HC153 | 1X0-1X3, 2X0-2X3, A, B, MUX_A, MUX_B |
| `table_DECODER_2_TO_4.csv` | 74HC139 | A, B, Y0-Y3 |
| `table_COMPARATOR_4BIT.csv` | 74HC85 | A, B, QA>B, QA=B, QA<B |
| `table_DIODE_ENCODER.csv` | Matriz D1-D8 | SW0-SW3, BIT_0, BIT_1 |
| `table_ERROR_DETECTOR.csv` | 74HC86 + 74HC14 | Q0, Q1, BIT_0, BIT_1, ERROR |

### Datasheets Oficiais

- **74HC4040:** [Texas Instruments - 12-Stage Binary Counter](https://www.ti.com/lit/ds/symlink/cd74hc4040.pdf)
- **74HC574:** [Texas Instruments - Octal D-Type Flip-Flop](https://www.ti.com/lit/ds/symlink/sn74hc574.pdf)
- **74HC153:** [Texas Instruments - Dual 4-Input Multiplexer](https://www.ti.com/lit/ds/symlink/sn74hc153.pdf)
- **74HC139:** [Texas Instruments - Dual 2-to-4 Decoder](https://www.ti.com/lit/ds/symlink/sn74hc139.pdf)
- **74HC85:** [Texas Instruments - 4-bit Magnitude Comparator](https://www.ti.com/lit/ds/symlink/sn74hc85.pdf)
- **74HC86:** [Texas Instruments - Quad 2-input XOR](https://www.ti.com/lit/ds/symlink/sn74hc86.pdf)
- **1N4148:** [Diodo de Silício](https://www.vishay.com/docs/81857/1n4148.pdf)

### Documentos do Projeto

- `relatorio.md` - Relatório técnico completo com Tabelas 1 e 2
- `DOCUMENTATION.md` - Análise técnica do circuito
- `README.md` - Manual do usuário da simulação
- `components/logic_gates.py` - Implementação dos componentes (docstrings atualizadas)
- `truth_tables.py` - Gerador de tabelas-verdade (nomes de colunas atualizados)

---

## ✅ CHECKLIST DE VALIDAÇÃO

Antes da implementação física (Nota 3), verifique:

- [ ] Todos os pinos dos CIs foram identificados corretamente nos CSVs
- [ ] Origem de BIT0 e BIT1 está clara em cada contexto (contador, memória, jogador)
- [ ] Mapeamento de cores (Tabela 1) corresponde ao relatório
- [ ] Lógica de erro (Tabela 2) corresponde ao relatório
- [ ] Fluxo de dados EXIBIÇÃO → RESPOSTA está documentado
- [ ] Polaridade active-low do decoder está especificada
- [ ] Tabela de seleção do multiplexador está correta (BA = 00/01/10/11)
- [ ] Comparação ponteiro vs nível define corretamente os modos

---

**Documento criado:** 30/11/2025  
**Versão:** 1.0  
**Projeto:** Genius - Jogo da Memória Digital  
**Disciplina:** Eletrônica Digital - UEMA 2025
