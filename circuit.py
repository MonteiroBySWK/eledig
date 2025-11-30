"""
Implementação completa do Circuito Digital do Jogo Genius.
Integra todos os componentes lógicos em uma arquitetura funcional.
"""

from components.logic_gates import (
    Counter, FlipFlopD, Multiplexer, Decoder,
    Comparator, DiodeEncoder, ErrorDetector, AND, OR
)
from typing import Dict, Tuple, List


class Circuit:
    """
    Circuito completo do Jogo da Memória Genius.
    
    Componentes principais:
    - Contador 74HC4040: Geração de endereços e dados pseudo-aleatórios
    - FlipFlop 74HC574: Memória da sequência correta
    - Multiplexador 74HC153: Seleção entre memória e entrada do jogador
    - Decodificador 74HC139: Conversão para LEDs
    - Comparador 74HC85: Controle de fluxo (ponteiro vs nível)
    - Detector de Erro: Validação da jogada
    """
    
    def __init__(self):
        # Componentes do circuito
        self.counter = Counter("Contador_4040", bits=4)
        self.memory = FlipFlopD("Memoria_574", bits=2)
        self.multiplexer = Multiplexer("MUX_153")
        self.decoder = Decoder("Decodificador_139")
        self.comparator = Comparator("Comparador_85")
        self.diode_encoder = DiodeEncoder("Codificador_Diodos")
        self.error_detector = ErrorDetector("Detector_Erro")
        
        # Contadores auxiliares
        self.pointer_counter = Counter("Ponteiro", bits=4)  # Controla posição na sequência
        self.level_counter = Counter("Nivel", bits=4)       # Controla o nível atual
        
        # Estado do jogo
        self.clock_count = 0
        self.pointer = 0
        self.level = 1
        self.game_over = False
        self.mode = "IDLE"  # IDLE, SHOWING, WAITING, CHECKING
        
    def reset(self):
        """Reseta o circuito para o estado inicial."""
        self.clock_count = 0
        self.pointer = 0
        self.level = 1
        self.game_over = False
        self.mode = "IDLE"
        self.memory.reset()
        
    def generate_sequence_value(self) -> Tuple[int, int]:
        """
        Gera um valor pseudo-aleatório da sequência usando o contador.
        
        Returns:
            Tupla (bit0, bit1) representando uma cor
        """
        # O contador opera continuamente
        # O valor capturado depende do momento do clock
        counter_value = self.counter.calculate_output([self.clock_count])
        
        # Usa os 2 bits menos significativos como valor da cor
        bit0 = counter_value & 1
        bit1 = (counter_value >> 1) & 1
        
        return (bit0, bit1)
    
    def store_in_memory(self, data: Tuple[int, int]):
        """
        Armazena um valor na memória (74HC574).
        
        Args:
            data: Tupla (bit0, bit1) a ser armazenada
        """
        # Converte para valor único
        value = (data[1] << 1) | data[0]
        
        # Armazena na borda de subida do clock (clock_edge = 1)
        self.memory.calculate_output([value, 1])
    
    def get_memory_value(self) -> Tuple[int, int]:
        """
        Recupera o valor armazenado na memória.
        
        Returns:
            Tupla (bit0, bit1)
        """
        value = self.memory.stored_value
        bit0 = value & 1
        bit1 = (value >> 1) & 1
        return (bit0, bit1)
    
    def compare_pointer_level(self) -> Dict[str, int]:
        """
        Compara o ponteiro atual com o nível.
        Determina se o sistema está exibindo a sequência ou aguardando resposta.
        
        Returns:
            Dict com resultados da comparação
        """
        # Converte para formato de 4 bits (preenchido com zeros)
        pointer_bits = [(self.pointer >> i) & 1 for i in range(4)]
        level_bits = [(self.level >> i) & 1 for i in range(4)]
        
        inputs = pointer_bits + level_bits
        return self.comparator.calculate_output(inputs)
    
    def select_data_source(self, memory_data: Tuple[int, int], 
                          button_data: Tuple[int, int]) -> Tuple[int, int]:
        """
        Multiplexador: seleciona entre dados da memória ou do jogador.
        
        Args:
            memory_data: Dados da memória (bit0, bit1)
            button_data: Dados do botão pressionado (bit0, bit1)
            
        Returns:
            Dados selecionados (bit0, bit1)
        """
        comparison = self.compare_pointer_level()
        
        # Se pointer < level: ainda exibindo sequência → usa memória
        # Se pointer >= level: aguardando resposta → usa botão
        
        if comparison['A<B'] == 1:
            # Ponteiro < Nível → modo EXIBIÇÃO
            self.mode = "SHOWING"
            select_bits = (0, 0)  # Seleciona entrada I0 (memória)
        else:
            # Ponteiro >= Nível → modo RESPOSTA
            self.mode = "WAITING"
            select_bits = (1, 0)  # Seleciona entrada I1 (botão)
        
        # Monta entradas do multiplexador: [I0, I1, I2, I3, S0, S1]
        # I0 = memória, I1 = botão, I2 e I3 não usados
        mux_inputs = [
            memory_data[0],  # I0_bit0 (memória)
            button_data[0],  # I1_bit0 (botão)
            0,               # I2 (não usado)
            0,               # I3 (não usado)
            select_bits[0],  # S0
            select_bits[1]   # S1
        ]
        
        # Para bit 0
        selected_bit0 = self.multiplexer.calculate_output(mux_inputs)
        
        # Para bit 1 (usa segundo multiplexador implícito)
        mux_inputs[0] = memory_data[1]
        mux_inputs[1] = button_data[1]
        selected_bit1 = self.multiplexer.calculate_output(mux_inputs)
        
        return (selected_bit0, selected_bit1)
    
    def decode_to_led(self, data: Tuple[int, int]) -> Tuple[str, Tuple[int, int, int, int]]:
        """
        Decodifica os bits para acionar o LED correspondente.
        
        Args:
            data: Tupla (bit0, bit1)
            
        Returns:
            Tupla (nome_da_cor, estado_dos_leds)
        """
        decoder_inputs = [data[0], data[1]]
        led_outputs = self.decoder.calculate_output(decoder_inputs)
        led_color = self.decoder.get_active_led(decoder_inputs)
        
        return (led_color, led_outputs)
    
    def check_player_answer(self, button_pressed: List[int]) -> bool:
        """
        Verifica se a resposta do jogador está correta.
        
        Args:
            button_pressed: Lista [BTN0, BTN1, BTN2, BTN3] indicando qual botão foi pressionado
            
        Returns:
            True se correto, False se erro (Game Over)
        """
        # Codifica o botão pressionado
        button_code = self.diode_encoder.calculate_output(button_pressed)
        
        # Recupera o valor esperado da memória
        memory_code = self.get_memory_value()
        
        # Detecta erro
        error_inputs = [memory_code[0], memory_code[1], button_code[0], button_code[1]]
        error = self.error_detector.calculate_output(error_inputs)
        
        if error == 1:
            self.game_over = True
            return False
        
        return True
    
    def simulate(self, inputs: Dict[str, any]) -> Dict[str, any]:
        """
        Simula um ciclo completo do circuito.
        
        Args:
            inputs: Dicionário com:
                - 'button_pressed': Lista [BTN0, BTN1, BTN2, BTN3]
                - 'clock_pulse': Bool indicando se há pulso de clock
                - 'store_sequence': Bool indicando se deve armazenar novo valor
                
        Returns:
            Dicionário com estado completo do circuito
        """
        button_pressed = inputs.get('button_pressed', [0, 0, 0, 0])
        clock_pulse = inputs.get('clock_pulse', False)
        store_sequence = inputs.get('store_sequence', False)
        
        # Se há pulso de clock, incrementa contador
        if clock_pulse:
            self.clock_count += 1
        
        # Gera valor pseudo-aleatório do contador
        sequence_value = self.generate_sequence_value()
        
        # Se solicitado, armazena na memória
        if store_sequence:
            self.store_in_memory(sequence_value)
        
        # Recupera valor da memória
        memory_value = self.get_memory_value()
        
        # Codifica botão pressionado
        button_code = self.diode_encoder.calculate_output(button_pressed)
        
        # Compara ponteiro com nível
        comparison = self.compare_pointer_level()
        
        # Multiplexador seleciona fonte de dados
        selected_data = self.select_data_source(memory_value, button_code)
        
        # Decodifica para LED
        led_color, led_states = self.decode_to_led(selected_data)
        
        # Verifica resposta (apenas no modo WAITING)
        if self.mode == "WAITING" and any(button_pressed):
            correct = self.check_player_answer(button_pressed)
            if not correct:
                status = "GAME_OVER"
            else:
                status = "CORRECT"
                # Avança ponteiro
                self.pointer += 1
                
                # Se completou o nível, avança
                if self.pointer >= self.level:
                    self.level += 1
                    self.pointer = 0
                    status = "LEVEL_UP"
        else:
            status = "OK"
        
        # Monta resultado
        result = {
            'clock_count': self.clock_count,
            'pointer': self.pointer,
            'level': self.level,
            'mode': self.mode,
            'sequence_value': sequence_value,
            'memory_value': memory_value,
            'button_code': button_code,
            'comparison': comparison,
            'selected_data': selected_data,
            'led_color': led_color,
            'led_states': led_states,
            'game_over': self.game_over,
            'status': status
        }
        
        return result
    
    def get_state_summary(self) -> str:
        """
        Retorna um resumo legível do estado atual do circuito.
        
        Returns:
            String formatada com o estado
        """
        mem_value = str(self.get_memory_value())
        summary = f"""
╔══════════════════════════════════════════════════════╗
║          ESTADO DO CIRCUITO GENIUS                   ║
╠══════════════════════════════════════════════════════╣
║ Modo:          {self.mode:<35} ║
║ Clock:         {self.clock_count:<35} ║
║ Ponteiro:      {self.pointer:<35} ║
║ Nível:         {self.level:<35} ║
║ Game Over:     {str(self.game_over):<35} ║
║ Memória:       {mem_value:<35} ║
╚══════════════════════════════════════════════════════╝
        """
        return summary


def demonstrate_circuit():
    """Demonstração do funcionamento do circuito."""
    print("\n" + "="*60)
    print("DEMONSTRAÇÃO DO CIRCUITO GENIUS")
    print("="*60 + "\n")
    
    circuit = Circuit()
    
    # Cenário 1: Gerar e armazenar sequência
    print("→ Cenário 1: Gerando sequência inicial")
    result = circuit.simulate({
        'button_pressed': [0, 0, 0, 0],
        'clock_pulse': True,
        'store_sequence': True
    })
    print(f"  Valor gerado: {result['sequence_value']}")
    print(f"  Armazenado na memória: {result['memory_value']}")
    print(f"  LED aceso: {result['led_color']}")
    
    # Cenário 2: Jogador pressiona botão correto
    print("\n→ Cenário 2: Jogador responde corretamente")
    circuit.pointer = circuit.level  # Simula que já exibiu a sequência
    
    # Descobre qual botão pressionar baseado na memória
    mem_value = circuit.get_memory_value()
    button_index = (mem_value[1] << 1) | mem_value[0]
    buttons = [0, 0, 0, 0]
    buttons[button_index] = 1
    
    result = circuit.simulate({
        'button_pressed': buttons,
        'clock_pulse': False,
        'store_sequence': False
    })
    print(f"  Botão pressionado: {result['led_color']}")
    print(f"  Status: {result['status']}")
    
    # Cenário 3: Jogador erra
    print("\n→ Cenário 3: Jogador erra (Game Over)")
    circuit.reset()
    circuit.simulate({'clock_pulse': True, 'store_sequence': True})
    circuit.pointer = circuit.level
    
    # Pressiona botão errado
    wrong_buttons = [1, 0, 0, 0] if button_index != 0 else [0, 1, 0, 0]
    result = circuit.simulate({
        'button_pressed': wrong_buttons,
        'clock_pulse': False,
        'store_sequence': False
    })
    print(f"  Status: {result['status']}")
    print(f"  Game Over: {result['game_over']}")
    
    print("\n" + circuit.get_state_summary())
    print("="*60 + "\n")


if __name__ == '__main__':
    demonstrate_circuit()
