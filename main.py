"""
Sistema de Simulação do Circuito Digital Genius
Ponto de entrada principal do projeto
"""

import sys
import time
import os
import tty
import termios
from typing import Dict, List, Any

from rich.console import Console
from rich.layout import Layout
from rich.panel import Panel
from rich.table import Table
from rich.live import Live
from rich.text import Text
from rich.align import Align
from rich import box
from rich.prompt import Prompt

from truth_tables import generate_all_tables
from circuit import demonstrate_circuit, Circuit

# ==============================================================================
# CONFIGURAÇÃO GLOBAL
# ==============================================================================
CONFIG = {
    "app": {
        "name": "GENIUS DIGITAL SIMULATOR",
        "version": "2.0.0",
        "author": "Projeto Eletrônica Digital - UEMA 2025"
    },
    "ui": {
        "theme": "monokai",
        "refresh_rate": 10,
        "height": 30
    },
    "colors": {
        "primary": "cyan",
        "secondary": "yellow",
        "danger": "red",
        "success": "green",
        "highlight": "magenta",
        "text": "white",
        "dim": "dim white"
    },
    "symbols": {
        "led_on": "◉",
        "led_off": "○",
        "pointer": "➤",
        "memory_slot": "▢",
        "memory_filled": "▣"
    },
    "simulation": {
        "auto_advance_delay": 0.5
    }
}

console = Console()

class GeniusTUI:
    """
    Interface de Usuário baseada em Texto (TUI) para o Simulador Genius.
    Gerencia o estado da interface, renderização e entrada do usuário.
    """
    
    def __init__(self):
        self.circuit = Circuit()
        self.logs: List[str] = []
        self.last_action_result: Dict = {}
        self.running = True
        self.menu_state = "main"  # main, autorun_select, config
        self.autorun_speed = 0.8
        self.show_full_state = True
        
        self.main_menu_options = [
            ("Gerar Sequência", "1"),
            ("Avançar Ponteiro", "2"),
            ("Botão VERMELHO", "R"),
            ("Botão VERDE", "G"),
            ("Botão AZUL", "B"),
            ("Botão AMARELO", "Y"),
            ("Resetar", "0"),
            ("Auto Run", "A"),
            ("Configurações", "C"),
            ("Tabelas", "T"),
            ("Sair", "Q")
        ]
        
        self.autorun_menu_options = [
            ("Demo (Assistir)", "DEMO"),
            ("Treino (Jogar)", "TREINO"),
            ("Voltar", "BACK")
        ]
        
        self.config_menu_options = [
            ("Velocidade: Normal", "SPEED"),
            ("Exibir Estado: Completo", "STATE"),
            ("Voltar", "BACK")
        ]
        
        self.selected_option = 0
        self.log("Sistema inicializado. Use as setas para navegar.")

    def log(self, message: str, level: str = "info"):
        """Adiciona uma mensagem ao log do sistema."""
        timestamp = time.strftime("%H:%M:%S")
        color = "white"
        if level == "error": color = "red"
        elif level == "success": color = "green"
        elif level == "warning": color = "yellow"
        
        self.logs.append(f"[{color}][{timestamp}] {message}[/{color}]")
        # Mantém apenas os últimos 8 logs
        if len(self.logs) > 8:
            self.logs.pop(0)

    def get_header(self) -> Panel:
        """Gera o cabeçalho da aplicação (Minimalista)."""
        # Retorna um painel vazio ou muito discreto se o usuário quiser remover
        # Mas para manter o estilo bashtop, um header fino é bom.
        # Vamos simplificar ao máximo.
        return None # Removemos do layout

    def get_circuit_state_panel(self) -> Panel:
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
        mode_pt = mode_map.get(self.circuit.mode, self.circuit.mode)
        mode_color = "green" if self.circuit.mode == "IDLE" else "yellow" if self.circuit.mode == "SHOWING" else "cyan" if self.circuit.mode == "WAITING" else "red"
        
        game_over_pt = "SIM" if self.circuit.game_over else "NÃO"
        
        table.add_row("Modo de Operação", f"[{mode_color}]{mode_pt}[/]")
        table.add_row("Fim de Jogo", f"[{'red' if self.circuit.game_over else 'green'}]{game_over_pt}[/]")
        table.add_row("", "") # Spacer
        
        if self.show_full_state:
            # Contadores
            table.add_row("[bold]Contadores (74HC4040)[/]", "")
            table.add_row("Clock Global", str(self.circuit.clock_count))
            table.add_row("Ponteiro (Endereço)", f"{self.circuit.pointer:04b} ({self.circuit.pointer})")
            table.add_row("Nível (Limite)", f"{self.circuit.level:04b} (Nível {self.circuit.level + 1})")
            table.add_row("", "") # Spacer
            
            # Comparador
            comp = self.circuit.compare_pointer_level()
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
            expected = self.circuit.get_expected_color()
            mux_val = f"{expected[1]}{expected[0]}"
            color_names = {(0,0): 'VERMELHO', (1,0): 'VERDE', (0,1): 'AZUL', (1,1): 'AMARELO'}
            color_name = color_names.get(expected, 'UNK')
            table.add_row("MUX (74HC153) Out", f"{mux_val}b ({color_name})")
            
            # Decoder Output
            led_color = self.last_action_result.get('led_color', 'OFF')
            led_style = {'VERMELHO': 'red', 'VERDE': 'green', 'AZUL': 'blue', 'AMARELO': 'yellow'}.get(led_color, 'white')
            table.add_row("Decoder (74HC139)", f"[{led_style}]{led_color}[/]")
            
            # Error Detector
            err = self.last_action_result.get('error_detected', 0)
            err_str = "ERRO" if err == 1 else "OK"
            err_style = "red" if err == 1 else "green"
            table.add_row("Detector Erro (XOR)", f"[{err_style}]{err_str}[/]")
            
            # Button Encoder
            btn_code = self.last_action_result.get('button_code', (0,0))
            btn_val = f"{btn_code[1]}{btn_code[0]}"
            btn_names = {'00': 'VERMELHO', '01': 'VERDE', '10': 'AZUL', '11': 'AMARELO'}
            btn_name = btn_names.get(btn_val, 'NENHUM')
            table.add_row("Encoder Diodos", f"{btn_val}b ({btn_name})")
        else:
            table.add_row("[dim]Detalhes ocultos[/]", "")
            table.add_row("[dim]Ative em Configurações[/]", "")
        
        return Panel(table, title="[bold]Estado do Hardware[/]", border_style=CONFIG['colors']['primary'])

    def get_visual_panel(self) -> Panel:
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
        
        active_led = self.last_action_result.get('led_color', 'OFF')
        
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
        
        mem_val = self.circuit.get_memory_value()
        mem_bin = f"{mem_val:08b}"
        
        # Mapeamento: 2 bits por cor (4 posições de memória)
        color_map = {'00': 'VERMELHO', '01': 'VERDE', '10': 'AZUL', '11': 'AMARELO'}
        color_styles = {'VERMELHO': 'red', 'VERDE': 'green', 'AZUL': 'blue', 'AMARELO': 'yellow'}
        
        for i in range(4):
            # Lê bits na ordem: End 0 = Q1Q0, End 1 = Q3Q2, End 2 = Q5Q4, End 3 = Q7Q6
            bit_pair = mem_bin[7-(i*2+1)] + mem_bin[7-(i*2)]
            color = color_map.get(bit_pair, "UNK")
            style = color_styles.get(color, "white")
            
            pointer_icon = ">" if self.circuit.pointer == i else " "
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

    def get_controls_panel(self) -> Panel:
        """Gera o painel de menu interativo."""
        table = Table(box=box.SIMPLE, expand=True, show_header=False, padding=(0,1))
        table.add_column("Opção", no_wrap=True)
        
        if self.menu_state == "main":
            options = self.main_menu_options
            title = "[bold]Menu Principal[/]"
        elif self.menu_state == "autorun_select":
            options = self.autorun_menu_options
            title = "[bold]Modo Auto Run[/]"
        else: # config
            options = self.config_menu_options
            title = "[bold]Configurações[/]"
        
        for i, (label, _) in enumerate(options):
            if i == self.selected_option:
                style = "bold black on cyan"
                prefix = "➤ "
            else:
                style = "dim white"
                prefix = "  "
            table.add_row(f"[{style}]{prefix}{label}[/]")
            
        return Panel(table, title=title, border_style="white")

    def start_auto_run(self, is_demo: bool):
        """Executa uma demonstração automática do jogo."""
        self.log(f"Iniciando Auto Run ({'Demo' if is_demo else 'Treino'})...", "highlight")
        self.circuit.reset()
        
        # 1. Gerar Sequência
        self.last_action_result = self.circuit.simulate({
            'button_pressed': [0, 0, 0, 0],
            'clock_pulse': True,
            'store_sequence': True
        })
        self.log("Sequência gerada.", "success")
        
        # Renderiza estado inicial
        console.clear()
        console.print(self.render())
        time.sleep(1 * self.autorun_speed)
        
        # Loop de níveis (até o limite da memória ou erro)
        while self.circuit.level <= 3 and not self.circuit.game_over:
            level = self.circuit.level
            self.log(f"--- NÍVEL {level + 1} ---", "highlight")
            
            # --- FASE DE EXIBIÇÃO ---
            self.log("Exibindo sequência...", "info")
            self.circuit.pointer = 0
            self.circuit.mode = "SHOWING"
            
            # Atualiza estado antes de começar
            self.last_action_result = self.circuit.simulate({})
            console.clear()
            console.print(self.render())
            time.sleep(0.5 * self.autorun_speed)

            for i in range(level + 1):
                # Atualiza estado no ponteiro atual
                self.last_action_result = self.circuit.simulate({})
                led = self.last_action_result.get('led_color', 'OFF')
                self.log(f"Passo {i+1}/{level + 1}: {led}")
                
                # Renderiza para mostrar o LED aceso
                console.clear()
                console.print(self.render())
                time.sleep(0.8 * self.autorun_speed)
                
                # Avança ponteiro manualmente (sem pressionar botão)
                self.circuit.pointer += 1
                
                # Apaga LED após avanço
                self.last_action_result = self.circuit.simulate({})
                self.last_action_result['led_color'] = 'OFF'
                console.clear()
                console.print(self.render())
                time.sleep(0.3 * self.autorun_speed)
            
            # Reset ponteiro para fase de resposta
            self.circuit.pointer = 0
            self.circuit.mode = "WAITING"
            self.last_action_result = self.circuit.simulate({})
            self.log("Vez do Jogador...", "warning")
            console.clear()
            console.print(self.render())
            time.sleep(1 * self.autorun_speed)
            
            # --- FASE DE RESPOSTA ---
            if is_demo:
                # Modo Demo: Computador joga
                mem_val = self.circuit.get_memory_value()
                mem_bin = f"{mem_val:08b}"
                color_map = {'00': 0, '01': 1, '10': 2, '11': 3}
                colors = ['VERMELHO', 'VERDE', 'AZUL', 'AMARELO']
                
                for i in range(level + 1):
                    bit_pair = mem_bin[7-(i*2+1)] + mem_bin[7-(i*2)]
                    btn_idx = color_map.get(bit_pair, 0)
                    
                    buttons = [0, 0, 0, 0]
                    buttons[btn_idx] = 1
                    
                    self.log(f"Demo: Pressionando {colors[btn_idx]}...")
                    self.last_action_result = self.circuit.simulate({
                        'button_pressed': buttons,
                        'clock_pulse': False,
                        'store_sequence': False
                    })
                    
                    console.clear()
                    console.print(self.render())
                    
                    if self.last_action_result['status'] == 'GAME_OVER':
                        self.log("Erro na demo!", "error")
                        time.sleep(2 * self.autorun_speed)
                        return
                    elif self.last_action_result['status'] == 'VICTORY':
                        self.log("VITÓRIA! Jogo Concluído!", "success")
                        time.sleep(3 * self.autorun_speed)
                        return
                    elif self.last_action_result['status'] == 'LEVEL_UP':
                        self.log(f"Nível {level + 1} completo!", "success")
                    
                    time.sleep(0.8 * self.autorun_speed)
                    
                    # Apaga LED após resposta
                    if i < level:  # Não apaga no último
                        self.last_action_result['led_color'] = 'OFF'
                        console.clear()
                        console.print(self.render())
                        time.sleep(0.3 * self.autorun_speed)
            else:
                # Modo Treino: Jogador joga (Menu Interativo)
                steps_completed = 0
                selected_color_idx = 0
                colors = ['VERMELHO', 'VERDE', 'AZUL', 'AMARELO']
                
                while steps_completed <= level and not self.circuit.game_over:
                    # Renderiza menu de seleção
                    menu_table = Table(box=box.ROUNDED, title="Selecione a Cor (Setas + Enter)")
                    menu_table.add_column("Opção", justify="center")
                    
                    for idx, color_name in enumerate(colors):
                        if idx == selected_color_idx:
                            style = "bold black on white"
                            prefix = "➤ "
                        else:
                            style = "dim white"
                            prefix = "  "
                        menu_table.add_row(f"[{style}]{prefix}{color_name}[/]")
                    
                    console.clear()
                    console.print(self.render())
                    console.print(Align.center(menu_table))
                    
                    key = get_key()
                    
                    if key == '\x1b[A': # UP
                        selected_color_idx = (selected_color_idx - 1) % 4
                    elif key == '\x1b[B': # DOWN
                        selected_color_idx = (selected_color_idx + 1) % 4
                    elif key in ['\r', '\n']: # ENTER
                        # Confirma seleção
                        buttons = [0, 0, 0, 0]
                        buttons[selected_color_idx] = 1
                        
                        self.last_action_result = self.circuit.simulate({
                            'button_pressed': buttons,
                            'clock_pulse': False,
                            'store_sequence': False
                        })
                        
                        console.clear()
                        console.print(self.render())
                        
                        if self.last_action_result['status'] == 'GAME_OVER':
                            self.log("FIM DE JOGO!", "error")
                            time.sleep(2 * self.autorun_speed)
                            return
                        elif self.last_action_result['status'] == 'VICTORY':
                            self.log("VITÓRIA! Você venceu!", "success")
                            time.sleep(3 * self.autorun_speed)
                            return
                        elif self.last_action_result['status'] == 'CORRECT':
                            self.log("Correto!", "success")
                            steps_completed += 1
                            time.sleep(0.5 * self.autorun_speed)
                        elif self.last_action_result['status'] == 'LEVEL_UP':
                            self.log(f"Nível {level + 1} completo!", "success")
                            steps_completed += 1
                            time.sleep(0.5 * self.autorun_speed)
                            
                    elif key.upper() == 'Q':
                        return

            self.log("Nível concluído!", "success")
            time.sleep(1 * self.autorun_speed)
            
        self.log("Demonstração concluída!", "highlight")
        time.sleep(2 * self.autorun_speed)

    def get_logs_panel(self) -> Panel:
        """Gera o painel de logs."""
        log_text = "\n".join(self.logs[-8:])  # Apenas últimos 8 logs
        return Panel(log_text, title="[bold]Logs do Sistema[/]", border_style="dim white")

    def render(self) -> Layout:
        """Monta o layout completo."""
        layout = Layout()
        
        # Estrutura Principal (sem header)
        layout.split_column(
            Layout(name="main", ratio=1),
            Layout(name="footer", size=10)
        )
        
        # Corpo dividido em 3 colunas
        layout["main"].split_row(
            Layout(name="left", ratio=1),
            Layout(name="center", ratio=1),
            Layout(name="right", ratio=1)
        )
        
        # Preenche os slots
        layout["left"].update(self.get_circuit_state_panel())
        layout["center"].update(self.get_visual_panel())
        layout["right"].update(self.get_controls_panel())
        layout["footer"].update(self.get_logs_panel())
        
        return layout

    def process_input(self, choice: str):
        """Processa a entrada do usuário."""
        choice = choice.upper()
        
        if choice == 'Q':
            self.running = False
            return

        try:
            if choice == '1':
                self.last_action_result = self.circuit.simulate({
                    'button_pressed': [0, 0, 0, 0],
                    'clock_pulse': True,
                    'store_sequence': True
                })
                self.log("Sequência gerada.", "success")
                
            elif choice == '2':
                # Avança ponteiro manualmente (respeitando limite de 2 bits)
                self.circuit.pointer = (self.circuit.pointer + 1) & 0x03
                self.last_action_result = self.circuit.simulate({})
                
                # Verifica se passou do nível atual
                if self.circuit.pointer > self.circuit.level:
                     self.log(f"Ponteiro ({self.circuit.pointer}) > Nível ({self.circuit.level}). Fim da Sequência.", "warning")
                else:
                    self.log(f"Ponteiro avançado para {self.circuit.pointer}")
                    
            elif choice in ['R', 'G', 'B', 'Y']:
                btn_map = {'R': 0, 'G': 1, 'B': 2, 'Y': 3}
                colors = ['VERMELHO', 'VERDE', 'AZUL', 'AMARELO']
                idx = btn_map[choice]
                
                buttons = [0, 0, 0, 0]
                buttons[idx] = 1
                
                self.log(f"Botão {colors[idx]} pressionado...")
                self.last_action_result = self.circuit.simulate({
                    'button_pressed': buttons,
                    'clock_pulse': False,
                    'store_sequence': False
                })
                
                status = self.last_action_result['status']
                if status == 'GAME_OVER':
                    self.log("FIM DE JOGO!", "error")
                    time.sleep(1)
                    self.circuit.reset()
                elif status == 'VICTORY':
                    self.log("VITÓRIA! Você venceu!", "success")
                    time.sleep(1)
                    self.circuit.reset()
                elif status == 'LEVEL_UP':
                    self.log(f"Nível {self.circuit.level + 1} completo!", "success")
                elif status == 'CORRECT':
                    self.log("Correto!", "success")
                    
            elif choice == '0':
                self.circuit.reset()
                self.last_action_result = {}
                self.log("Circuito reiniciado.", "warning")
                
            elif choice == 'A':
                self.menu_state = "autorun_select"
                self.selected_option = 0
                self.log("Selecione o modo Auto Run...", "info")
            
            elif choice == 'DEMO':
                self.menu_state = "main"
                self.selected_option = 0
                self.start_auto_run(True)
                
            elif choice == 'TREINO':
                self.menu_state = "main"
                self.selected_option = 0
                self.start_auto_run(False)
                
            elif choice == 'C':
                self.menu_state = "config"
                self.selected_option = 0
                self.log("Configurações...", "info")
                
            elif choice == 'SPEED':
                speeds = [0.8, 0.4, 1.5]
                labels = ["Normal", "Rápido", "Lento"]
                try:
                    curr_idx = speeds.index(self.autorun_speed)
                except ValueError:
                    curr_idx = 0
                next_idx = (curr_idx + 1) % len(speeds)
                self.autorun_speed = speeds[next_idx]
                self.config_menu_options[0] = (f"Velocidade: {labels[next_idx]}", "SPEED")
                self.log(f"Velocidade alterada para {labels[next_idx]}", "info")
                
            elif choice == 'STATE':
                self.show_full_state = not self.show_full_state
                label = "Completo" if self.show_full_state else "Mínimo"
                self.config_menu_options[1] = (f"Exibir Estado: {label}", "STATE")
                self.log(f"Exibição de estado: {label}", "info")

            elif choice == 'BACK':
                self.menu_state = "main"
                self.selected_option = 0
                
            elif choice == 'T':
                self.log("Gerando tabelas-verdade...", "info")
                generate_all_tables()
                self.log("Tabelas geradas em output/", "success")
                
            elif choice == 'D':
                self.log("Abrindo documentação...", "info")
                # Em uma TUI real, abriríamos um modal. Aqui apenas logamos.
                self.log("Consulte docs/documentation.md", "warning")
                
        except Exception as e:
            self.log(f"Erro: {str(e)}", "error")

    def run(self):
        """Loop principal da aplicação."""
        with Live(self.render(), refresh_per_second=CONFIG['ui']['refresh_rate'], screen=True, auto_refresh=False) as live:
            while self.running:
                live.update(self.render())
                live.refresh()
                
                try:
                    key = get_key()
                    
                    if self.menu_state == "autorun_select":
                        current_options = self.autorun_menu_options
                    elif self.menu_state == "config":
                        current_options = self.config_menu_options
                    else:
                        current_options = self.main_menu_options
                    
                    if key == '\x1b[A': # Seta Cima
                        self.selected_option = (self.selected_option - 1) % len(current_options)
                    elif key == '\x1b[B': # Seta Baixo
                        self.selected_option = (self.selected_option + 1) % len(current_options)
                    elif key == '\r' or key == '\n': # Enter
                        _, cmd = current_options[self.selected_option]
                        self.process_input(cmd)
                    elif key.upper() == 'Q':
                        self.running = False
                        
                except KeyboardInterrupt:
                    self.running = False


def get_key():
    """Lê uma tecla pressionada (Linux/Unix)."""
    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    try:
        tty.setraw(sys.stdin.fileno())
        ch = sys.stdin.read(1)
        if ch == '\x1b':  # Escape sequence (setas)
            ch += sys.stdin.read(2)
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
    return ch

def main():
    tui = GeniusTUI()
    tui.run()
    console.print("[bold green]Sistema encerrado com sucesso.[/]")

if __name__ == "__main__":
    main()

