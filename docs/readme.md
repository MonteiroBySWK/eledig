# 🎮 Circuito Digital Genius - Simulador Python

## 📌 Descrição do Projeto

Este projeto implementa uma **simulação completa em Python** do circuito digital do Jogo da Memória "Genius", desenvolvido como projeto acadêmico da disciplina de Eletrônica Digital (UEMA - 2025).

O sistema recria fielmente o comportamento de um circuito eletrônico **sem microcontroladores**, utilizando apenas componentes lógicos discretos da família 74HC/CD4000.

---

## 🎯 Objetivos

1. **Modelar componentes digitais**: Implementar classes Python que simulam CIs reais (74HC4040, 74HC574, 74HC153, etc.)
2. **Gerar tabelas-verdade**: Criar tabelas detalhadas em CSV para análise lógica
3. **Validar o circuito**: Testar o funcionamento antes da implementação física
4. **Documentar fluxos**: Rastrear sinais através de múltiplos estágios lógicos

---

## 📂 Estrutura do Projeto

```
ele-dig/
├── components/
│   ├── __init__.py
│   └── logic_gates.py      # Classes dos componentes lógicos
├── output/                  # Tabelas-verdade em CSV
│   ├── table_*.csv         # Tabelas de componentes individuais
│   └── flow_*.csv          # Tabelas de fluxos lógicos
├── circuit.py              # Implementação do circuito completo
├── truth_tables.py         # Gerador de tabelas-verdade
├── main.py                 # Interface principal do sistema
├── DOCUMENTATION.md        # Documentação técnica detalhada
├── relatorio.md            # Relatório acadêmico do projeto
└── README.md               # Este arquivo
```

---

## 🚀 Como Executar

### Requisitos

- Python 3.12 ou superior
- Nenhuma biblioteca externa necessária (usa apenas biblioteca padrão)

### Execução Rápida

```bash
# Executar interface principal
python main.py

# Gerar apenas tabelas-verdade
python truth_tables.py

# Demonstração do circuito
python circuit.py
```

### Menu Interativo

Ao executar `python main.py`, você terá acesso a:

1. **Gerar todas as tabelas-verdade** - Cria 11 arquivos CSV em `output/`
2. **Demonstrar funcionamento** - Executa 3 cenários de teste
3. **Simulação interativa** - Permite controlar o circuito manualmente
4. **Ver documentação** - Informações sobre os arquivos técnicos
5. **Sair** - Encerra o programa

---

## 📊 Tabelas-Verdade Geradas

### Componentes Básicos

| Arquivo | Descrição | Linhas |
|---------|-----------|--------|
| `table_AND_GATE.csv` | Porta lógica AND | 4 |
| `table_OR_GATE.csv` | Porta lógica OR | 4 |
| `table_NOT_GATE.csv` | Porta lógica NOT | 2 |
| `table_XOR_GATE.csv` | Porta lógica XOR | 4 |

### Componentes Principais

| Arquivo | Descrição | Linhas |
|---------|-----------|--------|
| `table_MULTIPLEXER_4_TO_1.csv` | Multiplexador DUAL 74HC153 (2 MUX x 4 entradas cada) | 1024 |
| `table_DECODER_2_TO_4.csv` | Decodificador 74HC139 (com cores) | 4 |
| `table_COMPARATOR_4BIT.csv` | Comparador 74HC85 | 16 |
| `table_DIODE_ENCODER.csv` | Codificador de botões | 5 |
| `table_ERROR_DETECTOR.csv` | Detector de erro (XOR) | 16 |

### Fluxos Lógicos

| Arquivo | Descrição | Variáveis |
|---------|-----------|-----------|
| `flow_MEMORY_SELECTION.csv` | Ponteiro → Seleção de Endereço → Leitura da Memória | 4 entradas + 4 saídas |
| `flow_COMPLETE_GAME.csv` | Fluxo completo do jogo | 8 entradas + 8 saídas |

**Exemplo de linha do `flow_MEMORY_SELECTION.csv`:**
```csv
Click_Jogador,Ponteiro_Bit0,Ponteiro_Bit1,Nivel_Bit0,Nivel_Bit1,Ponteiro,Nivel,Modo_Exibicao,Modo_Resposta,MUX_Select,Fonte_Dados
0,0,1,0,1,2,2,0,1,1,JOGADOR
```
→ **Interpretação**: Ponteiro (2) = Nível (2) → Sistema mudou para **Modo Resposta** → MUX seleciona fonte **JOGADOR**

---

## 🧩 Componentes Implementados

### Classe: `Counter` (74HC4040)
- **Função**: Gerador de números pseudo-aleatórios e endereços
- **Método principal**: `calculate_output([clock_count])`
- **Saída**: Valor binário de 4 bits (0-15)

### Classe: `FlipFlopD` (74HC574)
- **Função**: Memória da sequência correta
- **Método principal**: `calculate_output([data, clock_edge])`
- **Saída**: Valor armazenado (persiste até novo clock)

### Classe: `Multiplexer` (74HC153)
- **Função**: Multiplexador DUAL - seleciona entre memória ou entrada do jogador
- **Estrutura**: 2 multiplexadores independentes no mesmo CI (MUX1 e MUX2)
- **Método principal**: `calculate_output([C0, C1, C2, C3, S0, S1])`
- **Saída**: Entrada selecionada baseada em S1S0
- **Nota**: Método reutilizável para ambos multiplexadores (1Y e 2Y)

### Classe: `Decoder` (74HC139)
- **Função**: Converte código binário em cor (LED)
- **Método principal**: `calculate_output([A, B])`
- **Saída**: Tupla (Y0, Y1, Y2, Y3) - Active Low
- **Método extra**: `get_active_led([A, B])` → retorna nome da cor

### Classe: `Comparator` (74HC85)
- **Função**: Compara Ponteiro com Nível
- **Método principal**: `calculate_output([A3, A2, A1, A0, B3, B2, B1, B0])`
- **Saída**: Dict `{'A>B': x, 'A=B': x, 'A<B': x}`

### Classe: `DiodeEncoder`
- **Função**: Converte botão pressionado em código binário
- **Método principal**: `calculate_output([BTN0, BTN1, BTN2, BTN3])`
- **Saída**: Tupla (BIT0, BIT1)

### Classe: `ErrorDetector` (74HC86 + OR)
- **Função**: Valida se jogador acertou a cor
- **Método principal**: `calculate_output([MEM_BIT0, MEM_BIT1, BTN_BIT0, BTN_BIT1])`
- **Saída**: 1 = ERRO (Game Over), 0 = ACERTO

---

## 🔄 Fluxo de Execução do Circuito

### 1️⃣ Geração de Sequência
```python
counter.calculate_output([clock_count])  # Gera valor aleatório
memory.calculate_output([data, 1])       # Armazena na borda de clock
```

### 2️⃣ Exibição da Sequência
```python
comparison = comparator.calculate_output([pointer, level])
if comparison['A<B'] == 1:  # Ponteiro < Nível
    mode = "SHOWING"
    multiplexer.select(source='MEMORY')  # Seleciona I0
    decoder.show_led(memory_value)       # Acende LED
```

### 3️⃣ Resposta do Jogador
```python
if comparison['A=B'] == 1:  # Ponteiro = Nível
    mode = "WAITING"
    multiplexer.select(source='PLAYER')  # Seleciona I1
    button_code = encoder.encode(button_pressed)
```

### 4️⃣ Validação
```python
error = error_detector.calculate_output([memory_bits, button_bits])
if error == 1:
    game_over = True
else:
    pointer += 1  # Avança na sequência
```

---

## 📖 Documentação Técnica

### Arquivo: `DOCUMENTATION.md`

Contém:
- ✅ Análise completa do circuito original (da imagem fornecida)
- ✅ Descrição funcional de cada componente (com diagramas)
- ✅ Rastreamento de sinais com exemplos práticos
- ✅ Explicação dos 4 estados de operação
- ✅ Análise das tabelas-verdade geradas
- ✅ Mapeamento entrada-saída completo

**Exemplo de seção:**
> **BLOCO 3: Controle de Fluxo**
> - Comparador 74HC85: Verifica se `Ponteiro < Nível`
> - Se verdadeiro → Sistema em modo EXIBIÇÃO
> - Multiplexador recebe sinal S1S0 = 00 → Seleciona entrada I0 (Memória)

---

## 🧪 Exemplos de Uso

### Exemplo 1: Gerar Sequência e Validar Acerto

```python
from circuit import Circuit

# Inicializa circuito
circuit = Circuit()

# Gera e armazena uma cor
result = circuit.simulate({
    'button_pressed': [0, 0, 0, 0],
    'clock_pulse': True,
    'store_sequence': True
})

print(f"Cor gerada: {result['led_color']}")  # Ex: VERDE
print(f"Código binário: {result['memory_value']}")  # Ex: (1, 0)

# Simula que jogador já viu a sequência
circuit.pointer = circuit.level

# Jogador pressiona botão VERDE (correto)
result = circuit.simulate({
    'button_pressed': [0, 1, 0, 0],  # BTN1 = Verde
    'clock_pulse': False,
    'store_sequence': False
})

print(f"Status: {result['status']}")  # CORRECT ou LEVEL_UP
```

### Exemplo 2: Analisar Tabela de Fluxo

```python
import pandas as pd

# Carrega tabela do multiplexador
df = pd.read_csv('output/flow_JOGADOR_TO_MULTIPLEXER.csv')

# Filtra linhas onde Ponteiro = Nível (mudança de modo)
critical_transitions = df[df['Ponteiro'] == df['Nivel']]

print(critical_transitions[['Ponteiro', 'Nivel', 'Modo_Exibicao', 'Modo_Resposta', 'Fonte_Dados']])
```

**Saída:**
```
   Ponteiro  Nivel  Modo_Exibicao  Modo_Resposta  Fonte_Dados
0         0      0              0              1      JOGADOR
5         2      2              0              1      JOGADOR
10        1      1              0              1      JOGADOR
```

---

## 🎯 Próximos Passos (Nota 3 - Implementação Física)

Com a validação lógica completa neste projeto, a próxima etapa envolve:

1. ✅ Aquisição dos componentes (lista em `relatorio.md`)
2. ⏳ Montagem em protoboard seguindo o esquemático validado
3. ⏳ Testes com osciloscópio para verificar tempos de propagação
4. ⏳ Ajuste de frequência de clock para operação estável
5. ⏳ Integração com alimentação e botões físicos

---

## 👥 Equipe

- Gabriel Silva Aires
- Gabriel Silva Monteiro
- João Gabriel Santos Pacheco
- Patrick Melo Albuquerque
- Sergio Murilo de Andrade Castelhano Filho
- Suami Gomes Santos

**Instituição**: Universidade Estadual do Maranhão (UEMA)  
**Curso**: Engenharia da Computação  
**Disciplina**: Eletrônica Digital  
**Ano**: 2025

---

## 📚 Referências

- FLOYD, Thomas L. **Sistemas digitais: fundamentos e aplicações**. 9. ed. Porto Alegre: Bookman, 2009.
- TOCCI, Ronald J.; WIDMER, Neal S.; MOSS, Gregory L. **Sistemas digitais: princípios e aplicações**. 11. ed. São Paulo: Pearson, 2018.
- Datasheets: 74HC4040, 74HC574, 74HC153, 74HC139, 74HC85, 74HC86

---

## 📝 Licença

Projeto acadêmico desenvolvido para fins educacionais. Código-fonte disponível para consulta e aprendizado.

---

**Última atualização**: 30 de novembro de 2025
