"""
Quick test of the educational gaming algorithms project
"""

import sys
import os
sys.path.append(os.path.dirname(__file__))

print("🎓 Educational Gaming Algorithms - Quick Test")
print("=" * 50)

try:
    # Test RNG
    from src.core.rng import CryptographicRNG
    rng = CryptographicRNG()
    result = rng.generate_secure_random()
    print(f"✅ RNG Test: Generated {result.value:.6f}")
    
    # Test probability calculator
    from src.core.mathematics import ProbabilityCalculator
    calc = ProbabilityCalculator()
    dice_prob = calc.calculate_basic_probability(1, 6)
    print(f"✅ Math Test: P(rolling 6) = {dice_prob.probability:.4f}")
    
    # Test slot machine
    from src.games.implementations import SlotMachine
    slot = SlotMachine()
    spin = slot.spin(bet_amount=1.0)
    symbols = ' '.join(spin.result_data['symbols'])
    print(f"✅ Game Test: Slot spin = [{symbols}] → ${spin.payout:.2f}")
    
    print("\n🎉 All tests passed! Project is working correctly.")
    print("\nTo run the full demo: python main.py")
    
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Make sure all modules are in place.")
except Exception as e:
    print(f"❌ Error: {e}")
    print("Check the code for any issues.")

print("\n⚠️ Remember: This is for EDUCATIONAL PURPOSES ONLY!")
