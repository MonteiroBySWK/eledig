
from circuit import Circuit
import time

def test_auto_run():
    circuit = Circuit()
    circuit.reset()
    
    print("Generating sequence...")
    res = circuit.simulate({
        'button_pressed': [0, 0, 0, 0],
        'clock_pulse': True,
        'store_sequence': True
    })
    print(f"Memory: {bin(res['memory_value'])}")
    
    while circuit.level <= 3 and not circuit.game_over:
        level = circuit.level
        print(f"--- LEVEL {level} ---")
        
        # Display Phase
        circuit.pointer = 0
        for i in range(level + 1):
            res = circuit.simulate({})
            print(f"Display Step {i}: {res['led_color']}")
            circuit.pointer += 1
            
        # Response Phase
        circuit.pointer = 0
        mem_val = circuit.get_memory_value()
        mem_bin = f"{mem_val:08b}"
        color_map = {'00': 0, '01': 1, '10': 2, '11': 3}
        
        for i in range(level + 1):
            bit_pair = mem_bin[7-(i*2+1)] + mem_bin[7-(i*2)]
            btn_idx = color_map.get(bit_pair, 0)
            
            buttons = [0, 0, 0, 0]
            buttons[btn_idx] = 1
            
            print(f"Pressing button {btn_idx} for pair {bit_pair}")
            res = circuit.simulate({
                'button_pressed': buttons,
                'clock_pulse': False,
                'store_sequence': False
            })
            
            print(f"Result: {res['status']}")
            if res['status'] == 'GAME_OVER':
                print("GAME OVER TRIGGERED!")
                return
        
        if circuit.level == level:
             print("ERROR: Level did not increase!")
             return

    print("Test Completed Successfully")

if __name__ == "__main__":
    test_auto_run()
