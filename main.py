"""
Sistema de Simulação do Circuito Digital Genius
Ponto de entrada principal do projeto
"""

from truth_tables import generate_all_tables
from circuit import demonstrate_circuit, Circuit
import sys


def print_banner():
    """Exibe o banner do sistema."""
    banner = """
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║        🎮  SIMULADOR DO CIRCUITO DIGITAL GENIUS  🎮          ║
║                                                              ║
║          Projeto de Eletrônica Digital - UEMA 2025          ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)


def print_menu():
    """Exibe o menu de opções."""
    menu = """
┌──────────────────────────────────────────────────────────────┐
│                      MENU PRINCIPAL                          │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  1. Gerar todas as tabelas-verdade (CSV)                    │
│  2. Demonstrar funcionamento do circuito                    │
│  3. Simulação interativa                                    │
│  4. Ver documentação (README)                               │
│  5. Sair                                                    │
│                                                              │
└──────────────────────────────────────────────────────────────┘
    """
    print(menu)


def interactive_simulation():
    """Permite simulação interativa do circuito."""
    print("\n" + "="*60)
    print("SIMULAÇÃO INTERATIVA DO CIRCUITO GENIUS")
    print("="*60 + "\n")
    
    circuit = Circuit()
    print("✓ Circuito inicializado\n")
    
    while not circuit.game_over:
        print(circuit.get_state_summary())
        print("\nAções disponíveis:")
        print("  [1] Gerar e armazenar nova cor na sequência")
        print("  [2] Avançar ponteiro (simular exibição)")
        print("  [3] Pressionar botão VERMELHO")
        print("  [4] Pressionar botão VERDE")
        print("  [5] Pressionar botão AZUL")
        print("  [6] Pressionar botão AMARELO")
        print("  [7] Ver estado atual detalhado")
        print("  [0] Voltar ao menu\n")
        
        choice = input("Escolha uma ação: ").strip()
        
        if choice == '1':
            result = circuit.simulate({
                'button_pressed': [0, 0, 0, 0],
                'clock_pulse': True,
                'store_sequence': True
            })
            print(f"\n✓ Cor gerada e armazenada: {result['led_color']}")
            print(f"  Código binário: {result['memory_value']}")
            
        elif choice == '2':
            circuit.pointer += 1
            if circuit.pointer >= circuit.level:
                print(f"\n✓ Sequência completa exibida! Aguardando resposta do jogador.")
            else:
                print(f"\n✓ Ponteiro avançado para posição {circuit.pointer}")
                
        elif choice in ['3', '4', '5', '6']:
            button_index = int(choice) - 3
            buttons = [0, 0, 0, 0]
            buttons[button_index] = 1
            
            colors = ['VERMELHO', 'VERDE', 'AZUL', 'AMARELO']
            print(f"\n→ Pressionando botão {colors[button_index]}...")
            
            result = circuit.simulate({
                'button_pressed': buttons,
                'clock_pulse': False,
                'store_sequence': False
            })
            
            print(f"  LED aceso: {result['led_color']}")
            print(f"  Status: {result['status']}")
            
            if result['status'] == 'GAME_OVER':
                print("\n❌ GAME OVER! O jogo será reiniciado.")
                circuit.reset()
            elif result['status'] == 'CORRECT':
                print("\n✓ ACERTO! Continue jogando.")
            elif result['status'] == 'LEVEL_UP':
                print(f"\n🎉 PARABÉNS! Avançou para o nível {circuit.level}!")
                
        elif choice == '7':
            result = circuit.simulate({
                'button_pressed': [0, 0, 0, 0],
                'clock_pulse': False,
                'store_sequence': False
            })
            print("\n" + "="*60)
            print("ESTADO DETALHADO DO CIRCUITO")
            print("="*60)
            for key, value in result.items():
                print(f"  {key:20} = {value}")
            print("="*60)
            
        elif choice == '0':
            break
        else:
            print("\n❌ Opção inválida!")
        
        input("\nPressione ENTER para continuar...")
        print("\n" * 2)
    
    print("\n✓ Simulação interativa encerrada.")


def show_documentation():
    """Exibe informações sobre a documentação."""
    print("\n" + "="*60)
    print("DOCUMENTAÇÃO DO PROJETO")
    print("="*60 + "\n")
    print("📄 Documentação completa disponível em: DOCUMENTATION.md")
    print("\nConteúdo:")
    print("  • Visão geral do circuito")
    print("  • Descrição de cada componente (74HC4040, 74HC574, etc.)")
    print("  • Fluxo de sinais detalhado")
    print("  • Estados de operação")
    print("  • Análise das tabelas-verdade")
    print("  • Exemplos práticos com rastreamento de sinais")
    print("\n📊 Relatório técnico disponível em: relatorio.md")
    print("="*60 + "\n")


def main():
    """Função principal do programa."""
    print_banner()
    
    while True:
        print_menu()
        choice = input("Escolha uma opção: ").strip()
        
        if choice == '1':
            print("\n→ Gerando tabelas-verdade...")
            generate_all_tables()
            input("\nPressione ENTER para continuar...")
            
        elif choice == '2':
            demonstrate_circuit()
            input("\nPressione ENTER para continuar...")
            
        elif choice == '3':
            interactive_simulation()
            
        elif choice == '4':
            show_documentation()
            input("Pressione ENTER para continuar...")
            
        elif choice == '5':
            print("\n✓ Encerrando o sistema. Até logo!")
            sys.exit(0)
            
        else:
            print("\n❌ Opção inválida! Tente novamente.")
            input("Pressione ENTER para continuar...")
        
        print("\n" * 2)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n✓ Programa interrompido pelo usuário. Até logo!")
        sys.exit(0)
