"""
Implementação de Circuitos Integrados (CIs) para o circuito Genius.
"""

from typing import List, Tuple, Dict
from components.logic_gates import XOR, OR

class Counter:
    """
    Contador binário de 12 estágios (74HC4040).
    
    CI: 74HC4040 - 12-Stage Binary Ripple Counter
    Tipo: Contador assíncrono (Ripple Counter) da família High-Speed CMOS
    
    Pinos principais:
    - CLK (pino 10): Entrada de clock (trigger na borda de descida)
    - Q0 a Q11 (pinos 9, 7, 6, 5, 3, 2, 4, 13, 12, 14, 15, 1): Saídas binárias
    - RESET (pino 11): Reset assíncrono (ativo em nível alto)
    
    Função no circuito:
    1. Geração pseudo-aleatória: Q0 e Q1 usados para gerar cores aleatórias
    2. Endereçamento: Saídas fornecem endereços para progressão da sequência
    
    A imprevisibilidade do valor no momento do "click" garante aleatoriedade.
    """
    
    def __init__(self, name: str = "Counter", bits: int = 4):
        self.name = name
        self.bits = bits
        self.max_value = (2 ** bits) - 1
    
    def calculate_output(self, inputs: List[int]) -> int:
        """
        Simula a saída do contador.
        
        Args:
            inputs: [clock_pulse_count] - número de pulsos de clock aplicados ao pino CLK
            
        Returns:
            Valor atual do contador (0 a max_value) presente nas saídas Q0-Q11
        """
        if len(inputs) != 1:
            raise ValueError(f"{self.name}: Counter requires 1 input (clock count)")
        
        clock_count = inputs[0]
        return clock_count % (self.max_value + 1)
    
    def get_binary_output(self, clock_count: int) -> List[int]:
        """
        Retorna a saída do contador em formato binário.
        
        Args:
            clock_count: Número de pulsos de clock
            
        Returns:
            Lista de bits [Q0, Q1, Q2, ...]
        """
        value = self.calculate_output([clock_count])
        binary = []
        for i in range(self.bits):
            binary.append((value >> i) & 1)
        return binary


class FlipFlopD:
    """
    Flip-Flop tipo D com trigger por borda (74HC574).
    
    CI: 74HC574 - Octal D-Type Flip-Flop com saídas 3-State
    Tipo: Registrador de 8 bits com acionamento por borda de subida
    
    Pinos principais:
    - D0 a D7 (pinos 2, 3, 4, 5, 6, 7, 8, 9): Entradas de dados
    - Q0 a Q7 (pinos 19, 18, 17, 16, 15, 14, 13, 12): Saídas (espelhamento de D)
    - CP (pino 11): Clock input (trigger na borda de subida)
    - OE (pino 1): Output Enable (ativo em nível baixo, habilita saídas)
    
    Função no circuito:
    - Armazena a "sequência correta" gerada pelo contador 74HC4040
    - Q0 e Q1 fornecem os 2 bits que representam a cor a ser memorizada
    - Mantém o valor até próximo pulso de clock ou reset
    
    Diferente de um latch transparente, atualiza APENAS na borda de subida do clock.
    """
    
    def __init__(self, name: str = "FlipFlopD", bits: int = 8):
        self.name = name
        self.bits = bits
        self.stored_value = 0
    
    def calculate_output(self, inputs: List[int]) -> int:
        """
        Simula o armazenamento de dados.
        
        Args:
            inputs: [data_value, clock_edge] 
                   - data_value: Valor presente nas entradas D0-D7
                   - clock_edge: Sinal de clock no pino CP (1 = borda de subida)
            
        Returns:
            Valor armazenado presente nas saídas Q0-Q7
        """
        if len(inputs) != 2:
            raise ValueError(f"{self.name}: FlipFlop requires [data, clock]")
        
        data_value = inputs[0]
        clock_edge = inputs[1]
        
        # Armazena na borda de subida (clock = 1)
        if clock_edge == 1:
            self.stored_value = data_value
        
        return self.stored_value
    
    def reset(self):
        """Reseta o valor armazenado."""
        self.stored_value = 0


class Multiplexer:
    """
    Multiplexador DUAL 4-para-1 (74HC153).
    
    CI: 74HC153 - Dual 4-Input Multiplexer
    Tipo: Dois multiplexadores independentes no mesmo CI, cada um com 4 entradas
    
    ⚠️ IMPORTANTE: Este CI contém DOIS multiplexadores que compartilham os sinais de seleção:
    
    Pinos principais:
    - **MULTIPLEXADOR 1:**
      * 1C0 a 1C3 (pinos 6, 5, 4, 3): Entradas de dados MUX1
      * 1Y (pino 7): Saída do MUX1
      * 1G (pino 1): Enable ativo baixo (0 = habilitado)
    
    - **MULTIPLEXADOR 2:**
      * 2C0 a 2C3 (pinos 10, 11, 12, 13): Entradas de dados MUX2
      * 2Y (pino 9): Saída do MUX2
      * 2G (pino 15): Enable ativo baixo (0 = habilitado)
    
    - **SELEÇÃO (compartilhada entre ambos):**
      * A, B (pinos 14, 2): Entradas de seleção (A=S0, B=S1)
    
    Função no circuito:
    - **MUX1 processa BIT0:** Seleciona entre Q0_MEM (memória) ou OUT_BIT0_BTN (jogador)
    - **MUX2 processa BIT1:** Seleciona entre Q1_MEM (memória) ou OUT_BIT1_BTN (jogador)
    - Seleção controlada pelo comparador 74HC85:
      * Ponteiro < Nível → BA = 00 → seleciona C0 (exibe sequência da memória)
      * Ponteiro >= Nível → BA = 01 → seleciona C1 (aguarda entrada do jogador)
    
    Tabela de seleção (ambos multiplexadores simultaneamente):
    - BA = 00 → 1Y = 1C0, 2Y = 2C0
    - BA = 01 → 1Y = 1C1, 2Y = 2C1
    - BA = 10 → 1Y = 1C2, 2Y = 2C2
    - BA = 11 → 1Y = 1C3, 2Y = 2C3
    """
    
    def __init__(self, name: str = "Multiplexer"):
        self.name = name
    
    def calculate_output(self, inputs: List[int]) -> int:
        """
        Calcula a saída de UM dos multiplexadores (pode ser reutilizado para ambos).
        
        Args:
            inputs: [C0, C1, C2, C3, A, B]
                   - C0 a C3: 4 entradas de dados (1C0-1C3 para MUX1 ou 2C0-2C3 para MUX2)
                   - A (S0): Seleção bit 0 (pino 14)
                   - B (S1): Seleção bit 1 (pino 2)
            
        Returns:
            Valor da entrada selecionada na saída Y (1Y no pino 7 ou 2Y no pino 9)
        """
        if len(inputs) != 6:
            raise ValueError(f"{self.name}: Mux requires [I0, I1, I2, I3, S0, S1]")
        
        i0, i1, i2, i3, s0, s1 = inputs
        
        # Decodifica o sinal de seleção
        select = (s1 << 1) | s0  # Forma o número binário S1S0
        
        # Seleciona a entrada correspondente
        data_inputs = [i0, i1, i2, i3]
        return data_inputs[select]


class Decoder:
    """
    Decodificador 2-para-4 (74HC139).
    
    CI: 74HC139 - Dual 2-to-4 Line Decoder/Demultiplexer
    Tipo: Decodificador duplo com saídas active-low
    
    Pinos principais (usando decoder 1 como referência):
    - 1A, 1B (pinos 2, 3): Entradas de seleção (A=Bit0, B=Bit1)
    - 1G (pino 1): Enable ativo em nível baixo (0 = habilitado)
    - 1Y0 a 1Y3 (pinos 4, 5, 6, 7): Saídas active-low
    
    Função no circuito:
    - Converte código binário de 2 bits em ativação de um dos 4 LEDs
    - Recebe BIT0 e BIT1 da saída do multiplexador 74HC153
    - Ativa LED correspondente através de lógica negativa (nível baixo = aceso)
    
    Tabela de decodificação (conforme Tabela 1 do relatório):
    - BA = 00 → Y0 = 0 (ativo) → LED Vermelho aceso
    - BA = 01 → Y1 = 0 (ativo) → LED Verde aceso
    - BA = 10 → Y2 = 0 (ativo) → LED Azul aceso
    - BA = 11 → Y3 = 0 (ativo) → LED Amarelo aceso
    
    Saídas não selecionadas permanecem em nível alto (1 = inativo).
    """
    
    def __init__(self, name: str = "Decoder"):
        self.name = name
    
    def calculate_output(self, inputs: List[int]) -> Tuple[int, int, int, int]:
        """
        Calcula as saídas do decodificador.
        
        Args:
            inputs: [A, B]
                   - A (Bit0): Entrada no pino 1A (LSB)
                   - B (Bit1): Entrada no pino 1B (MSB)
            
        Returns:
            Tupla (Y0, Y1, Y2, Y3) - saídas active-low nos pinos 4, 5, 6, 7
            Apenas uma saída será 0 (ativa), as outras serão 1 (inativas)
        """
        if len(inputs) != 2:
            raise ValueError(f"{self.name}: Decoder requires [A, B]")
        
        a, b = inputs
        select = (b << 1) | a  # Forma o número binário BA
        
        # Inicializa todas as saídas em nível alto (1)
        outputs = [1, 1, 1, 1]
        
        # Ativa (nível baixo = 0) apenas a saída correspondente
        outputs[select] = 0
        
        return tuple(outputs)
    
    def get_active_led(self, inputs: List[int]) -> str:
        """
        Retorna qual LED está ativo baseado nas entradas.
        
        Returns:
            Nome da cor do LED ativo
        """
        a, b = inputs
        select = (b << 1) | a
        
        colors = ["VERMELHO", "VERDE", "AZUL", "AMARELO"]
        return colors[select]


class Comparator:
    """
    Comparador de magnitude 4-bit (74HC85).
    
    CI: 74HC85 - 4-bit Magnitude Comparator
    Tipo: Comparador aritmético com 3 saídas de decisão
    
    Pinos principais:
    - A0 a A3 (pinos 10, 12, 13, 15): Entrada A (4 bits)
    - B0 a B3 (pinos 9, 11, 14, 1): Entrada B (4 bits)
    - QA>B (pino 5): Saída "A maior que B"
    - QA=B (pino 6): Saída "A igual a B"
    - QA<B (pino 7): Saída "A menor que B"
    
    Função no circuito:
    - Entrada A: Ponteiro (endereço atual da sequência) - do contador 74HC4040
    - Entrada B: Nível (quantidade de cores na sequência) - do contador CD4520
    - Determina o modo de operação do jogo:
      * QA<B = 1 → Modo EXIBIÇÃO (ainda mostrando sequência da memória)
      * QA=B = 1 ou QA>B = 1 → Modo RESPOSTA (aguardando jogador)
    
    O sinal de comparação controla o multiplexador 74HC153.
    """
    
    def __init__(self, name: str = "Comparator"):
        self.name = name
    
    def calculate_output(self, inputs: List[int]) -> Dict[str, int]:
        """
        Compara dois valores de 4 bits.
        
        Args:
            inputs: [A3, A2, A1, A0, B3, B2, B1, B0]
                   - A3-A0: Ponteiro (pinos 15, 13, 12, 10)
                   - B3-B0: Nível (pinos 1, 14, 11, 9)
            
        Returns:
            Dict com as saídas: 
            - 'A>B': Estado do pino 5 (QA>B)
            - 'A=B': Estado do pino 6 (QA=B)
            - 'A<B': Estado do pino 7 (QA<B)
        """
        if len(inputs) != 8:
            raise ValueError(f"{self.name}: Comparator requires 8 inputs [A3-A0, B3-B0]")
        
        # Reconstrói os valores A e B
        a_value = (inputs[0] << 3) | (inputs[1] << 2) | (inputs[2] << 1) | inputs[3]
        b_value = (inputs[4] << 3) | (inputs[5] << 2) | (inputs[6] << 1) | inputs[7]
        
        # Determina a relação
        result = {
            'A>B': 1 if a_value > b_value else 0,
            'A=B': 1 if a_value == b_value else 0,
            'A<B': 1 if a_value < b_value else 0
        }
        
        return result


class DiodeEncoder:
    """
    Matriz de codificação com diodos (D1-D8).
    
    Componente: Matriz passiva de diodos 1N4148
    Tipo: Codificador de prioridade implementado com diodos de silício
    
    Estrutura:
    - 4 entradas: SW0 (Vermelho), SW1 (Verde), SW2 (Azul), SW3 (Amarelo)
    - 8 diodos: D1 a D8 organizados em matriz 4x2
    - 2 saídas: OUT_BIT0 (LSB) e OUT_BIT1 (MSB)
    
    Conexões dos diodos:
    - SW0 (Vermelho) → Nenhum diodo → OUT = 00
    - SW1 (Verde) → D1 → OUT_BIT0 = 1 → OUT = 01
    - SW2 (Azul) → D2 → OUT_BIT1 = 1 → OUT = 10
    - SW3 (Amarelo) → D1 + D2 → OUT = 11
    
    Função no circuito:
    - Converte acionamento mecânico dos botões em código binário de 2 bits
    - Saídas alimentam o multiplexador 74HC153 no modo RESPOSTA
    - Permite que entrada manual seja processada pelos circuitos lógicos
    
    Origem dos bits de saída (conforme solicitado):
    - OUT_BIT0: Resultado da matriz de diodos D1, D3, D5, D7 (LSB)
    - OUT_BIT1: Resultado da matriz de diodos D2, D4, D6, D8 (MSB)
    
    Esses bits representam a cor escolhida pelo jogador em formato binário.
    """
    
    def __init__(self, name: str = "DiodeEncoder"):
        self.name = name
    
    def calculate_output(self, inputs: List[int]) -> Tuple[int, int]:
        """
        Codifica qual botão foi pressionado.
        
        Args:
            inputs: [SW0, SW1, SW2, SW3]
                   - SW0: Botão Vermelho
                   - SW1: Botão Verde
                   - SW2: Botão Azul
                   - SW3: Botão Amarelo
            
        Returns:
            Tupla (OUT_BIT0, OUT_BIT1) - código binário de 2 bits
            - OUT_BIT0: LSB (vem dos diodos D1, D3, D5, D7)
            - OUT_BIT1: MSB (vem dos diodos D2, D4, D6, D8)
        """
        if len(inputs) != 4:
            raise ValueError(f"{self.name}: Encoder requires 4 button inputs")
        
        # Mapeia qual botão está pressionado para código binário
        # BTN0 (Vermelho) -> 00
        # BTN1 (Verde)    -> 01
        # BTN2 (Azul)     -> 10
        # BTN3 (Amarelo)  -> 11
        
        for i, btn in enumerate(inputs):
            if btn == 1:
                bit0 = i & 1
                bit1 = (i >> 1) & 1
                return (bit0, bit1)
        
        # Nenhum botão pressionado
        return (0, 0)
    
    def get_button_code(self, button_index: int) -> Tuple[int, int]:
        """
        Retorna o código binário para um botão específico.
        
        Args:
            button_index: Índice do botão (0-3)
            
        Returns:
            Tupla (BIT0, BIT1)
        """
        bit0 = button_index & 1
        bit1 = (button_index >> 1) & 1
        return (bit0, bit1)


class ErrorDetector:
    """
    Detector de erro usando portas XOR (74HC86).
    
    CI: 74HC86 - Quad 2-input XOR gate
    Tipo: Porta lógica XOR com 4 portas independentes
    
    Pinos principais (usando 2 das 4 portas XOR):
    - Porta XOR 1: compara Q0_MEM (pino 1) com OUT_BIT0_BTN (pino 2) → saída pino 3
    - Porta XOR 2: compara Q1_MEM (pino 4) com OUT_BIT1_BTN (pino 5) → saída pino 6
    
    Função no circuito (conforme Tabela 2 do relatório):
    - Compara bit a bit: Memória (74HC574) vs Jogador (matriz de diodos)
    - XOR bit 0: Q0_MEM ⊕ OUT_BIT0_BTN
    - XOR bit 1: Q1_MEM ⊕ OUT_BIT1_BTN
    - Porta OR final (74HC32): combina as duas saídas XOR
    
    Lógica de validação:
    - Se bits forem IGUAIS → XOR = 0 → Acerto
    - Se bits forem DIFERENTES → XOR = 1 → Erro
    - ERROR_OUT = 1 → Game Over (reset ponteiro e nível via 74HC08)
    - ERROR_OUT = 0 → Continua jogo (avança ponteiro)
    
    Origem dos bits de entrada:
    - Q0_MEM, Q1_MEM: Saídas do flip-flop 74HC574 (sequência correta armazenada)
    - OUT_BIT0_BTN, OUT_BIT1_BTN: Saídas da matriz de diodos (botão pressionado)
    
    A porta OR final garante que erro em qualquer bit resulta em Game Over.
    """
    
    def __init__(self, name: str = "ErrorDetector"):
        self.name = name
        self.xor_gates = [XOR(f"XOR_BIT{i}") for i in range(2)]
        self.or_gate = OR("OR_ERROR")
    
    def calculate_output(self, inputs: List[int]) -> int:
        """
        Detecta se há erro na jogada.
        
        Args:
            inputs: [Q0_MEM, Q1_MEM, OUT_BIT0_BTN, OUT_BIT1_BTN]
                   - Q0_MEM: Bit 0 da memória (saída Q0 do 74HC574)
                   - Q1_MEM: Bit 1 da memória (saída Q1 do 74HC574)
                   - OUT_BIT0_BTN: Bit 0 do botão (saída da matriz de diodos)
                   - OUT_BIT1_BTN: Bit 1 do botão (saída da matriz de diodos)
            
        Returns:
            ERROR_OUT: 1 se há erro (valores diferentes), 0 se correto (valores iguais)
            - 0 → Jogador acertou, continua jogo
            - 1 → Jogador errou, Game Over
        """
        if len(inputs) != 4:
            raise ValueError(f"{self.name}: Requires [MEM_BIT0, MEM_BIT1, BTN_BIT0, BTN_BIT1]")
        
        mem_bit0, mem_bit1, btn_bit0, btn_bit1 = inputs
        
        # Compara bit 0
        error_bit0 = self.xor_gates[0].calculate_output([mem_bit0, btn_bit0])
        
        # Compara bit 1
        error_bit1 = self.xor_gates[1].calculate_output([mem_bit1, btn_bit1])
        
        # Se qualquer bit é diferente, há erro
        error = self.or_gate.calculate_output([error_bit0, error_bit1])
        
        return error
