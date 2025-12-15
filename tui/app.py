import time
from typing import List, Tuple, Any

from rich.console import Console
from rich.layout import Layout
from rich.table import Table
from rich.align import Align
from rich import box
from rich.live import Live
from rich.panel import Panel

from circuit import Circuit
from tui.config import CONFIG
from tui.input import get_key
from tui.components.circuit import render_circuit_state
from tui.components.visual import render_visual_panel
from tui.components.controls import render_controls_panel
from tui.components.logs import render_logs_panel

class GeniusTUI:
    def __init__(self):
        self.console = Console()
        self.circuit = Circuit()
        self.running = True
        self.logs: List[str] = []
        self.last_action_result: dict = {}
        
        # Estado do Menu
        self.menu_state = "main"  # main, autorun_select, config
        self.autorun_speed = 0.8
        self.show_full_state = True
        
        self.main_menu_options = [
            ("Iniciar Auto Run (Demo/Treino)", "A"),
            ("Resetar Circuito", "0"),
            ("Configurações", "C"),
            ("Sair", "Q")
        ]
        
        self.autorun_menu_options = [
            ("Modo Demonstração (PC joga)", "DEMO"),
            ("Modo Treino (Você joga)", "TREINO"),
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
        
        # Determina opções atuais para o painel de controle
        if self.menu_state == "main":
            options = self.main_menu_options
        elif self.menu_state == "autorun_select":
            options = self.autorun_menu_options
        else: # config
            options = self.config_menu_options

        # Preenche os slots usando os componentes
        layout["left"].update(render_circuit_state(self.circuit, self.last_action_result, self.show_full_state))
        layout["center"].update(render_visual_panel(self.circuit, self.last_action_result))
        layout["right"].update(render_controls_panel(self.menu_state, options, self.selected_option))
        layout["footer"].update(render_logs_panel(self.logs))
        
        return layout

    def start_auto_run(self, is_demo: bool, live: Live):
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
        live.update(self.render(), refresh=True)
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
            live.update(self.render(), refresh=True)
            time.sleep(0.5 * self.autorun_speed)

            for i in range(level + 1):
                # Atualiza estado no ponteiro atual
                self.last_action_result = self.circuit.simulate({})
                led = self.last_action_result.get('led_color', 'OFF')
                self.log(f"Passo {i+1}/{level + 1}: {led}")
                
                # Renderiza para mostrar o LED aceso
                live.update(self.render(), refresh=True)
                time.sleep(0.8 * self.autorun_speed)
                
                # Avança ponteiro manualmente (sem pressionar botão)
                self.circuit.pointer += 1
                
                # Apaga LED após avanço
                self.last_action_result = self.circuit.simulate({})
                self.last_action_result['led_color'] = 'OFF'
                live.update(self.render(), refresh=True)
                time.sleep(0.3 * self.autorun_speed)
            
            # Reset ponteiro para fase de resposta
            self.circuit.pointer = 0
            self.circuit.mode = "WAITING"
            self.last_action_result = self.circuit.simulate({})
            self.log("Vez do Jogador...", "warning")
            live.update(self.render(), refresh=True)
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
                    
                    live.update(self.render(), refresh=True)
                    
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
                        live.update(self.render(), refresh=True)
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
                    
                    # Renderiza layout + menu sobreposto (ou apenas layout com menu no log/painel)
                    # Como render() retorna um layout, podemos injetar o menu ou imprimir depois.
                    # Mas live.update substitui a tela.
                    # Vamos adicionar o menu ao layout temporariamente ou imprimir abaixo?
                    # Live update substitui tudo.
                    # O ideal é modificar o render() para aceitar um overlay ou imprimir o menu como parte do layout.
                    # Mas para simplificar, vamos imprimir o layout normal e assumir que o usuário vê as instruções no log,
                    # ou melhor, vamos criar um layout temporário com o menu.
                    
                    # Hack rápido: Adicionar o menu ao painel de logs ou criar um painel extra.
                    # Vamos usar o console.print(Align...) não funciona bem dentro do live update.
                    # Vamos modificar o render para mostrar o menu se estivermos nesse estado?
                    # Não, start_auto_run é um loop bloqueante.
                    
                    # Vamos criar um layout customizado aqui.
                    base_layout = self.render()
                    # Substitui o painel de controles pelo menu de seleção de cores
                    menu_panel = Panel(menu_table, title="[bold]Sua Vez[/]", border_style="green")
                    base_layout["right"].update(menu_panel)
                    
                    live.update(base_layout, refresh=True)
                    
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
                        
                        live.update(self.render(), refresh=True)
                        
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

    def process_input(self, choice: str, live: Live):
        """Processa a escolha do menu."""
        if self.menu_state == "main":
            if choice == '0':
                self.circuit.reset()
                self.last_action_result = {}
                self.log("Circuito reiniciado.", "warning")
            elif choice == 'A':
                self.menu_state = "autorun_select"
                self.selected_option = 0
                self.log("Selecione o modo Auto Run...", "info")
            elif choice == 'C':
                self.menu_state = "config"
                self.selected_option = 0
                self.log("Configurações...", "info")
            elif choice == 'Q':
                self.running = False
                
        elif self.menu_state == "autorun_select":
            if choice == 'DEMO':
                self.menu_state = "main"
                self.selected_option = 0
                self.start_auto_run(True)
            elif choice == 'TREINO':
                self.menu_state = "main"
                self.selected_option = 0
                self.start_auto_run(False)
            elif choice == 'BACK':
                self.menu_state = "main"
                self.selected_option = 0
                
        elif self.menu_state == "config":
            if choice == 'SPEED':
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

    def run(self):
        """Loop principal da aplicação."""
        with Live(self.render(), console=self.console, refresh_per_second=CONFIG['ui']['refresh_rate'], screen=True, auto_refresh=False) as live:
            while self.running:
                live.update(self.render(), refresh=True)
                
                # Determina opções atuais
                if self.menu_state == "main":
                    current_options = self.main_menu_options
                elif self.menu_state == "autorun_select":
                    current_options = self.autorun_menu_options
                else: # config
                    current_options = self.config_menu_options
                
                try:
                    key = get_key()
                    
                    if key == '\x1b[A': # UP
                        self.selected_option = (self.selected_option - 1) % len(current_options)
                    elif key == '\x1b[B': # DOWN
                        self.selected_option = (self.selected_option + 1) % len(current_options)
                    elif key in ['\r', '\n']: # ENTER
                        _, code = current_options[self.selected_option]
                        self.process_input(code, live)
                    elif key.upper() == 'Q':
                        self.running = False
                        
                except KeyboardInterrupt:
                    self.running = False
