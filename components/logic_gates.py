"""
Implementação de componentes lógicos digitais para o circuito Genius.
Cada classe representa um componente específico do circuito.
"""

from typing import List, Tuple, Dict


class AND:
    """Porta lógica AND de 2 entradas."""
    
    def __init__(self, name: str = "AND"):
        self.name = name
    
    def calculate_output(self, inputs: List[int]) -> int:
        """
        Calcula a saída da porta AND.
        
        Args:
            inputs: Lista com 2 valores binários [A, B]
            
        Returns:
            1 se ambas entradas são 1, caso contrário 0
        """
        if len(inputs) != 2:
            raise ValueError(f"{self.name}: AND gate requires exactly 2 inputs")
        return 1 if (inputs[0] == 1 and inputs[1] == 1) else 0


class OR:
    """Porta lógica OR de 2 entradas."""
    
    def __init__(self, name: str = "OR"):
        self.name = name
    
    def calculate_output(self, inputs: List[int]) -> int:
        """
        Calcula a saída da porta OR.
        
        Args:
            inputs: Lista com 2 valores binários [A, B]
            
        Returns:
            1 se pelo menos uma entrada é 1, caso contrário 0
        """
        if len(inputs) != 2:
            raise ValueError(f"{self.name}: OR gate requires exactly 2 inputs")
        return 1 if (inputs[0] == 1 or inputs[1] == 1) else 0


class NOT:
    """Porta lógica NOT (inversor)."""
    
    def __init__(self, name: str = "NOT"):
        self.name = name
    
    def calculate_output(self, inputs: List[int]) -> int:
        """
        Calcula a saída da porta NOT.
        
        Args:
            inputs: Lista com 1 valor binário [A]
            
        Returns:
            Valor invertido da entrada
        """
        if len(inputs) != 1:
            raise ValueError(f"{self.name}: NOT gate requires exactly 1 input")
        return 1 if inputs[0] == 0 else 0


class XOR:
    """Porta lógica XOR (Exclusive OR) de 2 entradas."""
    
    def __init__(self, name: str = "XOR"):
        self.name = name
    
    def calculate_output(self, inputs: List[int]) -> int:
        """
        Calcula a saída da porta XOR.
        
        Args:
            inputs: Lista com 2 valores binários [A, B]
            
        Returns:
            1 se as entradas são diferentes, 0 se iguais
        """
        if len(inputs) != 2:
            raise ValueError(f"{self.name}: XOR gate requires exactly 2 inputs")
        return 1 if (inputs[0] != inputs[1]) else 0


class Counter:
    """
    Contador binário (74HC4040).
    Gera endereços sequenciais e valores pseudo-aleatórios.
    """
    
    def __init__(self, name: str = "Counter", bits: int = 4):
        self.name = name
        self.bits = bits
        self.max_value = (2 ** bits) - 1
    
    def calculate_output(self, inputs: List[int]) -> int:
        """
        Simula a saída do contador.
        
        Args:
            inputs: [clock_pulse_count] - número de pulsos de clock
            
        Returns:
            Valor atual do contador (0 a max_value)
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
    Armazena dados na borda de subida do clock.
    """
    
    def __init__(self, name: str = "FlipFlopD", bits: int = 8):
        self.name = name
        self.bits = bits
        self.stored_value = 0
    
    def calculate_output(self, inputs: List[int]) -> int:
        """
        Simula o armazenamento de dados.
        
        Args:
            inputs: [data_value, clock_edge] - valor de entrada e sinal de clock
            
        Returns:
            Valor armazenado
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
    Multiplexador 4-para-1 (74HC153).
    Seleciona uma entrada baseado nos sinais de seleção.
    """
    
    def __init__(self, name: str = "Multiplexer"):
        self.name = name
    
    def calculate_output(self, inputs: List[int]) -> int:
        """
        Calcula a saída do multiplexador.
        
        Args:
            inputs: [I0, I1, I2, I3, S0, S1] 
                   - 4 entradas de dados e 2 sinais de seleção
            
        Returns:
            Entrada selecionada baseada em S1S0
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
    Ativa uma das 4 saídas baseado nas entradas.
    Saídas são active-low (lógica negativa).
    """
    
    def __init__(self, name: str = "Decoder"):
        self.name = name
    
    def calculate_output(self, inputs: List[int]) -> Tuple[int, int, int, int]:
        """
        Calcula as saídas do decodificador.
        
        Args:
            inputs: [A, B] - 2 bits de entrada
            
        Returns:
            Tupla (Y0, Y1, Y2, Y3) - saídas active-low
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
    Compara dois valores binários de 4 bits.
    """
    
    def __init__(self, name: str = "Comparator"):
        self.name = name
    
    def calculate_output(self, inputs: List[int]) -> Dict[str, int]:
        """
        Compara dois valores de 4 bits.
        
        Args:
            inputs: [A3, A2, A1, A0, B3, B2, B1, B0] - dois números de 4 bits
            
        Returns:
            Dict com as saídas: {'A>B': x, 'A=B': x, 'A<B': x}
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
    Matriz de codificação com diodos.
    Converte o pressionamento de botões em código binário de 2 bits.
    """
    
    def __init__(self, name: str = "DiodeEncoder"):
        self.name = name
    
    def calculate_output(self, inputs: List[int]) -> Tuple[int, int]:
        """
        Codifica qual botão foi pressionado.
        
        Args:
            inputs: [BTN0, BTN1, BTN2, BTN3] - estado dos 4 botões
            
        Returns:
            Tupla (BIT0, BIT1) - código binário de 2 bits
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
    Detector de erro usando portas XOR.
    Compara bit a bit a memória com a entrada do jogador.
    """
    
    def __init__(self, name: str = "ErrorDetector"):
        self.name = name
        self.xor_gates = [XOR(f"XOR_BIT{i}") for i in range(2)]
        self.or_gate = OR("OR_ERROR")
    
    def calculate_output(self, inputs: List[int]) -> int:
        """
        Detecta se há erro na jogada.
        
        Args:
            inputs: [MEM_BIT0, MEM_BIT1, BTN_BIT0, BTN_BIT1]
                   - bits da memória e bits do botão pressionado
            
        Returns:
            1 se há erro (valores diferentes), 0 se correto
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
