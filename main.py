"""
Sistema de Simulação do Circuito Digital Genius
Ponto de entrada principal do projeto
"""

from rich.console import Console
from tui.app import GeniusTUI

def main():
    console = Console()
    try:
        tui = GeniusTUI()
        tui.run()
        console.print("[bold green]Sistema encerrado com sucesso.[/]")
    except Exception as e:
        console.print(f"[bold red]Erro fatal:[/bold red] {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
