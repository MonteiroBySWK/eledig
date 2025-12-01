from rich.panel import Panel
from rich.table import Table
from rich import box
from tui.config import CONFIG
from circuit import Circuit

def render_circuit_state(circuit: Circuit, last_action_result: dict, show_full_state: bool) -> Panel:
    """Gera o painel com o estado interno do circuito (Contadores, Comparadores)."""
    table = Table(box=box.SIMPLE, expand=True, show_header=False)
    table.add_column("Componente", style=CONFIG['colors']['highlight'])
    table.add_column("Valor", justify="right")
    
    # Estado Geral
    mode_map = {
        "IDLE": "PARADO",
        "SHOWING": "EXIBINDO",
        "WAITING": "AGUARDANDO",
        "GAME_OVER": "FIM DE JOGO",
        "VICTORY": "VITÓRIA"
    }
    mode_pt = mode_map.get(circuit.mode, circuit.mode)
    mode_color = "green" if circuit.mode == "IDLE" else "yellow" if circuit.mode == "SHOWING" else "cyan" if circuit.mode == "WAITING" else "red"
    
    game_over_pt = "SIM" if circuit.game_over else "NÃO"
    
    table.add_row("Modo de Operação", f"[{mode_color}]{mode_pt}[/]")
    table.add_row("Fim de Jogo", f"[{'red' if circuit.game_over else 'green'}]{game_over_pt}[/]")
    table.add_row("", "") # Spacer
    
    if show_full_state:
        # Contadores
        table.add_row("[bold]Contadores (74HC4040)[/]", "")
        table.add_row("Clock Global", str(circuit.clock_count))
        table.add_row("Ponteiro (Endereço)", f"{circuit.pointer:04b} ({circuit.pointer})")
        table.add_row("Nível (Limite)", f"{circuit.level:04b} (Nível {circuit.level + 1})")
        table.add_row("", "") # Spacer
        
        # Comparador
        comp = circuit.compare_pointer_level()
        if comp['A>B']:
            comp_status = "[cyan]A > B (Fim Sequência)[/]"
        elif comp['A=B']:
            comp_status = "[yellow]A = B (Último Passo)[/]"
        else:
            comp_status = "[green]A < B (Jogando)[/]"
        
        table.add_row("[bold]Comparador (74HC85)[/]", "")
        table.add_row("Status (Ponteiro vs Nível)", comp_status)
        table.add_row("A>B", str(comp['A>B']))
        table.add_row("A=B", str(comp['A=B']))
        table.add_row("A<B", str(comp['A<B']))
        table.add_row("", "") # Spacer

        # Sinais Lógicos
        table.add_row("[bold]Sinais Lógicos[/]", "")
        
        # MUX Output
        expected = circuit.get_expected_color()
        mux_val = f"{expected[1]}{expected[0]}"
        color_names = {(0,0): 'VERMELHO', (1,0): 'VERDE', (0,1): 'AZUL', (1,1): 'AMARELO'}
        color_name = color_names.get(expected, 'UNK')
        table.add_row("MUX (74HC153) Out", f"{mux_val}b ({color_name})")
        
        # Decoder Output
        led_color = last_action_result.get('led_color', 'OFF')
        led_style = {'VERMELHO': 'red', 'VERDE': 'green', 'AZUL': 'blue', 'AMARELO': 'yellow'}.get(led_color, 'white')
        table.add_row("Decoder (74HC139)", f"[{led_style}]{led_color}[/]")
        
        # Error Detector
        err = last_action_result.get('error_detected', 0)
        err_str = "ERRO" if err == 1 else "OK"
        err_style = "red" if err == 1 else "green"
        table.add_row("Detector Erro (XOR)", f"[{err_style}]{err_str}[/]")
        
        # Button Encoder
        btn_code = last_action_result.get('button_code', (0,0))
        btn_val = f"{btn_code[1]}{btn_code[0]}"
        btn_names = {'00': 'VERMELHO', '01': 'VERDE', '10': 'AZUL', '11': 'AMARELO'}
        btn_name = btn_names.get(btn_val, 'NENHUM')
        table.add_row("Encoder Diodos", f"{btn_val}b ({btn_name})")
    else:
        table.add_row("[dim]Detalhes ocultos[/]", "")
        table.add_row("[dim]Ative em Configurações[/]", "")
    
    return Panel(table, title="[bold]Estado do Hardware[/]", border_style=CONFIG['colors']['primary'])
