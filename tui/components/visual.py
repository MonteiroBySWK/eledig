from rich.panel import Panel
from rich.table import Table
from rich.layout import Layout
from rich import box
from tui.config import CONFIG
from circuit import Circuit

def render_visual_panel(circuit: Circuit, last_action_result: dict) -> Panel:
    """Gera o painel visual com LEDs e Memória."""
    layout = Layout()
    layout.split_column(
        Layout(name="leds", ratio=1),
        Layout(name="memory", ratio=2)
    )
    
    # --- LEDs (Saída do 74HC139) ---
    led_grid = Table.grid(expand=True, padding=2)
    led_grid.add_column(justify="center")
    led_grid.add_column(justify="center")
    led_grid.add_column(justify="center")
    led_grid.add_column(justify="center")
    
    active_led = last_action_result.get('led_color', 'OFF')
    
    def get_led_render(color, name, code):
        is_on = active_led == name
        symbol = CONFIG['symbols']['led_on'] if is_on else CONFIG['symbols']['led_off']
        style = f"bold {color}" if is_on else "dim white"
        return f"[{style}]{symbol}\n{name}\n({code})[/]"

    led_grid.add_row(
        get_led_render("red", "VERMELHO", "00"),
        get_led_render("green", "VERDE", "01"),
        get_led_render("blue", "AZUL", "10"),
        get_led_render("yellow", "AMARELO", "11")
    )
    
    # --- Memória (74HC574) ---
    mem_table = Table(title="Memória RAM (74HC574 - 8 bits)", box=box.SIMPLE_HEAD, expand=True)
    mem_table.add_column("End", justify="right", style="dim")
    mem_table.add_column("Bits", justify="center")
    mem_table.add_column("Cor Armazenada", justify="left")
    
    mem_val = circuit.get_memory_value()
    mem_bin = f"{mem_val:08b}"
    
    # Mapeamento: 2 bits por cor (4 posições de memória)
    color_map = {'00': 'VERMELHO', '01': 'VERDE', '10': 'AZUL', '11': 'AMARELO'}
    color_styles = {'VERMELHO': 'red', 'VERDE': 'green', 'AZUL': 'blue', 'AMARELO': 'yellow'}
    
    for i in range(4):
        # Lê bits na ordem: End 0 = Q1Q0, End 1 = Q3Q2, End 2 = Q5Q4, End 3 = Q7Q6
        bit_pair = mem_bin[7-(i*2+1)] + mem_bin[7-(i*2)]
        color = color_map.get(bit_pair, "UNK")
        style = color_styles.get(color, "white")
        
        pointer_icon = ">" if circuit.pointer == i else " "
        mem_table.add_row(
            f"{pointer_icon} {i}",
            f"[{style}]{bit_pair}[/]",
            f"[{style}]{color}[/]"
        )

    # Combina em um layout interno
    main_grid = Table.grid(expand=True)
    main_grid.add_row(Panel(led_grid, title="Saída (LEDs)", border_style="white"))
    main_grid.add_row(Panel(mem_table, title="Conteúdo da Memória", border_style="white"))
    
    return Panel(main_grid, title="[bold]Visualização[/]", border_style=CONFIG['colors']['secondary'])
