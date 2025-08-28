"""
Educational Gaming Algorithms - RNG Demonstration

This script demonstrates various Random Number Generation techniques
used in gaming systems for educational purposes.

⚠️ FOR EDUCATIONAL USE ONLY ⚠️

Run this script to see:
- Cryptographic RNG vs standard RNG
- Provably fair algorithms
- Statistical analysis of randomness
- Distribution testing
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from src.core.rng import (
    CryptographicRNG, ProvablyFairRNG, RNGAnalyzer, 
    RNGType, educational_demo as rng_demo
)
import matplotlib.pyplot as plt
import numpy as np


def compare_rng_methods():
    """Compare different RNG methods visually"""
    print("🔄 Comparing RNG Methods")
    print("=" * 40)
    
    # Generate samples from different RNGs
    crypto_rng = CryptographicRNG()
    fair_rng = ProvablyFairRNG()
    
    # Standard Python random for comparison
    import random
    random.seed(42)
    
    sample_size = 1000
    
    # Generate samples
    crypto_samples = [crypto_rng.generate_secure_random().value for _ in range(sample_size)]
    
    fair_samples = []
    for i in range(sample_size):
        result = fair_rng.generate_provably_fair_result("demo_seed", i)
        fair_samples.append(result.value)
    
    standard_samples = [random.random() for _ in range(sample_size)]
    
    # Analyze each method
    analyzer = RNGAnalyzer()
    
    print("\n📊 Statistical Analysis:")
    
    for name, samples in [
        ("Cryptographic", crypto_samples),
        ("Provably Fair", fair_samples),
        ("Standard Python", standard_samples)
    ]:
        analysis = analyzer.analyze_distribution(samples)
        correlation = analyzer.test_independence(samples)
        
        print(f"\n{name} RNG:")
        print(f"   Mean: {analysis['mean']:.4f} (Expected: 0.5000)")
        print(f"   Variance: {analysis['variance']:.4f} (Expected: 0.0833)")
        print(f"   Chi-square: {analysis['chi_square']:.2f}")
        print(f"   Uniformity score: {analysis['uniformity_score']:.3f}")
        print(f"   Independence (correlation): {correlation:.4f}")
        print(f"   Basic test: {'✓ Pass' if analysis['passes_basic_test'] else '✗ Fail'}")
    
    # Create visualization
    fig, axes = plt.subplots(2, 3, figsize=(15, 10))
    fig.suptitle('RNG Comparison: Distribution and Uniformity Analysis', fontsize=16)
    
    samples_list = [crypto_samples, fair_samples, standard_samples]
    names = ["Cryptographic", "Provably Fair", "Standard Python"]
    
    for i, (samples, name) in enumerate(zip(samples_list, names)):
        # Histogram
        axes[0, i].hist(samples, bins=20, alpha=0.7, density=True, edgecolor='black')
        axes[0, i].axhline(y=1.0, color='red', linestyle='--', label='Expected (uniform)')
        axes[0, i].set_title(f'{name} Distribution')
        axes[0, i].set_xlabel('Value')
        axes[0, i].set_ylabel('Density')
        axes[0, i].legend()
        axes[0, i].grid(True, alpha=0.3)
        
        # Scatter plot (randomness visualization)
        x_vals = samples[:-1]
        y_vals = samples[1:]
        axes[1, i].scatter(x_vals, y_vals, alpha=0.6, s=1)
        axes[1, i].set_title(f'{name} Sequence Plot')
        axes[1, i].set_xlabel('Value at position n')
        axes[1, i].set_ylabel('Value at position n+1')
        axes[1, i].grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('rng_comparison.png', dpi=300, bbox_inches='tight')
    print(f"\n📈 Visualization saved as 'rng_comparison.png'")
    plt.show()


def demonstrate_provably_fair():
    """Demonstrate provably fair algorithm in detail"""
    print("\n🔍 Provably Fair Algorithm Demonstration")
    print("=" * 50)
    
    # Create provably fair RNG
    fair_rng = ProvablyFairRNG()
    
    print("Step 1: Server generates secret seed and reveals hash")
    server_hash = fair_rng.get_server_seed_hash()
    print(f"   Server seed hash: {server_hash}")
    
    print("\nStep 2: Player provides client seed")
    client_seed = "player_chosen_seed_12345"
    print(f"   Client seed: {client_seed}")
    
    print("\nStep 3: Generate game results")
    results = []
    for nonce in range(5):
        result = fair_rng.generate_provably_fair_result(client_seed, nonce)
        results.append(result)
        
        print(f"   Game {nonce + 1}: {result.value:.6f}")
        print(f"     Nonce: {nonce}")
        print(f"     Hash: {result.verification_hash[:16]}...")
    
    print("\nStep 4: After games, server reveals actual seed")
    actual_seed = fair_rng.reveal_server_seed()
    print(f"   Actual server seed: {actual_seed}")
    
    print("\nStep 5: Player can verify all results")
    all_valid = True
    for i, result in enumerate(results):
        is_valid = fair_rng.verify_result(result, client_seed, i)
        print(f"   Game {i + 1} verification: {'✓ Valid' if is_valid else '✗ Invalid'}")
        if not is_valid:
            all_valid = False
    
    print(f"\nOverall verification: {'✅ All games verified fair' if all_valid else '❌ Verification failed'}")
    
    # Show how verification works
    print("\n🔬 How Verification Works:")
    print("1. Server commits to secret seed by revealing hash")
    print("2. Player provides unpredictable input (client seed)")
    print("3. Results generated using HMAC(server_seed, client_seed + nonce)")
    print("4. After play, server reveals seed for independent verification")
    print("5. Anyone can verify: HMAC matches and hash matches commitment")


def stress_test_randomness():
    """Stress test RNG quality with large samples"""
    print("\n🧪 RNG Quality Stress Test")
    print("=" * 40)
    
    sample_sizes = [1000, 10000, 100000]
    crypto_rng = CryptographicRNG()
    analyzer = RNGAnalyzer()
    
    results = []
    
    for size in sample_sizes:
        print(f"\nTesting with {size:,} samples...")
        
        # Generate samples
        samples = [crypto_rng.generate_secure_random().value for _ in range(size)]
        
        # Analyze
        analysis = analyzer.analyze_distribution(samples, bins=20)
        correlation = analyzer.test_independence(samples)
        
        # Store results
        results.append({
            'size': size,
            'mean': analysis['mean'],
            'variance': analysis['variance'],
            'chi_square': analysis['chi_square'],
            'correlation': correlation,
            'passes_test': analysis['passes_basic_test']
        })
        
        print(f"   Mean deviation: {abs(analysis['mean'] - 0.5):.6f}")
        print(f"   Variance deviation: {abs(analysis['variance'] - 1/12):.6f}")
        print(f"   Chi-square: {analysis['chi_square']:.2f}")
        print(f"   Correlation: {abs(correlation):.6f}")
        print(f"   Quality: {'✓ Good' if analysis['passes_basic_test'] else '✗ Poor'}")
    
    # Visualize convergence
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(12, 10))
    fig.suptitle('RNG Quality vs Sample Size', fontsize=16)
    
    sizes = [r['size'] for r in results]
    
    # Mean convergence
    means = [r['mean'] for r in results]
    ax1.semilogx(sizes, means, 'bo-', label='Observed mean')
    ax1.axhline(y=0.5, color='red', linestyle='--', label='Expected (0.5)')
    ax1.set_xlabel('Sample Size')
    ax1.set_ylabel('Mean')
    ax1.set_title('Mean Convergence')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    # Variance convergence
    variances = [r['variance'] for r in results]
    ax2.semilogx(sizes, variances, 'go-', label='Observed variance')
    ax2.axhline(y=1/12, color='red', linestyle='--', label='Expected (0.0833)')
    ax2.set_xlabel('Sample Size')
    ax2.set_ylabel('Variance')
    ax2.set_title('Variance Convergence')
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    
    # Chi-square test
    chi_squares = [r['chi_square'] for r in results]
    ax3.semilogx(sizes, chi_squares, 'mo-', label='Chi-square statistic')
    ax3.axhline(y=19, color='red', linestyle='--', label='Expected (~19 for 20 bins)')
    ax3.set_xlabel('Sample Size')
    ax3.set_ylabel('Chi-square')
    ax3.set_title('Uniformity Test')
    ax3.legend()
    ax3.grid(True, alpha=0.3)
    
    # Independence test
    correlations = [abs(r['correlation']) for r in results]
    ax4.semilogx(sizes, correlations, 'co-', label='|Correlation|')
    ax4.axhline(y=0, color='red', linestyle='--', label='Perfect independence')
    ax4.set_xlabel('Sample Size')
    ax4.set_ylabel('|Correlation|')
    ax4.set_title('Independence Test')
    ax4.legend()
    ax4.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('rng_quality_analysis.png', dpi=300, bbox_inches='tight')
    print(f"\n📈 Quality analysis saved as 'rng_quality_analysis.png'")
    plt.show()


def main():
    """Main demonstration function"""
    print("🎲 Educational RNG Demonstration")
    print("=" * 50)
    print("This demonstration shows various aspects of")
    print("random number generation in gaming systems.")
    print("\n⚠️  FOR EDUCATIONAL PURPOSES ONLY ⚠️")
    print("\nPress Enter to continue...")
    input()
    
    # Run basic RNG demo
    rng_demo()
    
    print("\n" + "="*50)
    input("Press Enter for RNG comparison...")
    
    # Compare RNG methods
    compare_rng_methods()
    
    print("\n" + "="*50)
    input("Press Enter for provably fair demo...")
    
    # Demonstrate provably fair
    demonstrate_provably_fair()
    
    print("\n" + "="*50)
    input("Press Enter for stress testing...")
    
    # Stress test randomness
    stress_test_randomness()
    
    print("\n🎓 Educational Summary:")
    print("=" * 50)
    print("✅ Cryptographic RNG provides secure randomness")
    print("✅ Provably fair algorithms enable verification")
    print("✅ Statistical testing validates RNG quality")
    print("✅ Large samples show convergence to expected values")
    print("\n📚 Key Takeaways:")
    print("• Never use standard random() for real gaming")
    print("• Cryptographic security is essential")
    print("• Transparency builds trust (provably fair)")
    print("• Regular statistical auditing is crucial")
    print("• Proper seeding and entropy sources matter")


if __name__ == "__main__":
    main()
