# Análise do Circuito: Jogo da Memória (Genius)

Este documento descreve o funcionamento detalhado do circuito esquemático, explicando o fluxo de dados, a origem dos sinais e seus destinos. O circuito implementa um jogo de memória sequencial.

## 1. Visão Geral do Fluxo de Dados

O sistema opera em um ciclo fechado de **Geração -> Exibição -> Interação -> Verificação**.

1.  **Geração**: Uma sequência aleatória é criada e salva na Memória.
2.  **Exibição**: O sistema lê a Memória passo-a-passo e acende os LEDs correspondentes.
3.  **Interação**: O jogador pressiona botões tentando replicar a sequência.
4.  **Verificação**: O circuito compara *em tempo real* o que está na Memória com o que o jogador pressionou.

---

## 2. Detalhamento dos Blocos

### A. Geração e Armazenamento (O "Cérebro")
*Componentes: CONTADOR (74HC4040), MEMORIA (74HC574)*

*   **De onde vem:** O `CONTADOR` 4040 recebe um clock rápido (`CLK`) e gera contagens binárias contínuas em suas saídas Q0-Q7.
*   **O que faz:** Quando o botão `START` é pressionado, o sinal `OE` (Output Enable) e o Clock da `MEMORIA` 574 são ativados, "congelando" o valor atual do contador dentro da memória.
*   **Para onde vai:** As 8 saídas da memória (`MEM0` a `MEM7`) contêm a sequência aleatória de 4 passos (cada passo usa 2 bits). Elas vão diretamente para as entradas do **MULTIPLEXADOR**.

### B. Controle de Sequência (O "Maestro")
*Componentes: PONTEIRO:A (74HC4520), NIVEL:B (74HC4520)*

*   **PONTEIRO (Endereço Atual):**
    *   **De onde vem:** Recebe clock do sistema ou do jogador (via lógica de clock U8/U9).
    *   **O que faz:** Conta qual passo da sequência estamos verificando agora (0, 1, 2 ou 3).
    *   **Para onde vai:** Seus bits `Q0` e `Q1` vão para as entradas de seleção (`A`, `B`) do **MULTIPLEXADOR**. Isso diz ao MUX qual pedaço da memória ler.

*   **NIVEL (Tamanho da Sequência):**
    *   **De onde vem:** Incrementado cada vez que o jogador completa uma sequência com sucesso (`FIM_SEQ`).
    *   **Para onde vai:** Vai para o **COMPARADOR** para definir até onde o Ponteiro deve contar.

### C. Seleção de Dados (O "Filtro")
*Componente: MULTIPLEXADOR (74HC153)*

Este é o coração da lógica de seleção.

*   **Entradas (Dados):** Recebe os 8 bits da `MEMORIA` (`MEM0` a `MEM7`).
*   **Entradas (Seleção):** Recebe o endereço do `PONTEIRO` (bits A e B).
*   **Funcionamento:** Com base no endereço do Ponteiro, ele escolhe 2 bits da memória para deixar passar.
    *   Se Ponteiro = 0, passa `MEM0` e `MEM1`.
    *   Se Ponteiro = 1, passa `MEM2` e `MEM3`.
    *   Etc.
*   **Saídas:** Gera dois sinais fundamentais: `MUX_A` e `MUX_B`.
*   **Para onde vai:** O sinal se divide em dois caminhos críticos:
    1.  Para o **DECODIFICADOR** (para acender o LED correto).
    2.  Para as portas **XOR** (para comparar com o botão do jogador).

### D. Exibição (Os "Olhos")
*Componente: DECODIFICADOR:A (74HC139)*

*   **De onde vem:** Recebe `MUX_A` e `MUX_B` do Multiplexador.
*   **O que faz:** Traduz o código binário de 2 bits em 1 de 4 saídas ativas (Y0, Y1, Y2, Y3).
*   **Para onde vai:** Aciona os LEDs (Vermelho, Verde, Azul, Amarelo).

### E. Entrada do Jogador (As "Mãos")
*Componentes: Botões, Resistores, Diodos (D1-D8)*

*   **De onde vem:** Ação física do usuário.
*   **O que faz:**
    1.  Gera um pulso de clock (`CLK_JOGADOR`) para avançar o Ponteiro.
    2.  Codifica qual botão foi apertado em 2 bits (`BIT 0` e `BIT 1`) usando uma matriz de diodos.
*   **Para onde vai:** Os bits gerados vão para as portas **XOR**.

### F. Verificação de Erro (O "Juiz")
*Componentes: Portas XOR (U1, U2), Portas OR (U3), AND (U4, U6)*

*   **A Lógica da Verdade:**
    *   Uma porta **XOR** (Ou Exclusivo) compara duas entradas. Se forem **iguais**, a saída é 0 (Sem Erro). Se forem **diferentes**, a saída é 1 (Erro).
*   **Comparação:**
    *   `U1` compara: `MUX_A` (O que a memória diz que deve ser) vs `BIT 0` (O que o jogador apertou).
    *   `U2` compara: `MUX_B` (O que a memória diz que deve ser) vs `BIT 1` (O que o jogador apertou).
*   **Resultado:**
    *   Se o jogador acertar, as saídas das XOR são 0. O jogo continua.
    *   Se o jogador errar, uma das XOR vai para 1. Isso aciona o sinal `SAIDA_ERRO`, que através da lógica de controle, pode parar o jogo (`GAME OVER`).

### G. Gerenciamento de Estado
*Componentes: COMPARADOR (74HC85), Flip-Flop (74HC74)*

*   **COMPARADOR:** Compara o valor do `PONTEIRO` com o `NIVEL`. Se o Ponteiro for maior que o Nível (`A>B`), gera o sinal `FIM_SEQ`, indicando que o jogador completou a rodada atual. Isso reseta o ponteiro e incrementa o nível.
*   **FLIP-FLOP (Gerente):** Armazena o estado de "Game Over". Se um erro for detectado, ele trava o sistema, impedindo novas jogadas até o reset.

---

## Resumo do Caminho do Sinal (Exemplo de uma Rodada)

1.  **Memória** tem o valor `10` (Binário 2) no endereço 0.
2.  **Ponteiro** está em 0.
3.  **Multiplexador** lê o endereço 0 da memória e coloca `1` em `MUX_B` e `0` em `MUX_A`.
4.  **Decodificador** recebe `10`, acende o **LED Azul**.
5.  **Jogador** vê o LED Azul e aperta o botão Azul.
6.  **Botão Azul** gera `BIT 1 = 1` e `BIT 0 = 0`.
7.  **XOR** compara:
    *   `MUX_B (1)` vs `BIT 1 (1)` -> Igual (0)
    *   `MUX_A (0)` vs `BIT 0 (0)` -> Igual (0)
8.  **Resultado:** Sem erro. O clock do jogador avança o **Ponteiro** para 1. O ciclo recomeça.
