"""
Funções para geração de tabelas-verdade e exportação para CSV.
Suporta tabelas de componentes individuais e fluxos lógicos completos.
"""

import csv
import os
from typing import List, Dict, Any, Callable
from itertools import product
from components.logic_gates import *


def ensure_output_dir():
    """Garante que o diretório output/ existe."""
    os.makedirs('output', exist_ok=True)


def generate_component_table(component_class, num_inputs: int, 
                            input_names: List[str], 
                            output_name: str,
                            filename: str) -> List[Dict[str, Any]]:
    """
    Gera tabela-verdade para um componente individual.
    
    Args:
        component_class: Classe do componente a ser testado
        num_inputs: Número de entradas
        input_names: Lista com nomes das entradas
        output_name: Nome da saída
        filename: Nome do arquivo CSV (sem extensão)
        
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
    
    # Salva em CSV
    filepath = f"output/{filename}.csv"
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
        filename='table_AND_GATE'
    )


def generate_or_gate_table():
    """Gera tabela-verdade da porta OR."""
    return generate_component_table(
        component_class=OR,
        num_inputs=2,
        input_names=['A', 'B'],
        output_name='Saída',
        filename='table_OR_GATE'
    )


def generate_not_gate_table():
    """Gera tabela-verdade da porta NOT."""
    return generate_component_table(
        component_class=NOT,
        num_inputs=1,
        input_names=['A'],
        output_name='Saída',
        filename='table_NOT_GATE'
    )


def generate_xor_gate_table():
    """Gera tabela-verdade da porta XOR."""
    return generate_component_table(
        component_class=XOR,
        num_inputs=2,
        input_names=['A', 'B'],
        output_name='Saída',
        filename='table_XOR_GATE'
    )


def generate_multiplexer_table():
    """
    Gera tabela-verdade do Multiplexador 4-para-1.
    Mostra todas as combinações de entradas e seleção.
    """
    ensure_output_dir()
    
    mux = Multiplexer()
    table = []
    
    # Gera todas as combinações: 4 entradas de dados + 2 de seleção = 6 bits
    for combination in product([0, 1], repeat=6):
        i0, i1, i2, i3, s0, s1 = combination
        
        row = {
            'I0': i0,
            'I1': i1,
            'I2': i2,
            'I3': i3,
            'S0': s0,
            'S1': s1,
            'Saída': mux.calculate_output(list(combination))
        }
        table.append(row)
    
    filepath = 'output/table_MULTIPLEXER_4_TO_1.csv'
    with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=table[0].keys())
        writer.writeheader()
        writer.writerows(table)
    
    print(f"✓ Tabela gerada: {filepath}")
    return table


def generate_decoder_table():
    """
    Gera tabela-verdade do Decodificador 2-para-4.
    Inclui mapeamento para cores dos LEDs.
    """
    ensure_output_dir()
    
    decoder = Decoder()
    table = []
    
    for combination in product([0, 1], repeat=2):
        a, b = combination
        outputs = decoder.calculate_output(list(combination))
        led_color = decoder.get_active_led(list(combination))
        
        row = {
            'A (Bit0)': a,
            'B (Bit1)': b,
            'Y0': outputs[0],
            'Y1': outputs[1],
            'Y2': outputs[2],
            'Y3': outputs[3],
            'LED_Ativo': led_color
        }
        table.append(row)
    
    filepath = 'output/table_DECODER_2_TO_4.csv'
    with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=table[0].keys())
        writer.writeheader()
        writer.writerows(table)
    
    print(f"✓ Tabela gerada: {filepath}")
    return table


def generate_comparator_table():
    """
    Gera tabela-verdade do Comparador de 4 bits (simplificada para 2 bits).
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
                'A (decimal)': a_val,
                'B (decimal)': b_val,
                'A>B': result['A>B'],
                'A=B': result['A=B'],
                'A<B': result['A<B']
            }
            table.append(row)
    
    filepath = 'output/table_COMPARATOR_4BIT.csv'
    with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=table[0].keys())
        writer.writeheader()
        writer.writerows(table)
    
    print(f"✓ Tabela gerada: {filepath}")
    return table


def generate_diode_encoder_table():
    """
    Gera tabela-verdade do Codificador de Diodos.
    Mapeia botões para códigos binários.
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
            'BTN0_Vermelho': buttons[0],
            'BTN1_Verde': buttons[1],
            'BTN2_Azul': buttons[2],
            'BTN3_Amarelo': buttons[3],
            'BIT0': bit0,
            'BIT1': bit1,
            'Cor': button_colors[i]
        }
        table.append(row)
    
    # Adiciona caso de nenhum botão pressionado
    row = {
        'BTN0_Vermelho': 0,
        'BTN1_Verde': 0,
        'BTN2_Azul': 0,
        'BTN3_Amarelo': 0,
        'BIT0': 0,
        'BIT1': 0,
        'Cor': 'NENHUM'
    }
    table.append(row)
    
    filepath = 'output/table_DIODE_ENCODER.csv'
    with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=table[0].keys())
        writer.writeheader()
        writer.writerows(table)
    
    print(f"✓ Tabela gerada: {filepath}")
    return table


def generate_error_detector_table():
    """
    Gera tabela-verdade do Detector de Erro (XOR).
    Compara memória com entrada do jogador.
    """
    ensure_output_dir()
    
    detector = ErrorDetector()
    table = []
    
    colors = ['VERMELHO', 'VERDE', 'AZUL', 'AMARELO']
    
    for combination in product([0, 1], repeat=4):
        mem_bit0, mem_bit1, btn_bit0, btn_bit1 = combination
        
        mem_code = (mem_bit1 << 1) | mem_bit0
        btn_code = (btn_bit1 << 1) | btn_bit0
        
        error = detector.calculate_output(list(combination))
        
        row = {
            'MEM_BIT0': mem_bit0,
            'MEM_BIT1': mem_bit1,
            'Cor_Esperada': colors[mem_code],
            'BTN_BIT0': btn_bit0,
            'BTN_BIT1': btn_bit1,
            'Cor_Pressionada': colors[btn_code],
            'ERRO': error,
            'Status': 'GAME OVER' if error == 1 else 'ACERTO'
        }
        table.append(row)
    
    filepath = 'output/table_ERROR_DETECTOR.csv'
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
    
    filepath = f"output/{filename}.csv"
    with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
        if table:
            writer = csv.DictWriter(csvfile, fieldnames=table[0].keys())
            writer.writeheader()
            writer.writerows(table)
    
    print(f"✓ Tabela de fluxo gerada: {filepath}")
    return table


def generate_player_to_multiplexer_flow():
    """
    Fluxo: Entrada do Jogador → Ponteiro → Nível (Comparação) → Multiplexador
    
    Este fluxo simula:
    1. Jogador pressiona botão
    2. Sistema verifica ponteiro atual
    3. Compara com nível
    4. Multiplexador seleciona fonte de dados apropriada
    """
    
    def flow_logic(inputs):
        """
        inputs: [click_jogador, ponteiro_bit0, ponteiro_bit1, nivel_bit0, nivel_bit1]
        """
        click = inputs[0]
        ponteiro = (inputs[2] << 1) | inputs[1]  # Reconstrói ponteiro
        nivel = (inputs[4] << 1) | inputs[3]      # Reconstrói nível
        
        # Comparador: verifica se ponteiro < nivel (ainda exibindo sequência)
        # ou ponteiro >= nivel (aguardando resposta do jogador)
        modo_exibicao = 1 if ponteiro < nivel else 0
        modo_resposta = 1 if ponteiro >= nivel else 0
        
        # Multiplexador: seleciona fonte
        # Se modo_exibicao=1 → seleciona memória (dados gravados)
        # Se modo_resposta=1 → seleciona entrada do jogador
        
        if modo_exibicao:
            fonte = 'MEMORIA'
            mux_select = 0
        else:
            fonte = 'JOGADOR'
            mux_select = 1
        
        return {
            'Ponteiro': ponteiro,
            'Nivel': nivel,
            'Modo_Exibicao': modo_exibicao,
            'Modo_Resposta': modo_resposta,
            'MUX_Select': mux_select,
            'Fonte_Dados': fonte
        }
    
    return generate_flow_table(
        sequence_name='Jogador → Ponteiro → Nível → Multiplexador',
        input_vars=['Click_Jogador', 'Ponteiro_Bit0', 'Ponteiro_Bit1', 
                   'Nivel_Bit0', 'Nivel_Bit1'],
        flow_function=flow_logic,
        filename='flow_JOGADOR_TO_MULTIPLEXER'
    )


def generate_complete_game_flow():
    """
    Fluxo completo do jogo: desde o click até a validação.
    
    Sequência:
    1. Jogador clica em botão
    2. Botão é codificado em 2 bits
    3. Comparador verifica se é hora de responder
    4. Multiplexador seleciona fonte (memória ou jogador)
    5. Detector de erro valida a resposta
    """
    
    def complete_flow(inputs):
        """
        inputs: [btn0, btn1, btn2, btn3, mem_bit0, mem_bit1, ponteiro, nivel]
        """
        # Codifica o botão pressionado
        encoder = DiodeEncoder()
        btn_bits = encoder.calculate_output(inputs[0:4])
        
        ponteiro = inputs[6]
        nivel = inputs[7]
        
        # Determina o modo
        if ponteiro < nivel:
            modo = 'EXIBICAO'
            dados_selecionados = (inputs[4], inputs[5])  # Memória
        else:
            modo = 'RESPOSTA'
            dados_selecionados = btn_bits  # Jogador
        
        # Detecta erro (apenas no modo resposta)
        if modo == 'RESPOSTA':
            detector = ErrorDetector()
            error_inputs = [inputs[4], inputs[5], btn_bits[0], btn_bits[1]]
            erro = detector.calculate_output(error_inputs)
            status = 'GAME_OVER' if erro else 'ACERTO'
        else:
            erro = 0
            status = 'AGUARDANDO'
        
        return {
            'BTN_Bit0': btn_bits[0],
            'BTN_Bit1': btn_bits[1],
            'Ponteiro': ponteiro,
            'Nivel': nivel,
            'Modo': modo,
            'Dados_Bit0': dados_selecionados[0],
            'Dados_Bit1': dados_selecionados[1],
            'ERRO': erro,
            'Status': status
        }
    
    return generate_flow_table(
        sequence_name='Fluxo Completo do Jogo',
        input_vars=['BTN0', 'BTN1', 'BTN2', 'BTN3', 'MEM_Bit0', 'MEM_Bit1', 
                   'Ponteiro', 'Nivel'],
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
    
    print("\n→ Fluxos Lógicos:")
    generate_player_to_multiplexer_flow()
    generate_complete_game_flow()
    
    print("\n" + "="*60)
    print("✓ TODAS AS TABELAS FORAM GERADAS COM SUCESSO!")
    print("✓ Arquivos salvos em: output/")
    print("="*60 + "\n")


if __name__ == '__main__':
    generate_all_tables()
