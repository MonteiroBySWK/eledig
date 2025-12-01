#!/bin/bash

# Script de verificação das tabelas CSV - Versão melhorada
# Uso: ./verificar.sh

echo "╔══════════════════════════════════════════════════════════════════════╗"
echo "║                    VERIFICAÇÃO DAS TABELAS CSV                       ║"
echo "╚══════════════════════════════════════════════════════════════════════╝"
echo ""

# Cores
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 1. Contagem de arquivos
echo "📊 Total de CSVs: $(find output -name '*.csv' | wc -l)"
echo ""

# 2. Headers detalhados
echo "═══════════════════════════════════════════════════════════════════════"
echo "📋 TABELAS DE COMPONENTES (podem ter Q0, BIT_0 soltos)"
echo "═══════════════════════════════════════════════════════════════════════"
for file in output/components/*.csv output/components/basic/*.csv; do
    [ -f "$file" ] || continue
    printf "${BLUE}%-40s${NC}\n" "$(basename $file):"
    head -1 "$file"
    echo ""
done

echo "═══════════════════════════════════════════════════════════════════════"
echo " TABELAS DE FLUXO (devem ter contexto: Memoria_Q0, Jogador_BIT0)"
echo "═══════════════════════════════════════════════════════════════════════"
for file in output/flows/*.csv; do
    [ -f "$file" ] || continue
    printf "${YELLOW}%-40s${NC}\n" "$(basename $file):"
    head -1 "$file"
    echo ""
done

# 3. Verificação de padrões problemáticos
echo "═══════════════════════════════════════════════════════════════════════"
echo "🔍 VERIFICAÇÃO DE PADRÕES"
echo "═══════════════════════════════════════════════════════════════════════"

# Verifica bits sem contexto em fluxos
echo "❌ Bits sem contexto em FLUXOS (deve estar vazio):"
PROBLEMAS_Q=$(grep -h "^[^,]*,Q0," output/flows/*.csv 2>/dev/null | grep -v "Memoria_Q0\|Ponteiro_Q0\|Nivel_Q0" | head -3)
PROBLEMAS_BIT=$(grep -h ",BIT_0," output/flows/*.csv 2>/dev/null | grep -v "Jogador_BIT0" | head -3)

if [ -z "$PROBLEMAS_Q" ] && [ -z "$PROBLEMAS_BIT" ]; then
    echo -e "  ${GREEN}✓ Nenhum problema encontrado!${NC}"
else
    [ ! -z "$PROBLEMAS_Q" ] && echo -e "  ${RED}Q0/Q1 sem contexto:${NC}" && echo "$PROBLEMAS_Q"
    [ ! -z "$PROBLEMAS_BIT" ] && echo -e "  ${RED}BIT_0/BIT_1 sem contexto:${NC}" && echo "$PROBLEMAS_BIT"
fi
echo ""

# Verifica uso de _Bit ao invés de _Q
echo "❌ Uso incorreto de '_Bit' (deve usar '_Q'):"
PROBLEMAS_BIT_NOME=$(grep -h "Ponteiro_Bit\|Nivel_Bit" output/**/*.csv 2>/dev/null | head -3)
if [ -z "$PROBLEMAS_BIT_NOME" ]; then
    echo -e "  ${GREEN}✓ Nenhum problema encontrado!${NC}"
else
    echo "$PROBLEMAS_BIT_NOME"
fi
echo ""

# 4. Verificar range de Ponteiro e Nível
echo "═══════════════════════════════════════════════════════════════════════"
echo "🎯 VERIFICAÇÃO DE VALORES (Ponteiro/Nível: 0-3)"
echo "═══════════════════════════════════════════════════════════════════════"

echo "table_POINTER_LEVEL_COMPARATOR.csv:"
echo "  - Linhas: $(tail -n +2 output/components/table_POINTER_LEVEL_COMPARATOR.csv | wc -l) (esperado: 16)"
echo "  - Ponteiro: $(tail -n +2 output/components/table_POINTER_LEVEL_COMPARATOR.csv | cut -d',' -f1 | sort -nu | tr '\n' ' ')"
echo "  - Nivel: $(tail -n +2 output/components/table_POINTER_LEVEL_COMPARATOR.csv | cut -d',' -f2 | sort -nu | tr '\n' ' ')"
echo ""

echo "flow_COMPLETE_GAME.csv:"
PONT_COL=$(head -1 output/flows/flow_COMPLETE_GAME.csv | tr ',' '\n' | grep -n "^B_Ponteiro$" | cut -d: -f1)
NIV_COL=$(head -1 output/flows/flow_COMPLETE_GAME.csv | tr ',' '\n' | grep -n "^B_Nivel$" | cut -d: -f1)
echo "  - Linhas: $(tail -n +2 output/flows/flow_COMPLETE_GAME.csv | wc -l) (esperado: 256)"
echo "  - Ponteiro: $(tail -n +2 output/flows/flow_COMPLETE_GAME.csv | cut -d',' -f${PONT_COL} | sort -nu | tr '\n' ' ')"
echo "  - Nivel: $(tail -n +2 output/flows/flow_COMPLETE_GAME.csv | cut -d',' -f${NIV_COL} | sort -nu | tr '\n' ' ')"
echo ""

# 5. Termos em português
echo "═══════════════════════════════════════════════════════════════════════"
echo "✅ TERMOS EM PORTUGUÊS"
echo "═══════════════════════════════════════════════════════════════════════"
echo "Modos: $(tail -n +2 output/components/table_POINTER_LEVEL_COMPARATOR.csv | cut -d',' -f6 | sort -u | tr '\n' ' ')"
# echo "Fontes: $(tail -n +2 output/components/table_POINTER_LEVEL_COMPARATOR.csv | cut -d',' -f8 | sort -u | tr '\n' ' ')"
echo "Cores: $(tail -n +2 output/components/table_DIODE_ENCODER.csv | cut -d',' -f7 | sort -u | tr '\n' ' ')"
echo ""

# 6. Verificar nomenclatura antiga
echo "═══════════════════════════════════════════════════════════════════════"
echo "🔍 TERMOS ANTIGOS (deve estar vazio)"
echo "═══════════════════════════════════════════════════════════════════════"
TERMOS_ANTIGOS=$(grep -h "SW0\|SW1\|ERROR\|SHOWING\|WAITING\|GAME_OVER\|MUX_Select\|Selecao_MUX" output/*.csv 2>/dev/null | head -3)
if [ -z "$TERMOS_ANTIGOS" ]; then
    echo -e "${GREEN}✓ Nenhum termo antigo encontrado!${NC}"
else
    echo -e "${RED}Encontrados:${NC}"
    echo "$TERMOS_ANTIGOS"
fi

echo ""
echo "╚══════════════════════════════════════════════════════════════════════╝"
