"""
Implementação completa do Circuito Digital do Jogo Genius.
Integra todos os componentes lógicos em uma arquitetura funcional.
"""

from components.logic_gates import AND, OR
from components.ci import (
    Counter, FlipFlopD, Multiplexer, Decoder,
    Comparator, DiodeEncoder, ErrorDetector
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
        self.counter = Counter("Contador_4040", bits=12)
        self.memory = FlipFlopD("Memoria_574", bits=2)
        self.multiplexer = Multiplexer("MUX_153")
        self.decoder = Decoder("Decodificador_139")
        self.comparator = Comparator("Comparador_85")
        self.diode_encoder = DiodeEncoder("Codificador_Diodos")
        self.error_detector = ErrorDetector("Detector_Erro")
        
        # Contadores auxiliares
        self.pointer_counter = Counter("Ponteiro", bits=2)  # Controla posição na sequência
        self.level_counter = Counter("Nivel", bits=2)       # Controla o nível atual
        
        # Estado do jogo
        self.clock_count = 0
        self.pointer = 0
        self.level = 0  # Nível 0 = Sequência de tamanho 1
        self.game_over = False
        self.mode = "IDLE"  # IDLE, SHOWING, WAITING, CHECKING
        
    def reset(self):
        """Reseta o circuito para o estado inicial."""
        self.clock_count = 0
        self.pointer = 0
        self.level = 0
        self.game_over = False
        self.mode = "IDLE"
        self.memory.reset()
        
    def store_in_memory(self):
        """
        Armazena 8 bits (4 cores) do contador na memória (74HC574).
        """
        # Captura valor atual do contador (Q0-Q7)
        counter_value = self.counter.calculate_output([self.clock_count])
        data_8bit = counter_value & 0xFF  # Pega apenas os 8 bits menos significativos
        
        # Armazena na borda de subida do clock (clock_edge = 1)
        self.memory.calculate_output([data_8bit, 1])
    
    def get_memory_value(self) -> int:
        """
        Recupera o valor de 8 bits armazenado na memória.
        
        Returns:
            Inteiro de 8 bits
        """
        return self.memory.stored_value
    
    def compare_pointer_level(self) -> Dict[str, int]:
        """
        Compara o ponteiro atual com o nível.
        
        Returns:
            Dict com resultados da comparação (A>B, A=B, A<B)
        """
        # Obtém valor atual dos contadores
        pointer_val = self.pointer_counter.calculate_output([self.pointer])
        level_val = self.level_counter.calculate_output([self.level])
        
        # Converte para bits (MSB primeiro para o Comparador)
        pointer_bits = [(pointer_val >> i) & 1 for i in range(3, -1, -1)]
        level_bits = [(level_val >> i) & 1 for i in range(3, -1, -1)]
        
        inputs = pointer_bits + level_bits
        return self.comparator.calculate_output(inputs)
    
    def get_expected_color(self) -> Tuple[int, int]:
        """
        Multiplexador: Seleciona a cor esperada da memória baseada no ponteiro.
        
        Returns:
            Tupla (bit0, bit1) da cor esperada
        """
        mem_val = self.memory.stored_value
        pointer_val = self.pointer_counter.calculate_output([self.pointer])
        
        # Bits de seleção vêm do ponteiro (A=Q0, B=Q1)
        sel_a = pointer_val & 1
        sel_b = (pointer_val >> 1) & 1
        
        # MUX 1 (Bit 0 das cores) - Conectado a Q0, Q2, Q4, Q6 da memória
        # Entradas: 1C0=Q0, 1C1=Q2, 1C2=Q4, 1C3=Q6
        mux1_inputs = [
            (mem_val >> 0) & 1,
            (mem_val >> 2) & 1,
            (mem_val >> 4) & 1,
            (mem_val >> 6) & 1,
            sel_a,
            sel_b
        ]
        bit0 = self.multiplexer.calculate_output(mux1_inputs)
        
        # MUX 2 (Bit 1 das cores) - Conectado a Q1, Q3, Q5, Q7 da memória
        # Entradas: 2C0=Q1, 2C1=Q3, 2C2=Q5, 2C3=Q7
        mux2_inputs = [
            (mem_val >> 1) & 1,
            (mem_val >> 3) & 1,
            (mem_val >> 5) & 1,
            (mem_val >> 7) & 1,
            sel_a,
            sel_b
        ]
        bit1 = self.multiplexer.calculate_output(mux2_inputs)
        
        return (bit0, bit1)
    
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
    
    def check_player_answer(self, button_pressed: List[int]) -> Tuple[bool, int]:
        """
        Verifica se a resposta do jogador está correta.
        
        Args:
            button_pressed: Lista [BTN0, BTN1, BTN2, BTN3] indicando qual botão foi pressionado
            
        Returns:
            Tupla (correto, erro) onde:
            - correto: True se correto, False se erro
            - erro: 1 se há erro, 0 se está correto
        """
        # Codifica o botão pressionado
        button_code = self.diode_encoder.calculate_output(button_pressed)
        
        # Recupera o valor esperado (saída do MUX)
        expected_code = self.get_expected_color()
        
        # Detecta erro (XOR entre esperado e botão)
        # XOR compara bit a bit: se igual = 0, se diferente = 1
        error_inputs = [expected_code[0], expected_code[1], button_code[0], button_code[1]]
        error = self.error_detector.calculate_output(error_inputs)
        
        if error == 1:
            self.game_over = True
            return False, error
        
        return True, error
    
    def simulate(self, inputs: Dict[str, any]) -> Dict[str, any]:
        """
        Simula um ciclo completo do circuito.
        
        Args:
            inputs: Dicionário com:
                - 'button_pressed': Lista [BTN0, BTN1, BTN2, BTN3]
                - 'clock_pulse': Bool indicando se há pulso de clock no contador principal
                - 'store_sequence': Bool indicando se deve armazenar novo valor na memória
                
        Returns:
            Dicionário com estado completo do circuito
        """
        button_pressed = inputs.get('button_pressed', [0, 0, 0, 0])
        clock_pulse = inputs.get('clock_pulse', False)
        store_sequence = inputs.get('store_sequence', False)
        
        # Se há pulso de clock, incrementa contador principal
        if clock_pulse:
            self.clock_count += 1
        
        # Se solicitado, armazena na memória (captura 8 bits do contador)
        if store_sequence:
            self.store_in_memory()
        
        # Recupera valor da memória (apenas para debug/display)
        memory_value = self.get_memory_value()
        
        # Codifica botão pressionado
        button_code = self.diode_encoder.calculate_output(button_pressed)
        
        # Compara ponteiro com nível
        comparison = self.compare_pointer_level()
        
        # Verifica sinal FIM_SEQ (A > B)
        # O usuário especificou que FIM_SEQ é QA > B
        fim_seq = comparison['A>B']
        
        # Multiplexador seleciona cor esperada baseada no ponteiro
        expected_color = self.get_expected_color()
        
        # Decodifica para LED (mostra a cor esperada)
        led_color, led_states = self.decode_to_led(expected_color)
        
        # Lógica de Jogo (Baseada no Hardware Real)
        # O hardware compara em tempo real: Memória vs Botão
        
        status = "OK"
        error_detected = 0
        
        if self.game_over:
            status = "GAME_OVER"
        elif any(button_pressed):
            # Se botão pressionado, verifica erro
            correct, error_detected = self.check_player_answer(button_pressed)
            if not correct:
                status = "GAME_OVER"
                self.mode = "GAME_OVER"
            else:
                status = "CORRECT"
                # Avança ponteiro (simulação do clock do jogador)
                self.pointer += 1
                
                # RECALCULA ESTADO APÓS AVANÇO DO PONTEIRO
                # O hardware atualiza o comparador imediatamente
                comparison = self.compare_pointer_level()
                fim_seq = comparison['A>B']
                
                # Atualiza a cor esperada após avançar o ponteiro
                expected_color = self.get_expected_color()
                led_color, led_states = self.decode_to_led(expected_color)
        
        # Se FIM_SEQ (Ponteiro >= Nível), reseta ponteiro e avança nível
        if fim_seq and status == "CORRECT":
            # Completou a sequência sem erro, avança nível
            if self.level >= 3:
                status = "VICTORY"
                self.game_over = True
                self.mode = "VICTORY"
            else:
                self.level += 1
                self.pointer = 0
                status = "LEVEL_UP"
                self.mode = "IDLE"
        elif fim_seq and status == "OK":
            # Fase de exibição completa, aguarda resposta do jogador
            self.mode = "WAITING"
        elif comparison['A<B']:
            # Ainda na fase de exibição
            self.mode = "SHOWING"
            
        # Garante que ponteiro e nível respeitem 2 bits (0-3)
        self.pointer &= 0x03
        # O nível não deve ser mascarado aqui se quisermos detectar vitória acima de 3,
        # mas como tratamos a vitória antes, podemos manter seguro.
        # Se não for vitória, level <= 3.
        
        # Monta resultado
        result = {
            'clock_count': self.clock_count,
            'pointer': self.pointer,
            'level': self.level,
            'memory_value': memory_value,
            'button_code': button_code,
            'comparison': comparison,
            'expected_color': expected_color,
            'led_color': led_color,
            'led_states': led_states,
            'game_over': self.game_over,
            'status': status,
            'fim_seq': fim_seq,
            'error_detected': error_detected,
            'mode': self.mode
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
    
    # Cenário 1: Gerar e armazenar sequência (8 bits / 4 cores)
    print("→ Cenário 1: Gerando sequência inicial (4 passos)")
    result = circuit.simulate({
        'button_pressed': [0, 0, 0, 0],
        'clock_pulse': True,
        'store_sequence': True
    })
    print(f"  Armazenado na memória (8 bits): {bin(result['memory_value'])}")
    print(f"  Cor esperada no passo 0: {result['led_color']}")
    
    # Cenário 2: Jogador responde corretamente ao passo 0
    print("\n→ Cenário 2: Jogador responde corretamente ao passo 0")
    # O ponteiro está em 0. A cor esperada é a do passo 0.
    expected = result['expected_color']
    button_index = (expected[1] << 1) | expected[0]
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
    # Reseta e gera nova sequência
    circuit.reset()
    circuit.simulate({'clock_pulse': True, 'store_sequence': True})
    
    # Tenta adivinhar (chute)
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
