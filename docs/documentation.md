# Documentação do Circuito Digital Genius

## 📋 Índice
1. [Visão Geral](#visão-geral)
2. [Arquitetura do Circuito](#arquitetura-do-circuito)
3. [Componentes e Funções](#componentes-e-funções)
4. [Fluxo de Sinais](#fluxo-de-sinais)
5. [Estados de Operação](#estados-de-operação)
6. [Análise das Tabelas-Verdade](#análise-das-tabelas-verdade)

---

## 🎯 Visão Geral

O **Circuito Genius** é um sistema digital sequencial que implementa um jogo da memória eletrônico utilizando exclusivamente componentes de eletrônica digital discreta (família 74HC/CD4000). O sistema opera sem microcontroladores, demonstrando a aplicação prática de conceitos fundamentais de lógica digital.

### Objetivo do Sistema
- Gerar sequências pseudo-aleatórias de cores (LEDs)
- Armazenar a sequência correta em memória volátil
- Permitir que o jogador replique a sequência
- Validar a resposta e gerenciar progressão de níveis

---

## 🔧 Arquitetura do Circuito

O circuito é organizado em **5 blocos funcionais principais**:

```
┌─────────────────────────────────────────────────────────────┐
│                    BLOCO 1: GERAÇÃO                          │
│  74HC4040 (Contador) → Gera endereços e valores aleatórios  │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ↓
┌─────────────────────────────────────────────────────────────┐
│                BLOCO 2: ARMAZENAMENTO                        │
│     74HC574 (Flip-Flop D) → Memória da sequência            │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ↓
┌─────────────────────────────────────────────────────────────┐
│              BLOCO 3: CONTROLE DE FLUXO                      │
│  74HC85 (Comparador) + 74HC153 (Multiplexador)              │
│  → Determina modo (Exibição/Resposta) e seleciona memória   │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ↓
┌─────────────────────────────────────────────────────────────┐
│                BLOCO 4: INTERFACE VISUAL                     │
│   74HC139 (Decodificador) → Aciona LEDs coloridos           │
└─────────────────────────────────────────────────────────────┘
                     
┌─────────────────────────────────────────────────────────────┐
│              BLOCO 5: VALIDAÇÃO DE JOGADA                    │
│  Diodos + 74HC86 (XOR) → Compara Memória vs Jogador         │
└─────────────────────────────────────────────────────────────┘
```

---

## 🧩 Componentes e Funções

### BLOCO 1: Geração de Sequência

#### **74HC4040 - Contador Binário de 12 Estágios**

**Função no Circuito:**
- **Gerador de Números Pseudo-Aleatórios**: Opera continuamente em alta velocidade. O valor binário presente nas saídas no momento da "captura" é imprevisível para o jogador, servindo como fonte de aleatoriedade.
- **Gerador de Endereços**: Fornece endereços sequenciais para percorrer a sequência de cores durante o jogo.

**Pinos Relevantes:**
- `CLK (entrada)`: Recebe pulsos de clock de base de tempo
- `Q0, Q1, Q2, Q3... (saídas)`: Saídas binárias representando a contagem
- `MR (reset)`: Zera o contador

**Operação:**
```
Clock Pulse → Contador incrementa → Saídas Qn mudam
Valor atual = imprevisível para humano = "aleatório"
```

---

### BLOCO 2: Armazenamento de Dados

#### **74HC574 - Octal D-Type Flip-Flop**

**Função no Circuito:**
- **Memória da Sequência Correta**: Armazena o código binário de 2 bits que representa a cor correta que o jogador deve acertar.
- **Registro Estável**: Mantém o valor até receber novo pulso de clock na entrada `CP`.

**Pinos Relevantes:**
- `D0-D7 (entradas)`: Entradas de dados conectadas ao contador
- `Q0-Q7 (saídas)`: Saídas que retêm o valor armazenado
- `CP (clock)`: Borda de subida captura e armazena os dados
- `OE (output enable)`: Habilita as saídas (geralmente em nível baixo)

**Operação:**
```
Borda ↑ em CP → Captura dados de D0-D7 → Armazena em Q0-Q7
Valor permanece até próximo clock → Referência para validação
```

---

### BLOCO 3: Controle de Fluxo

#### **74HC85 - Comparador de Magnitude de 4 Bits**

**Função no Circuito:**
- **Controlador de Turnos**: Compara o **Ponteiro** (posição atual na sequência) com o **Nível** (tamanho da sequência).
- **Determina o Modo de Operação**:
  - Se `Ponteiro < Nível` → Modo **EXIBIÇÃO** (mostrando sequência)
  - Se `Ponteiro ≥ Nível` → Modo **RESPOSTA** (aguardando jogador)

**Pinos Relevantes:**
- `A0-A3`: Entrada A (Ponteiro)
- `B0-B3`: Entrada B (Nível)
- `A>B, A=B, A<B (saídas)`: Indicam a relação entre A e B

**Operação:**
```
Ponteiro = 2, Nível = 5 → A<B = 1 → Ainda exibindo
Ponteiro = 5, Nível = 5 → A=B = 1 → Fim da exibição, aguarda resposta
```

#### **74HC153 - Multiplexador Dual 4-para-1**

**Função no Circuito:**
- **Seletor de Fonte de Dados**: Escolhe entre mostrar dados da **Memória** (sequência armazenada) ou da **Entrada do Jogador** (botão pressionado).
- **Ponte entre Blocos**: Conecta a lógica de controle com a interface visual.

**Pinos Relevantes:**
- `I0a, I0b, I0c, I0d`: Entradas de dados (canal A)
- `I1a, I1b, I1c, I1d`: Entradas de dados (canal B)
- `S0, S1`: Sinais de seleção
- `Za, Zb`: Saídas selecionadas

**Operação:**
```
Modo EXIBIÇÃO → S1S0 = 00 → Seleciona I0 (Memória) → Envia para Decodificador
Modo RESPOSTA → S1S0 = 01 → Seleciona I1 (Botão) → Envia para Validação
```

---

### BLOCO 4: Interface Visual

#### **74HC139 - Decodificador 2-para-4 (Active Low)**

**Função no Circuito:**
- **Conversor de Código Binário para Cor**: Recebe 2 bits e ativa o LED correspondente.
- **Driver de LEDs**: Fornece o acionamento em lógica negativa (Active Low).

**Mapeamento de Cores:**
| Bit1 | Bit0 | Saída Ativa | LED    | Código Decimal |
|------|------|-------------|--------|----------------|
| 0    | 0    | Y0          | 🔴 Vermelho | 0              |
| 0    | 1    | Y1          | 🟢 Verde    | 1              |
| 1    | 0    | Y2          | 🔵 Azul     | 2              |
| 1    | 1    | Y3          | 🟡 Amarelo  | 3              |

**Operação:**
```
Entrada: [Bit0=1, Bit1=0] → Código 01 (decimal 1)
Saídas: [Y0=1, Y1=0, Y2=1, Y3=1] → LED Verde acende
```

---

### BLOCO 5: Validação de Jogada

#### **Matriz de Diodos (D1-D8) - Codificador de Botões**

**Função no Circuito:**
- **Conversor de Entrada Mecânica**: Transforma o pressionamento de 1 dos 4 botões em um código binário de 2 bits.
- **Codificação Passiva**: Usa diodos para criar uma matriz OR passiva.

**Mapeamento de Botões:**
| Botão | Cor      | Bit1 | Bit0 | Código |
|-------|----------|------|------|--------|
| BTN0  | Vermelho | 0    | 0    | 00     |
| BTN1  | Verde    | 0    | 1    | 01     |
| BTN2  | Azul     | 1    | 0    | 10     |
| BTN3  | Amarelo  | 1    | 1    | 11     |

#### **74HC86 - Porta XOR Quádrupla**

**Função no Circuito:**
- **Detector de Diferença**: Compara bit a bit a cor esperada (memória) com a cor pressionada (botão).
- **Gerador de Sinal de Erro**: Se qualquer bit for diferente, sinaliza erro.

**Operação:**
```
Memória: [Bit0=1, Bit1=0] → Verde (01)
Botão:   [Bit0=1, Bit1=1] → Amarelo (11)

XOR_Bit0: 1 ⊕ 1 = 0 (igual)
XOR_Bit1: 0 ⊕ 1 = 1 (diferente!)

OR(XOR_Bit0, XOR_Bit1) = OR(0, 1) = 1 → ERRO → GAME OVER
```

---

## 🔄 Fluxo de Sinais

### Fluxo Principal: Entrada do Jogador → Validação

```
┌──────────────┐
│  JOGADOR     │ Pressiona Botão (BTN2 - Azul)
└──────┬───────┘
       │
       ↓
┌──────────────────────────────────────────────┐
│ CODIFICADOR DE DIODOS                        │
│ BTN2 pressionado → [Bit0=0, Bit1=1]         │
└──────┬───────────────────────────────────────┘
       │
       ↓
┌──────────────────────────────────────────────┐
│ PONTEIRO (Contador 4520)                     │
│ Valor atual: 3                                │
└──────┬───────────────────────────────────────┘
       │
       ↓
┌──────────────────────────────────────────────┐
│ COMPARADOR (74HC85)                          │
│ Compara: Ponteiro (3) vs Nível (3)          │
│ Resultado: A=B → Modo RESPOSTA               │
└──────┬───────────────────────────────────────┘
       │
       ↓
┌──────────────────────────────────────────────┐
│ MULTIPLEXADOR (74HC153)                      │
│ Seleção: S1S0 = 01 (Entrada do Jogador)     │
│ Passa: [Bit0=0, Bit1=1] para próximo estágio│
└──────┬───────────────────────────────────────┘
       │
       ├─────────────────┬────────────────────────┐
       ↓                 ↓                        ↓
┌──────────────┐  ┌──────────────┐  ┌──────────────────┐
│ DECODIFICADOR│  │ DETECTOR DE  │  │ MEMÓRIA (574)    │
│ (74HC139)    │  │ ERRO (XOR)   │  │ Valor esperado:  │
│ Aciona LED   │  │ Compara com  │  │ [Bit0=0, Bit1=1] │
│ 🔵 Azul      │  │ Memória      │  └──────────────────┘
└──────────────┘  └──────┬───────┘
                         │
                         ↓
                  ┌──────────────┐
                  │ XOR: 0⊕0=0   │
                  │      1⊕1=0   │
                  │ OR(0,0)=0    │
                  │ → ACERTO! ✓  │
                  └──────────────┘
```

---

## 🎮 Estados de Operação

### Estado 1: GERAÇÃO DE SEQUÊNCIA

**Quando:** Início de cada nível ou após reset

**Ação:**
1. Contador 74HC4040 opera em alta velocidade
2. Ao receber comando "GRAVAR", captura valor atual
3. 74HC574 armazena o código da cor na memória

**Sinais:**
- Clock → Contador incrementa continuamente
- Sinal GRAVAR → FlipFlop captura dados

---

### Estado 2: EXIBIÇÃO DA SEQUÊNCIA

**Quando:** `Ponteiro < Nível`

**Ação:**
1. Comparador detecta: `A<B = 1`
2. Multiplexador seleciona entrada I0 (Memória)
3. Decodificador aciona LED correspondente
4. Sistema exibe sequência completa para o jogador

**Fluxo de Dados:**
```
Memória → Multiplexador → Decodificador → LED acende
```

---

### Estado 3: AGUARDANDO RESPOSTA

**Quando:** `Ponteiro ≥ Nível`

**Ação:**
1. Comparador detecta: `A=B = 1`
2. Multiplexador seleciona entrada I1 (Botões)
3. Sistema aguarda pressionamento de botão
4. Mantém estado até receber entrada

**Fluxo de Dados:**
```
Botões → Codificador → Multiplexador → (aguardando validação)
```

---

### Estado 4: VALIDAÇÃO

**Quando:** Botão é pressionado no Estado 3

**Ação:**
1. Codificador converte botão em código binário
2. Detector de Erro compara com memória (bit a bit via XOR)
3. Resultado determina próximo estado:
   - **Sem erro (XOR=0):** Avança ponteiro, continua no nível
   - **Com erro (XOR=1):** Ativa GAME OVER, reseta sistema

**Lógica de Erro:**
```
SE (Memória_Bit0 ≠ Botão_Bit0) OU (Memória_Bit1 ≠ Botão_Bit1)
ENTÃO Erro = 1 → GAME OVER
SENÃO Erro = 0 → Avança
```

---

## 📊 Análise das Tabelas-Verdade

### Tabela do Multiplexador (74HC153)

**Insight:** O multiplexador é o "cérebro decisório" do sistema. Seus sinais de seleção `S1S0` determinam toda a lógica de alternância entre modos.

**Exemplo de Linha Relevante:**
```
I0=1, I1=0, S0=0, S1=0 → Saída = 1 (Seleciona I0 - Memória)
I0=1, I1=0, S0=1, S1=0 → Saída = 0 (Seleciona I1 - Botão)
```

### Tabela do Detector de Erro (XOR)

**Insight:** A tabela demonstra claramente a lógica de validação. Apenas quando **todos os bits** são iguais o sistema permite avanço.

**Cenários de Erro:**
```
Memória: VERDE (01) vs Botão: AMARELO (11) → Erro=1
Memória: AZUL (10) vs Botão: AZUL (10) → Erro=0 ✓
```

### Fluxo Completo: Jogador → Multiplexador

**Variáveis de Entrada:**
- `Click_Jogador`: Indica ação do usuário
- `Ponteiro_Bit0, Ponteiro_Bit1`: Posição atual
- `Nivel_Bit0, Nivel_Bit1`: Tamanho da sequência

**Variáveis de Saída:**
- `Modo_Exibicao`: 1 = Exibindo sequência, 0 = Aguardando
- `Modo_Resposta`: 1 = Validando entrada, 0 = Exibindo
- `Fonte_Dados`: "MEMORIA" ou "JOGADOR"

**Exemplo de Linha Crítica:**
```
Ponteiro=3, Nivel=3 → Modo_Exibicao=0, Modo_Resposta=1, Fonte=JOGADOR
```
→ **Sistema mudou de modo automaticamente ao atingir igualdade**

---

## 🔍 Rastreamento de Sinais - Exemplo Prático

### Cenário: Jogador no Nível 2, acertando a primeira cor

**Entrada Inicial:**
- Nível = 2 (sequência tem 2 cores)
- Ponteiro = 0 (início)
- Memória = VERDE (01)

**Passo 1: Exibição**
```
Ponteiro (0) < Nível (2) → A<B = 1
→ Multiplexador seleciona I0 (Memória)
→ Memória envia: [Bit0=1, Bit1=0]
→ Decodificador: Y1 = 0 (Active Low)
→ LED VERDE acende 🟢
```

**Passo 2: Avanço do Ponteiro**
```
Ponteiro incrementa para 1
Ponteiro (1) < Nível (2) → A<B = 1
→ Sistema continua em modo EXIBIÇÃO
→ Exibe segunda cor da sequência
```

**Passo 3: Fim da Exibição**
```
Ponteiro (2) = Nível (2) → A=B = 1
→ Multiplexador muda para I1 (Botões)
→ Sistema aguarda entrada do jogador
```

**Passo 4: Jogador Pressiona BTN1 (Verde)**
```
BTN1 pressionado → Codificador: [Bit0=1, Bit1=0]
→ Multiplexador envia para:
   a) Decodificador: LED Verde acende (feedback visual)
   b) Detector de Erro: Compara com Memória

Detector de Erro:
  Memória: [1, 0]
  Botão:   [1, 0]
  XOR_Bit0: 1⊕1 = 0
  XOR_Bit1: 0⊕0 = 0
  OR(0, 0) = 0 → SEM ERRO ✓

→ Ponteiro reseta para 0
→ Nível incrementa para 3
→ Sistema retorna ao Estado 1 (Gerar nova sequência)
```

---

## 🎯 Saída Final do Sistema

A **saída final** do circuito (`circuit.py`) representa:

1. **Sinal Visual (LED)**: Cor atualmente sendo exibida ou selecionada pelo jogador
2. **Sinal de Validação**: Bit de ERRO (1) ou ACERTO (0)
3. **Sinal de Estado**: Modo atual (EXIBIÇÃO, RESPOSTA, GAME_OVER)
4. **Sinais de Controle**: Valores do Ponteiro e Nível para gerenciamento da progressão

**Formato de Saída Completo:**
```python
{
    'clock_count': 15,           # Pulsos de clock totais
    'pointer': 2,                # Posição na sequência
    'level': 3,                  # Nível atual do jogo
    'mode': 'WAITING',           # Estado operacional
    'sequence_value': (1, 0),    # Valor pseudo-aleatório gerado
    'memory_value': (1, 0),      # Valor armazenado (VERDE)
    'button_code': (1, 0),       # Código do botão pressionado
    'comparison': {              # Resultado do comparador
        'A>B': 0,
        'A=B': 1,
        'A<B': 0
    },
    'selected_data': (1, 0),     # Dados selecionados pelo MUX
    'led_color': 'VERDE',        # Nome da cor do LED ativo
    'led_states': (1, 0, 1, 1),  # Estados dos 4 LEDs (Y0-Y3)
    'game_over': False,          # Flag de fim de jogo
    'status': 'CORRECT'          # Status da jogada
}
```

---

## 📚 Conclusão

Este circuito demonstra:
- **Sincronização de sinais** através de contadores e flip-flops
- **Lógica combinacional** para decisões instantâneas
- **Máquina de estados** implementada com lógica discreta
- **Interface homem-máquina** através de codificação binária

A implementação em Python (`circuit.py`) simula fielmente o comportamento dos componentes físicos, permitindo validação lógica antes da montagem física do protótipo.

---

**Documentação gerada para o projeto de Eletrônica Digital - UEMA 2025**
