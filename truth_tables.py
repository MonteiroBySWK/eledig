"""
Funções para geração de tabelas-verdade e exportação para CSV.
Suporta tabelas de componentes individuais e fluxos lógicos completos.
"""

import csv
import os
from typing import List, Dict, Any, Callable
from itertools import product
from components.logic_gates import *
from components.ci import *


def ensure_output_dir():
    """Garante que os diretórios output/components/basic, output/components e output/flows existem."""
    os.makedirs('output/components/basic', exist_ok=True)
    os.makedirs('output/flows', exist_ok=True)


def generate_component_table(component_class, num_inputs: int, 
                            input_names: List[str], 
                            output_name: str,
                            filename: str,
                            is_basic: bool = False) -> List[Dict[str, Any]]:
    """
    Gera tabela-verdade para um componente individual.
    
    Args:
        component_class: Classe do componente a ser testado
        num_inputs: Número de entradas
        input_names: Lista com nomes das entradas
        output_name: Nome da saída
        filename: Nome do arquivo CSV (sem extensão)
        is_basic: Se True, salva em output/components/basic/, senão em output/components/
        
    Returns:
        Lista de dicionários representando cada linha da tabela
    """
    ensure_output_dir()
    
    component = component_class()
    table = []
    
    # Gera todas as combinações possíveis de entrada
    for combination in product([0, 1], repeat=num_inputs):
        row = {}
        
        # Adiciona as entradas
        for i, input_name in enumerate(input_names):
            row[input_name] = combination[i]
        
        # Calcula a saída
        output = component.calculate_output(list(combination))
        
        # Se a saída é uma tupla (como no Decoder), expande
        if isinstance(output, tuple):
            for i, val in enumerate(output):
                row[f"{output_name}_{i}"] = val
        elif isinstance(output, dict):
            for key, val in output.items():
                row[f"{output_name}_{key}"] = val
        else:
            row[output_name] = output
        
        table.append(row)
    
    # Salva em CSV no diretório apropriado
    subdir = 'components/basic/' if is_basic else 'components/'
    filepath = f"output/{subdir}{filename}.csv"
    with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
        if table:
            writer = csv.DictWriter(csvfile, fieldnames=table[0].keys())
            writer.writeheader()
            writer.writerows(table)
    
    print(f"✓ Tabela gerada: {filepath}")
    return table


def generate_and_gate_table():
    """Gera tabela-verdade da porta AND."""
    return generate_component_table(
        component_class=AND,
        num_inputs=2,
        input_names=['A', 'B'],
        output_name='Saída',
        filename='table_AND_GATE',
        is_basic=True
    )


def generate_or_gate_table():
    """Gera tabela-verdade da porta OR."""
    return generate_component_table(
        component_class=OR,
        num_inputs=2,
        input_names=['A', 'B'],
        output_name='Saída',
        filename='table_OR_GATE',
        is_basic=True
    )


def generate_not_gate_table():
    """Gera tabela-verdade da porta NOT."""
    return generate_component_table(
        component_class=NOT,
        num_inputs=1,
        input_names=['A'],
        output_name='Saída',
        filename='table_NOT_GATE',
        is_basic=True
    )


def generate_xor_gate_table():
    """Gera tabela-verdade da porta XOR."""
    return generate_component_table(
        component_class=XOR,
        num_inputs=2,
        input_names=['A', 'B'],
        output_name='Saída',
        filename='table_XOR_GATE',
        is_basic=True
    )


def generate_multiplexer_table():
    """
    Gera tabela-verdade do Multiplexador DUAL 4-para-1 (74HC153).
    
    Pinos do CI 74HC153 (dois multiplexadores no mesmo CI):
    - Multiplexador 1: 1C0 a 1C3 (entradas) → 1Y (saída)
    - Multiplexador 2: 2C0 a 2C3 (entradas) → 2Y (saída)
    - A, B: Entradas de seleção compartilhadas (A=S0, B=S1)
    
    A seleção funciona assim para ambos multiplexadores:
    - BA = 00 → seleciona C0 (1C0 → 1Y e 2C0 → 2Y)
    - BA = 01 → seleciona C1 (1C1 → 1Y e 2C1 → 2Y)
    - BA = 10 → seleciona C2 (1C2 → 1Y e 2C2 → 2Y)
    - BA = 11 → seleciona C3 (1C3 → 1Y e 2C3 → 2Y)
    """
    ensure_output_dir()
    
    mux = Multiplexer()
    table = []
    
    # Gera todas as combinações: 8 entradas (4 por mux) + 2 de seleção = 10 bits
    for combination in product([0, 1], repeat=10):
        x1_0, x1_1, x1_2, x1_3, x2_0, x2_1, x2_2, x2_3, s0, s1 = combination
        
        # Calcula as saídas de ambos multiplexadores
        output_1y = mux.calculate_output([x1_0, x1_1, x1_2, x1_3, s0, s1])
        output_2y = mux.calculate_output([x2_0, x2_1, x2_2, x2_3, s0, s1])
        
        row = {
            'MEM0': x1_0,
            'MEM2': x1_1,
            'MEM4': x1_2,
            'MEM6': x1_3,
            'MEM1': x2_0,
            'MEM3': x2_1,
            'MEM5': x2_2,
            'MEM7': x2_3,
            'Sel_A': s0,
            'Sel_B': s1,
            'MUX_A': output_1y,
            'MUX_B': output_2y
        }
        table.append(row)
    
    filepath = 'output/components/table_MULTIPLEXER_4_TO_1.csv'
    with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=table[0].keys())
        writer.writeheader()
        writer.writerows(table)
    
    print(f"✓ Tabela gerada: {filepath}")
    return table


def generate_decoder_table():
    """
    Gera tabela-verdade do Decodificador 2-para-4 (74HC139).
    
    Pinos do CI 74HC139:
    - A, B: Entradas de seleção (A=Bit0, B=Bit1)
    - Y0, Y1, Y2, Y3: Saídas active-low (nível baixo = ativada)
    
    Origem dos bits de entrada:
    - BIT0 (A): Vem do pino Q0 do contador 74HC4040 ou LSB da saída do multiplexador
    - BIT1 (B): Vem do pino Q1 do contador 74HC4040 ou MSB da saída do multiplexador
    
    Mapeamento de cores (conforme Tabela 1 do relatório):
    - BA = 00 → Y0 ativa → LED Vermelho
    - BA = 01 → Y1 ativa → LED Verde
    - BA = 10 → Y2 ativa → LED Azul
    - BA = 11 → Y3 ativa → LED Amarelo
    """
    ensure_output_dir()
    
    decoder = Decoder()
    table = []
    
    for combination in product([0, 1], repeat=2):
        a, b = combination
        outputs = decoder.calculate_output(list(combination))
        led_color = decoder.get_active_led(list(combination))
        
        row = {
            'MUX_A': a,
            'MUX_B': b,
            'Y0': outputs[0],
            'Y1': outputs[1],
            'Y2': outputs[2],
            'Y3': outputs[3],
            'LED_Ativo': led_color
        }
        table.append(row)
    
    filepath = 'output/components/table_DECODER_2_TO_4.csv'
    with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=table[0].keys())
        writer.writeheader()
        writer.writerows(table)
    
    print(f"✓ Tabela gerada: {filepath}")
    return table


def generate_comparator_table():
    """
    Gera tabela-verdade do Comparador de Magnitude de 4 bits (74HC85).
    
    Pinos do CI 74HC85:
    - A0-A3: Entrada A (ponteiro - saída do contador 74HC4040)
    - B0-B3: Entrada B (nível - saída do contador CD4520)
    - QA>B, QA=B, QA<B: Saídas de comparação
    
    Aplicação no circuito:
    - A = Ponteiro (endereço atual da sequência)
    - B = Nível (quantidade de cores na sequência)
    - A < B → Modo EXIBIÇÃO (mostrando sequência da memória)
    - A >= B → Modo RESPOSTA (aguardando entrada do jogador)
    
    Tabela simplificada usa valores decimais para facilitar visualização.
    """
    ensure_output_dir()
    
    comp = Comparator()
    table = []
    
    # Para simplificar, usa apenas 2 bits para cada entrada
    for a_val in range(4):
        for b_val in range(4):
            # Converte para 4 bits (preenchido com zeros)
            a_bits = [(a_val >> i) & 1 for i in range(4)]
            b_bits = [(b_val >> i) & 1 for i in range(4)]
            
            inputs = a_bits + b_bits
            result = comp.calculate_output(inputs)
            
            row = {
                'Ponteiro': a_val,
                'Nivel': b_val,
                'QA>B': result['A>B'],
                'QA=B': result['A=B'],
                'QA<B': result['A<B']
            }
            table.append(row)
    
    filepath = 'output/components/table_COMPARATOR_4BIT.csv'
    with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=table[0].keys())
        writer.writeheader()
        writer.writerows(table)
    
    print(f"✓ Tabela gerada: {filepath}")
    return table


def generate_diode_encoder_table():
    """
    Gera tabela-verdade do Codificador de Diodos (Matriz D1-D8).
    
    Mapeia botões para código binário de 2 bits.
    Apenas um botão pode ser pressionado por vez.
    """
    ensure_output_dir()
    
    encoder = DiodeEncoder()
    table = []
    
    button_colors = ['VERMELHO', 'VERDE', 'AZUL', 'AMARELO']
    
    # Testa cada botão individualmente
    for i in range(4):
        buttons = [0, 0, 0, 0]
        buttons[i] = 1
        
        bit0, bit1 = encoder.calculate_output(buttons)
        
        row = {
            'BTN_VERMELHO': buttons[0],
            'BTN_VERDE': buttons[1],
            'BTN_AZUL': buttons[2],
            'BTN_AMARELO': buttons[3],
            'BIT_0': bit0,
            'BIT_1': bit1,
            'Cor': button_colors[i]
        }
        table.append(row)
    
    # Adiciona caso de nenhum botão pressionado
    row = {
        'BTN_VERMELHO': 0,
        'BTN_VERDE': 0,
        'BTN_AZUL': 0,
        'BTN_AMARELO': 0,
        'BIT_0': 0,
        'BIT_1': 0,
        'Cor': 'NENHUM'
    }
    table.append(row)
    
    filepath = 'output/components/table_DIODE_ENCODER.csv'
    with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=table[0].keys())
        writer.writeheader()
        writer.writerows(table)
    
    print(f"✓ Tabela gerada: {filepath}")
    return table


def generate_error_detector_table():
    """
    Gera tabela-verdade do Detector de Erro (74HC86 XOR).
    
    Compara bit a bit: Saída do MUX vs Jogador.
    ERROR = MUX_A XOR BIT_0 OR MUX_B XOR BIT_1
    """
    ensure_output_dir()
    
    detector = ErrorDetector()
    table = []
    
    colors = ['VERMELHO', 'VERDE', 'AZUL', 'AMARELO']
    
    for combination in product([0, 1], repeat=4):
        mux_a, mux_b, bit0, bit1 = combination
        
        mux_code = (mux_b << 1) | mux_a
        btn_code = (bit1 << 1) | bit0
        
        error = detector.calculate_output(list(combination))
        
        row = {
            'MUX_A': mux_a,
            'MUX_B': mux_b,
            'Memoria': colors[mux_code],
            'Jogador_BIT0': bit0,
            'Jogador_BIT1': bit1,
            'Jogador': colors[btn_code],
            'Erro': error
        }
        table.append(row)
    
    filepath = 'output/components/table_ERROR_DETECTOR.csv'
    with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=table[0].keys())
        writer.writeheader()
        writer.writerows(table)
    
    print(f"✓ Tabela gerada: {filepath}")
    return table


def generate_pointer_level_comparator_table():
    """
    Gera tabela-verdade da lógica Ponteiro/Nível/Comparador para controle do Multiplexador.
    
    Esta tabela mostra como o comparador 74HC85 determina qual fonte de dados
    o multiplexador 74HC153 deve selecionar baseado na comparação entre:
    - A (Ponteiro): Posição atual na sequência (0-3, apenas 2 bits)
    - B (Nível): Tamanho da sequência (0-3, apenas 2 bits)
    
    Lógica:
    - Ponteiro < Nível (QA<B=1) → Modo EXIBINDO → MUX seleciona MEMÓRIA (BA=00)
    - Ponteiro >= Nível (QA<B=0) → Modo AGUARDANDO → MUX seleciona JOGADOR (BA=01)
    """
    ensure_output_dir()
    
    comp = Comparator()
    table = []
    
    # Gera combinações de Ponteiro (0-3) e Nível (0-3) - apenas 2 bits cada
    for ponteiro in range(4):
        for nivel in range(4):
            # Converte para 4 bits (preenchido com zeros)
            a_bits = [(ponteiro >> i) & 1 for i in range(4)]
            b_bits = [(nivel >> i) & 1 for i in range(4)]
            
            # Calcula comparação
            inputs = a_bits + b_bits
            result = comp.calculate_output(inputs)
            
            # Determina modo (apenas para referência)
            if result['A<B'] == 1:
                modo = 'EXIBINDO'
            else:
                modo = 'AGUARDANDO'
            
            # BA é controlado DIRETAMENTE pelo Ponteiro (Q0, Q1)
            # Ponteiro 0 (00) -> BA=00
            # Ponteiro 1 (01) -> BA=01
            # Ponteiro 2 (10) -> BA=10
            # Ponteiro 3 (11) -> BA=11
            ba_val = ponteiro & 0x03
            ba_str = f"{ba_val:02b}"
            
            row = {
                'Ponteiro': ponteiro,
                'Nivel': nivel,
                'QA<B': result['A<B'],
                'QA=B': result['A=B'],
                'FIM_SEQ': result['A>B'],
                'Modo': modo
            }
            table.append(row)
    
    filepath = 'output/components/table_POINTER_LEVEL_COMPARATOR.csv'
    with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=table[0].keys())
        writer.writeheader()
        writer.writerows(table)
    
    print(f"✓ Tabela gerada: {filepath}")
    return table


def generate_memory_selection_table():
    """
    Gera tabela mostrando como o Ponteiro seleciona bits da Memória via MUX.
    
    O MUX 74HC153 tem 2 seções (1 e 2):
    - Seção 1 (MUX_A): Seleciona entre Q0, Q2, Q4, Q6 (bits pares)
    - Seção 2 (MUX_B): Seleciona entre Q1, Q3, Q5, Q7 (bits ímpares)
    - Seleção (A, B): Controlada pelos bits Q0, Q1 do Ponteiro
    """
    ensure_output_dir()
    
    table = []
    
    # Simula uma memória com valores fixos para demonstração
    # Q0-Q7: 8 bits de memória
    memoria_exemplo = [1, 0, 1, 1, 0, 1, 0, 0] # Exemplo arbitrário
    
    # Para cada valor possível do ponteiro (0-3)
    for ponteiro in range(4):
        # BA vem do ponteiro
        ba_val = ponteiro
        ba_str = f"{ba_val:02b}"
        
        # Lógica do MUX 74HC153 baseada no esquemático
        # MUX A (1Y) seleciona bits pares: 0, 2, 4, 6
        # MUX B (2Y) seleciona bits ímpares: 1, 3, 5, 7
        
        idx_a = ponteiro * 2      # 0, 2, 4, 6
        idx_b = ponteiro * 2 + 1  # 1, 3, 5, 7
        
        mux_a = memoria_exemplo[idx_a]
        mux_b = memoria_exemplo[idx_b]
        
        row = {
            'Ponteiro': ponteiro,
            'BA': ba_str,
            'Memoria_Q0': memoria_exemplo[0],
            'Memoria_Q1': memoria_exemplo[1],
            'Memoria_Q2': memoria_exemplo[2],
            'Memoria_Q3': memoria_exemplo[3],
            'Memoria_Q4': memoria_exemplo[4],
            'Memoria_Q5': memoria_exemplo[5],
            'Memoria_Q6': memoria_exemplo[6],
            'Memoria_Q7': memoria_exemplo[7],
            'MUX_A': mux_a,
            'MUX_B': mux_b
        }
        table.append(row)
    
    filepath = 'output/components/table_MEMORY_SELECTION.csv'
    with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=table[0].keys())
        writer.writeheader()
        writer.writerows(table)
    
    print(f"✓ Tabela gerada: {filepath}")
    return table


def generate_flow_table(sequence_name: str, input_vars: List[str], 
                       flow_function: Callable, filename: str):
    """
    Gera tabela-verdade para um fluxo lógico específico.
    
    Args:
        sequence_name: Nome descritivo do fluxo
        input_vars: Lista com nomes das variáveis de entrada
        flow_function: Função que implementa o fluxo
        filename: Nome do arquivo CSV
    """
    ensure_output_dir()
    
    num_inputs = len(input_vars)
    table = []
    
    for combination in product([0, 1], repeat=num_inputs):
        row = {}
        
        # Adiciona as entradas
        for i, var_name in enumerate(input_vars):
            row[var_name] = combination[i]
        
        # Calcula a saída do fluxo
        outputs = flow_function(list(combination))
        
        # Adiciona as saídas
        if isinstance(outputs, dict):
            row.update(outputs)
        else:
            row['Saída_Final'] = outputs
        
        table.append(row)
    
    filepath = f"output/flows/{filename}.csv"
    with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
        if table:
            writer = csv.DictWriter(csvfile, fieldnames=table[0].keys())
            writer.writeheader()
            writer.writerows(table)
    
    print(f"✓ Tabela de fluxo gerada: {filepath}")
    return table


def generate_memory_selection_flow():
    """
    Fluxo: Ponteiro → Seleção MUX → Leitura da Memória
    
    Este fluxo simula:
    1. Ponteiro define endereço (BA)
    2. MUX seleciona bits da memória correspondentes
    """
    
    # Simula memória fixa para o fluxo
    memoria_exemplo = [1, 0, 1, 1, 0, 1, 0, 0]
    
    def flow_logic(inputs):
        """
        inputs: [ponteiro_q0, ponteiro_q1, nivel_q0, nivel_q1]
        """
        ponteiro = (inputs[1] << 1) | inputs[0]
        nivel = (inputs[3] << 1) | inputs[2]
        
        # Comparador apenas define o modo, não controla o MUX
        modo = 'EXIBINDO' if ponteiro < nivel else 'AGUARDANDO'
        
        # MUX controlado pelo Ponteiro
        # Ponteiro Q0 -> MUX A (S0)
        # Ponteiro Q1 -> MUX B (S1)
        
        idx_a = (ponteiro * 2) % 8
        idx_b = (ponteiro * 2 + 1) % 8
        
        mux_a = memoria_exemplo[idx_a]
        mux_b = memoria_exemplo[idx_b]
        
        return {
            'B_Ponteiro': ponteiro,
            'B_Nivel': nivel,
            'B_Modo': modo,
            'C_Sel_A': inputs[0],
            'C_Sel_B': inputs[1],
            'C_MUX_A': mux_a,
            'C_MUX_B': mux_b
        }
    
    return generate_flow_table(
        sequence_name='Fluxo de Seleção de Memória',
        input_vars=['B_PONTEIRO_Q0', 'B_PONTEIRO_Q1', 
                   'B_NIVEL_Q0', 'B_NIVEL_Q1'],
        flow_function=flow_logic,
        filename='flow_MEMORY_SELECTION'
    )


def generate_complete_game_flow():
    """
    Fluxo completo do jogo: desde o click até a validação.
    
    Sequência:
    1. Jogador clica em botão -> Codificado em 2 bits (Jogador_BIT0/1)
    2. Ponteiro seleciona endereço da memória via MUX -> MUX_A/B
    3. Comparador verifica modo (Exibindo/Aguardando)
    4. Detector de erro compara MUX_A/B com Jogador_BIT0/1 (via XOR)
    
    Nota: Ponteiro e Nível usam apenas 2 bits (Q0 e Q1), valores de 0 a 3.
    """
    
    # Simula memória fixa para o fluxo (8 bits)
    memoria_exemplo = [1, 0, 1, 1, 0, 1, 0, 0]
    
    def complete_flow(inputs):
        """
        inputs: [btn0, btn1, btn2, btn3, ponteiro_q0, ponteiro_q1, nivel_q0, nivel_q1]
        """
        # Codifica o botão pressionado
        encoder = DiodeEncoder()
        btn_bits = encoder.calculate_output(inputs[0:4])
        
        # Reconstrói ponteiro e nível de 2 bits
        ponteiro = (inputs[5] << 1) | inputs[4]
        nivel = (inputs[7] << 1) | inputs[6]
        
        # MUX seleciona bits da memória baseado no ponteiro
        idx_a = (ponteiro * 2) % 8
        idx_b = (ponteiro * 2 + 1) % 8
        mux_a = memoria_exemplo[idx_a]
        mux_b = memoria_exemplo[idx_b]
        
        # Decodifica para LED (Seção D)
        decoder = Decoder()
        # Decoder inputs: A=MUX_A, B=MUX_B
        led_ativo = decoder.get_active_led([mux_a, mux_b])
        
        # Determina o modo (apenas para status)
        modo = 'EXIBINDO' if ponteiro <= nivel else 'AGUARDANDO'
        
        # Detecta erro: Comparação XOR entre MUX (Memória) e Jogador
        detector = ErrorDetector()
        error_inputs = [mux_a, mux_b, btn_bits[0], btn_bits[1]]
        erro = detector.calculate_output(error_inputs)
        
        if modo == 'AGUARDANDO':
            estado = 'ERRO' if erro else 'ACERTO'
        else:
            estado = 'AGUARDANDO'
        
        return {
            'B_Ponteiro': ponteiro,
            'B_Nivel': nivel,
            'E_BIT0': btn_bits[0],
            'E_BIT1': btn_bits[1],
            'B_Modo': modo,
            'C_MUX_A': mux_a,
            'C_MUX_B': mux_b,
            'D_LED': led_ativo,
            'F_Erro': erro,
            'F_Estado': estado
        }
    
    return generate_flow_table(
        sequence_name='Fluxo Completo do Jogo',
        input_vars=['E_BTN_VERMELHO', 'E_BTN_VERDE', 'E_BTN_AZUL', 'E_BTN_AMARELO', 
                   'B_PONTEIRO_Q0', 'B_PONTEIRO_Q1', 
                   'B_NIVEL_Q0', 'B_NIVEL_Q1'],
        flow_function=complete_flow,
        filename='flow_COMPLETE_GAME'
    )


def generate_all_tables():
    """Gera todas as tabelas-verdade do projeto."""
    print("\n" + "="*60)
    print("GERANDO TABELAS-VERDADE DO CIRCUITO GENIUS")
    print("="*60 + "\n")
    
    print("→ Componentes Básicos:")
    generate_and_gate_table()
    generate_or_gate_table()
    generate_not_gate_table()
    generate_xor_gate_table()
    
    print("\n→ Componentes Principais:")
    generate_multiplexer_table()
    generate_decoder_table()
    generate_comparator_table()
    generate_diode_encoder_table()
    generate_error_detector_table()
    
    print("\n→ Lógica de Controle:")
    generate_pointer_level_comparator_table()
    generate_memory_selection_table()
    
    print("\n→ Fluxos Lógicos:")
    generate_memory_selection_flow()
    generate_complete_game_flow()
    
    print("\n" + "="*60)
    print("✓ TODAS AS TABELAS FORAM GERADAS COM SUCESSO!")
    print("✓ Arquivos salvos em: output/")
    print("="*60 + "\n")


if __name__ == '__main__':
    generate_all_tables()
