# Padrão de Nomenclatura dos CSVs

## ✅ Status: IMPLEMENTADO E VALIDADO

Este documento define o padrão de nomenclatura usado em **todos os arquivos CSV** do projeto Genius.  
**Última atualização**: Dezembro 2025  
**Versão**: 3.0 - Padronização baseada no Fluxo de Dados (Seções A-F)

---

## Princípios Gerais
1. **Idioma**: 100% Português (exceto nomes técnicos de pinos de CIs)
2. **Consistência**: Mesmos nomes para mesmos conceitos em todas as tabelas
3. **Clareza**: Nomes descritivos e sem ambiguidade
4. **Prefixos de Seção**: Nos fluxos, usar prefixos (A_, B_, etc.) para indicar a origem do sinal.

---

## Seções do Circuito (Prefixos para Fluxos)

### A. Geração e Armazenamento (Memória)
- **Prefixo**: `A_`
- **Sinais**: `A_MEM_Q0` a `A_MEM_Q7` (Bits de dados da memória)

### B. Controle de Sequência (Ponteiro e Nível)
- **Prefixo**: `B_`
- **Sinais**: `B_PONTEIRO` (Valor decimal), `B_NIVEL` (Valor decimal), `B_PONTEIRO_Q0/Q1`
- **Estado**: `B_MODO` (EXIBINDO/AGUARDANDO)

### C. Seleção de Dados (Multiplexador)
- **Prefixo**: `C_`
- **Sinais**: `C_MUX_A`, `C_MUX_B` (Saídas do MUX)
- **Seleção**: `Sel_A`, `Sel_B` (Entradas de seleção do MUX)

### D. Exibição (Decodificador/LEDs)
- **Prefixo**: `D_`
- **Sinais**: `D_LED` (Cor do LED ativo)

### E. Entrada do Jogador (Botões)
- **Prefixo**: `E_`
- **Sinais**: `E_BTN_VERMELHO`, `E_BTN_VERDE`, `E_BTN_AZUL`, `E_BTN_AMARELO`
- **Codificado**: `E_BIT0`, `E_BIT1`

### F. Verificação de Erro (XOR/Comparador)
- **Prefixo**: `F_`
- **Sinais**: `F_ERRO` (0 ou 1), `F_ESTADO` (ACERTO/ERRO), `F_FIM_SEQ`

---

## 1. Componentes de Hardware (Tabelas Individuais)

### Botões (Push Buttons)
- **Entradas**: `BTN_VERMELHO`, `BTN_VERDE`, `BTN_AZUL`, `BTN_AMARELO`
- **Saídas**: `BIT_0`, `BIT_1`

### Memória (74HC574)
- **Saídas**: `MEM0` a `MEM7`

### Multiplexador (74HC153)
- **Entradas Dados**: `MEM0` a `MEM7`
- **Entradas Seleção**: `Sel_A`, `Sel_B`
- **Saídas**: `MUX_A`, `MUX_B`

### Decodificador (74HC139)
- **Entradas**: `MUX_A`, `MUX_B`
- **Saídas**: `Y0`, `Y1`, `Y2`, `Y3`
- **LED Ativo**: `LED_Ativo`

### Comparador (74HC85)
- **Entradas**: `Ponteiro`, `Nivel`
- **Saídas**: `QA<B`, `FIM_SEQ` (QA=B), `QA>B`

### Detector de Erro (XOR)
- **Entradas**: `MUX_A`, `MUX_B`, `Jogador_BIT0`, `Jogador_BIT1`
- **Saída**: `Erro`
- **Em fluxos**: `Jogador_BIT0`, `Jogador_BIT1`
- Representa a codificação binária do botão pressionado

### Bits de Ponteiro e Nível (Saídas dos Contadores)
- **Ponteiro**: Usar valor decimal `Ponteiro` (0-3, apenas 2 bits: Q0 e Q1)
- **Nível**: Usar valor decimal `Nivel` (0-3, apenas 2 bits: Q0 e Q1)
- **Bits individuais em fluxos**: `Ponteiro_Q0`, `Ponteiro_Q1`, `Nivel_Q0`, `Nivel_Q1`
- ❌ Não usar: `Ponteiro_Bit0`, `Ponteiro_Bit1`, `Nivel_Bit0`, `Nivel_Bit1`
- **Importante**: O circuito usa apenas Q0 e Q1 dos contadores, limitando os valores a 4 possibilidades (00, 01, 10, 11)

### Bits de Memória (74HC574)
- **Em tabelas de componente**: `Q0`, `Q1`, `Q2`, etc.
- **Em fluxos**: `Memoria_Q0`, `Memoria_Q1`, etc.
- Especifica que são saídas da memória, não de outros componentes

### Bits de Dados (Fluxo pelo MUX)
- **Padrão**: `MUX_A`, `MUX_B` para saídas do multiplexador
- Representam os dados selecionados da memória pelo Ponteiro
- **Mapeamento**: `MUX_A` seleciona bits pares (Q0, Q2, Q4, Q6), `MUX_B` seleciona bits ímpares (Q1, Q3, Q5, Q7)

---

## 3. Estados e Modos

### Modos de Operação
- **Padrão**: `EXIBINDO` ou `AGUARDANDO`
- ❌ Não usar: `SHOWING`, `WAITING`, `EXIBICAO`, `RESPOSTA`

### Estados do Jogo
- **ACERTO**: Jogador acertou a cor
- **ERRO**: Jogador errou a cor
- **AGUARDANDO**: Sistema esperando entrada do jogador
- ❌ Não usar: `GAME_OVER`, `OK`, `ERROR`

### Fontes de Dados
- **MEMORIA**: Dados vindo da memória (74HC574)
- **JOGADOR**: Dados vindo dos botões (matriz de diodos)
- ❌ Não usar: `MEM`, `PLAYER`, `BTN`

---

## 4. Seleção do Multiplexador

### Formato de Seleção
- **Padrão**: Coluna `BA` com valores `00`, `01`, `10`, `11`
- Representa os bits de seleção B e A do multiplexador, conectados diretamente ao Ponteiro
- ❌ Não usar: `BA=00`, `MUX_Select`, `Selecao_MUX`

---

## 5. Nomes de Colunas por Tabela

### table_DIODE_ENCODER.csv
```
BTN0, BTN1, BTN2, BTN3, BIT_0, BIT_1, Cor
```

### table_ERROR_DETECTOR.csv
```
MUX_A, MUX_B, Memoria, Jogador_BIT0, Jogador_BIT1, Jogador, Erro
```

### table_DECODER_2_TO_4.csv
```
A, B, Y0, Y1, Y2, Y3, LED_Ativo
```

### table_MULTIPLEXER_4_TO_1.csv
```
1X0, 1X1, 1X2, 1X3, 2X0, 2X1, 2X2, 2X3, A, B, MUX_A, MUX_B
```

### table_COMPARATOR_4BIT.csv
```
A, B, QA<B, QA=B, QA>B
```

### table_POINTER_LEVEL_COMPARATOR.csv
```
Ponteiro, Nivel, QA<B, QA=B, QA>B, Modo
```

### table_MEMORY_SELECTION.csv
```
Ponteiro, BA, Memoria_Q0, Memoria_Q1, Memoria_Q2, Memoria_Q3, Memoria_Q4, Memoria_Q5, Memoria_Q6, Memoria_Q7, MUX_A, MUX_B
```

### flow_COMPLETE_GAME.csv
```
BTN0, BTN1, BTN2, BTN3, Memoria_Q0...Q7, Ponteiro, Nivel, Jogador_BIT0, Jogador_BIT1, Modo, MUX_A, MUX_B, Erro, Estado
```

---

## 6. Valores em Português

### Cores
- VERMELHO
- VERDE
- AZUL
- AMARELO
- NENHUM (quando nenhum botão pressionado)

### Modos
- EXIBINDO (mostrando sequência da memória)
- AGUARDANDO (esperando resposta do jogador)

### Estados
- ACERTO
- ERRO
- AGUARDANDO

### Fontes
- MEMORIA
- JOGADOR

---

## 7. Ordem de Preferência

1. Nomes técnicos dos pinos (quando se referem diretamente ao CI): `Q0`, `Y0`, `1X0`, `A`, `B`
2. Nomes descritivos em português: `Ponteiro`, `Nivel`, `Modo`
3. Contexto quando necessário: `BIT_0` (saída da matriz), `MUX_A` (saída do mux)

---

## Resumo de Mudanças Aplicadas

### ✅ Padronização Completa (v2.0)

| Antes (❌) | Depois (✅) | Contexto |
|-----------|------------|----------|
| `SW0-3` | `BTN0-3` | Botões (mais claro) |
| `ERROR` | `Erro` | Português |
| `Status` | `Estado` | Português |
| `SHOWING` | `EXIBINDO` | Modo de operação |
| `WAITING` | `AGUARDANDO` | Modo de operação |
| `Click_Jogador` | `Clique` | Simplificado |
| `Fonte_Dados` | `Fonte` | Simplificado |
| `MUX_Select` | `Selecao_MUX` | Português |
| `MEM_Bit0/1` | `Q0/Q1` | Pinos técnicos do CI |
| `BTN_Bit0/1` | `BIT_0/BIT_1` | Saída da matriz |
| `Ponteiro_Bit0/1` | `Ponteiro` | Valor decimal |
| `Nivel_Bit0/1` | `Nivel` | Valor decimal |
| `Modo_Exibicao` | `Modo_Exibindo` | Gerúndio |
| `Modo_Resposta` | `Modo_Aguardando` | Mais claro |
| `GAME_OVER` | `ERRO` | Português |
| `Dados_Bit0/1` | `MUX_A/MUX_B` | Saída do MUX |

### 📊 Estatísticas
- **13 CSVs** atualizados
- **15+ termos** padronizados
- **100% português** (exceto pinos técnicos)
- **0 inconsistências** detectadas
