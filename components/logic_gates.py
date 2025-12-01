"""
Implementação de componentes lógicos digitais para o circuito Genius.
Cada classe representa um componente específico do circuito.
"""

from typing import List


class AND:
    """Porta lógica AND de 2 entradas."""
    
    def __init__(self, name: str = "AND"):
        self.name = name
    
    def calculate_output(self, inputs: List[int]) -> int:
        """
        Calcula a saída da porta AND.
        
        Args:
            inputs: Lista com 2 valores binários [A, B]
            
        Returns:
            1 se ambas entradas são 1, caso contrário 0
        """
        if len(inputs) != 2:
            raise ValueError(f"{self.name}: AND gate requires exactly 2 inputs")
        return 1 if (inputs[0] == 1 and inputs[1] == 1) else 0


class OR:
    """Porta lógica OR de 2 entradas."""
    
    def __init__(self, name: str = "OR"):
        self.name = name
    
    def calculate_output(self, inputs: List[int]) -> int:
        """
        Calcula a saída da porta OR.
        
        Args:
            inputs: Lista com 2 valores binários [A, B]
            
        Returns:
            1 se pelo menos uma entrada é 1, caso contrário 0
        """
        if len(inputs) != 2:
            raise ValueError(f"{self.name}: OR gate requires exactly 2 inputs")
        return 1 if (inputs[0] == 1 or inputs[1] == 1) else 0


class NOT:
    """Porta lógica NOT (inversor)."""
    
    def __init__(self, name: str = "NOT"):
        self.name = name
    
    def calculate_output(self, inputs: List[int]) -> int:
        """
        Calcula a saída da porta NOT.
        
        Args:
            inputs: Lista com 1 valor binário [A]
            
        Returns:
            Valor invertido da entrada
        """
        if len(inputs) != 1:
            raise ValueError(f"{self.name}: NOT gate requires exactly 1 input")
        return 1 if inputs[0] == 0 else 0


class XOR:
    """Porta lógica XOR (Exclusive OR) de 2 entradas."""
    
    def __init__(self, name: str = "XOR"):
        self.name = name
    
    def calculate_output(self, inputs: List[int]) -> int:
        """
        Calcula a saída da porta XOR.
        
        Args:
            inputs: Lista com 2 valores binários [A, B]
            
        Returns:
            1 se as entradas são diferentes, 0 se iguais
        """
        if len(inputs) != 2:
            raise ValueError(f"{self.name}: XOR gate requires exactly 2 inputs")
        return 1 if (inputs[0] != inputs[1]) else 0

