"""
Sistema de Simulação do Circuito Digital Genius
Ponto de entrada principal do projeto
"""

import sys
import time
import os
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
        self.log("Sistema inicializado. Aguardando comando.")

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
        mode_color = "green" if self.circuit.mode == "IDLE" else "yellow"
        table.add_row("Modo de Operação", f"[{mode_color}]{self.circuit.mode}[/]")
        table.add_row("Game Over", f"[{'red' if self.circuit.game_over else 'green'}]{self.circuit.game_over}[/]")
        table.add_row("", "") # Spacer
        
        # Contadores
        table.add_row("[bold]Contadores (74HC4040)[/]", "")
        table.add_row("Clock Global", str(self.circuit.clock_count))
        table.add_row("Ponteiro (Endereço)", f"{self.circuit.pointer:04b} ({self.circuit.pointer})")
        table.add_row("Nível (Limite)", f"{self.circuit.level:04b} ({self.circuit.level})")
        table.add_row("", "") # Spacer
        
        # Comparador
        comp = self.circuit.compare_pointer_level()
        comp_status = "A < B (Exibindo)" if comp['A<B'] else "A >= B (Aguardando)"
        table.add_row("[bold]Comparador (74HC85)[/]", "")
        table.add_row("Status (Ponteiro vs Nível)", comp_status)
        table.add_row("", "") # Spacer

        # Sinais Adicionais
        table.add_row("[bold]Sinais Lógicos[/]", "")
        
        # MUX Output
        expected = self.circuit.get_expected_color()
        mux_val = f"{expected[1]}{expected[0]}"
        table.add_row("MUX (74HC153) Out", f"{mux_val}b")
        
        # Decoder Output
        led_color = self.last_action_result.get('led_color', 'OFF')
        table.add_row("Decoder (74HC139)", led_color)
        
        # Error Detector
        err = self.last_action_result.get('error_detected', '-')
        err_str = "ERRO" if err == 1 else "OK" if err == 0 else "-"
        err_style = "red" if err == 1 else "green"
        table.add_row("Detector Erro (XOR)", f"[{err_style}]{err_str}[/]")
        
        # Inputs
        btn_code = self.last_action_result.get('button_code', (0,0))
        table.add_row("Encoder Diodos", f"{btn_code[1]}{btn_code[0]}b")
        
        return Panel(table, title="[bold]Estado do Hardware[/]", border_style=CONFIG['colors']['primary'])

    def get_visual_panel(self) -> Panel:
        """Gera o painel visual com LEDs e Memória."""
        layout = Layout()
        layout.split_column(
            Layout(name="leds", ratio=1),
            Layout(name="memory", ratio=2)
        )
        
        # --- LEDs ---
        led_grid = Table.grid(expand=True, padding=2)
        led_grid.add_column(justify="center")
        led_grid.add_column(justify="center")
        led_grid.add_column(justify="center")
        led_grid.add_column(justify="center")
        
        active_led = self.last_action_result.get('led_color', 'OFF')
        
        def get_led_render(color, name):
            is_on = active_led == name
            symbol = CONFIG['symbols']['led_on'] if is_on else CONFIG['symbols']['led_off']
            style = f"bold {color}" if is_on else "dim white"
            return f"[{style}]{symbol}\n{name}[/]"

        led_grid.add_row(
            get_led_render("red", "VERMELHO"),
            get_led_render("green", "VERDE"),
            get_led_render("blue", "AZUL"),
            get_led_render("yellow", "AMARELO")
        )
        
        # --- Memória ---
        mem_table = Table(title="Memória RAM (74HC574)", box=box.SIMPLE_HEAD, expand=True)
        mem_table.add_column("End", justify="right", style="dim")
        mem_table.add_column("Bits", justify="center")
        mem_table.add_column("Cor Armazenada", justify="left")
        
        mem_val = self.circuit.get_memory_value()
        mem_bin = f"{mem_val:08b}"
        
        color_map = {'00': 'VERMELHO', '01': 'VERDE', '10': 'AZUL', '11': 'AMARELO'}
        color_styles = {'VERMELHO': 'red', 'VERDE': 'green', 'AZUL': 'blue', 'AMARELO': 'yellow'}
        
        for i in range(4):
            bit_pair = mem_bin[7-(i*2+1)] + mem_bin[7-(i*2)]
            color = color_map.get(bit_pair, "UNK")
            style = color_styles.get(color, "white")
            
            pointer_icon = CONFIG['symbols']['pointer'] if self.circuit.pointer == i else " "
            mem_table.add_row(
                f"{pointer_icon} {i}",
                f"[{style}]{bit_pair}[/]",
                f"[{style}]{color}[/]"
            )

        # Combina em um layout interno (simulado com tabelas aninhadas ou apenas retornando um grupo)
        # Para simplificar, retornamos uma tabela contendo os dois
        main_grid = Table.grid(expand=True)
        main_grid.add_row(Panel(led_grid, title="Saída (LEDs)", border_style="white"))
        main_grid.add_row(Panel(mem_table, title="Conteúdo da Memória", border_style="white"))
        
        return Panel(main_grid, title="[bold]Visualização[/]", border_style=CONFIG['colors']['secondary'])

    def get_controls_panel(self) -> Panel:
        """Gera o painel de ajuda/controles."""
        table = Table(box=box.SIMPLE, expand=True, show_header=False)
        table.add_column("Tecla", style="bold cyan")
        table.add_column("Ação")
        
        controls = [
            ("1", "Gerar Sequência (Clock+Store)"),
            ("2", "Avançar Ponteiro (Clock)"),
            ("R", "Botão VERMELHO"),
            ("G", "Botão VERDE"),
            ("B", "Botão AZUL"),
            ("Y", "Botão AMARELO"),
            ("0", "Resetar Circuito"),
            ("A", "Auto Run (Demo Mode)"),
            ("T", "Gerar Tabelas-Verdade"),
            ("D", "Ver Documentação"),
            ("Q", "Sair")
        ]
        
        for key, desc in controls:
            table.add_row(f"[{key}]", desc)
            
        return Panel(table, title="[bold]Comandos[/]", border_style="white")

    def auto_run(self):
        """Executa uma demonstração automática do jogo."""
        # Pergunta o modo
        console.clear()
        console.print(self.render())
        mode = Prompt.ask("\n[bold yellow]Modo Auto Run:[/bold yellow] [1] Demo (Assistir) [2] Treino (Jogar)", choices=["1", "2"], default="1")
        is_demo = (mode == "1")
        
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
        time.sleep(1)
        
        # Loop de níveis (até o limite da memória ou erro)
        while self.circuit.level <= 3 and not self.circuit.game_over:
            level = self.circuit.level
            self.log(f"--- NÍVEL {level} ---", "highlight")
            
            # --- FASE DE EXIBIÇÃO ---
            self.log("Exibindo sequência...", "info")
            self.circuit.pointer = 0
            
            # Renderiza antes de começar
            console.clear()
            console.print(self.render())
            time.sleep(0.5)

            for i in range(level):
                # Simula atualização visual
                self.last_action_result = self.circuit.simulate({})
                led = self.last_action_result.get('led_color', 'OFF')
                self.log(f"Passo {i}: {led}")
                
                # Renderiza para mostrar o LED aceso
                console.clear()
                console.print(self.render())
                time.sleep(0.8)
                
                # Apaga LED (simulação visual)
                self.last_action_result['led_color'] = 'OFF'
                console.clear()
                console.print(self.render())
                time.sleep(0.2)
                
                self.circuit.pointer += 1
            
            # Reset ponteiro para fase de resposta
            self.circuit.pointer = 0
            self.log("Vez do Jogador...", "warning")
            console.clear()
            console.print(self.render())
            time.sleep(1)
            
            # --- FASE DE RESPOSTA ---
            if is_demo:
                # Modo Demo: Computador joga
                mem_val = self.circuit.get_memory_value()
                mem_bin = f"{mem_val:08b}"
                color_map = {'00': 0, '01': 1, '10': 2, '11': 3}
                colors = ['VERMELHO', 'VERDE', 'AZUL', 'AMARELO']
                
                for i in range(level):
                    bit_pair = mem_bin[7-(i*2+1)] + mem_bin[7-(i*2)]
                    btn_idx = color_map.get(bit_pair, 0)
                    
                    buttons = [0, 0, 0, 0]
                    buttons[btn_idx] = 1
                    
                    self.log(f"Auto: Pressionando {colors[btn_idx]}...")
                    self.last_action_result = self.circuit.simulate({
                        'button_pressed': buttons,
                        'clock_pulse': False,
                        'store_sequence': False
                    })
                    
                    console.clear()
                    console.print(self.render())
                    
                    if self.last_action_result['status'] == 'GAME_OVER':
                        self.log("Erro inesperado na demo!", "error")
                        return
                    
                    time.sleep(0.8)
            else:
                # Modo Treino: Jogador joga
                # Loop até completar o nível ou errar
                steps_completed = 0
                while steps_completed < level and not self.circuit.game_over:
                    # Espera input do usuário
                    cmd = Prompt.ask(f"\n[{CONFIG['colors']['secondary']}]Sua vez (Passo {steps_completed}/{level}) - [R,G,B,Y]:[/]")
                    cmd = cmd.upper()
                    
                    if cmd in ['R', 'G', 'B', 'Y']:
                        btn_map = {'R': 0, 'G': 1, 'B': 2, 'Y': 3}
                        idx = btn_map[cmd]
                        buttons = [0, 0, 0, 0]
                        buttons[idx] = 1
                        
                        self.last_action_result = self.circuit.simulate({
                            'button_pressed': buttons,
                            'clock_pulse': False,
                            'store_sequence': False
                        })
                        
                        console.clear()
                        console.print(self.render())
                        
                        if self.last_action_result['status'] == 'GAME_OVER':
                            self.log("❌ GAME OVER!", "error")
                            time.sleep(2)
                            return
                        elif self.last_action_result['status'] == 'CORRECT' or self.last_action_result['status'] == 'LEVEL_UP':
                            self.log("✓ Correto!", "success")
                            steps_completed += 1
                    elif cmd == 'Q':
                        return
                    else:
                        self.log("Tecla inválida. Use R, G, B, Y.", "error")

            self.log("Nível concluído!", "success")
            console.clear()
            console.print(self.render())
            time.sleep(1)
            
        self.log("Demonstração concluída!", "highlight")
        console.clear()
        console.print(self.render())
        time.sleep(2)

    def get_logs_panel(self) -> Panel:
        """Gera o painel de logs."""
        log_text = "\n".join(self.logs)
        return Panel(log_text, title="[bold]Logs do Sistema[/]", border_style="dim white", height=10)

    def render(self) -> Layout:
        """Monta o layout completo."""
        layout = Layout()
        
        # Estrutura Principal
        layout.split_column(
            # Layout(name="header", size=3), # Removido conforme solicitado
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
        # layout["header"].update(self.get_header())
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
                self.log("Nova sequência gerada e armazenada.", "success")
                
            elif choice == '2':
                self.circuit.pointer += 1
                self.last_action_result = self.circuit.simulate({})
                if self.circuit.pointer >= self.circuit.level:
                    self.log("Sequência exibida. Aguardando jogador.", "warning")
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
                    self.log("❌ GAME OVER! Reiniciando...", "error")
                    time.sleep(1)
                    self.circuit.reset()
                elif status == 'LEVEL_UP':
                    self.log(f"🎉 NÍVEL {self.circuit.level} ALCANÇADO!", "success")
                elif status == 'CORRECT':
                    self.log("✓ Resposta correta!", "success")
                    
            elif choice == '0':
                self.circuit.reset()
                self.last_action_result = {}
                self.log("Circuito resetado.", "warning")
                
            elif choice == 'A':
                self.auto_run()
                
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
        with Live(self.render(), refresh_per_second=CONFIG['ui']['refresh_rate'], screen=True) as live:
            while self.running:
                live.update(self.render())
                # Simula um input não bloqueante (na verdade bloqueia, mas redesenha antes)
                # Para uma TUI real "non-blocking", precisaríamos de threads ou biblioteca específica.
                # Aqui usamos o padrão de redesenhar -> pedir input -> processar -> repetir
                
                # Hack para input dentro do Live: Parar live temporariamente ou usar console.input
                # O Live do Rich sobrescreve a tela. Input padrão pode quebrar.
                # Vamos usar um prompt simples abaixo do layout.
                
                try:
                    # Pausa o Live para input limpo
                    live.stop()
                    console.clear()
                    console.print(self.render()) # Imprime estático uma vez
                    
                    cmd = Prompt.ask(f"\n[{CONFIG['colors']['secondary']}]Comando[/]")
                    self.process_input(cmd)
                    
                    # Retoma o Live
                    live.start()
                except KeyboardInterrupt:
                    self.running = False


def main():
    tui = GeniusTUI()
    tui.run()
    console.print("[bold green]Sistema encerrado com sucesso.[/]")

if __name__ == "__main__":
    main()

