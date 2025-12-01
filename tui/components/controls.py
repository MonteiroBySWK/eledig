from rich.panel import Panel
from rich.table import Table
from rich import box

def render_controls_panel(menu_state: str, options: list, selected_option: int) -> Panel:
    """Gera o painel de menu interativo."""
    table = Table(box=box.SIMPLE, expand=True, show_header=False, padding=(0,1))
    table.add_column("Opção", no_wrap=True)
    
    if menu_state == "main":
        title = "[bold]Menu Principal[/]"
    elif menu_state == "autorun_select":
        title = "[bold]Modo Auto Run[/]"
    else: # config
        title = "[bold]Configurações[/]"
    
    for i, (label, _) in enumerate(options):
        if i == selected_option:
            style = "bold black on cyan"
            prefix = "➤ "
        else:
            style = "dim white"
            prefix = "  "
        table.add_row(f"[{style}]{prefix}{label}[/]")
        
    return Panel(table, title=title, border_style="white")
