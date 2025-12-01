from rich.panel import Panel

def render_logs_panel(logs: list) -> Panel:
    """Gera o painel de logs."""
    log_text = "\n".join(logs[-8:])  # Apenas últimos 8 logs
    return Panel(log_text, title="[bold]Logs do Sistema[/]", border_style="dim white")
