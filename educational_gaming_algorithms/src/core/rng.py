"""
Educational Gaming Algorithms - Core RNG Module

This module demonstrates cryptographically secure random number generation
techniques used in legitimate gaming systems.

⚠️ EDUCATIONAL PURPOSE ONLY ⚠️
"""

import secrets
import hashlib
import hmac
import time
from typing import Tuple, List, Optional
from dataclasses import dataclass
from enum import Enum


class RNGType(Enum):
    """Types of Random Number Generators for educational comparison"""
    CRYPTOGRAPHIC = "cryptographic"
    PROVABLY_FAIR = "provably_fair"
    MERSENNE_TWISTER = "mersenne_twister"


@dataclass
class RandomResult:
    """Container for random generation results with metadata"""
    value: float
    seed_info: dict
    timestamp: float
    rng_type: RNGType
    verification_hash: str


class CryptographicRNG:
    """
    Cryptographically Secure Random Number Generator
    
    Educational demonstration of secure RNG techniques used in
    legitimate gaming platforms for fairness and security.
    """
    
    def __init__(self, seed: Optional[str] = None):
        """
        Initialize with optional seed for reproducible results in testing
        
        Args:
            seed: Optional seed for deterministic testing (not recommended for production)
        """
        self.seed = seed or secrets.token_hex(32)
        self.generation_count = 0
        
    def generate_secure_random(self, min_val: float = 0.0, max_val: float = 1.0) -> RandomResult:
        """
        Generate cryptographically secure random number
        
        Args:
            min_val: Minimum value (inclusive)
            max_val: Maximum value (exclusive)
            
        Returns:
            RandomResult object with value and metadata
        """
        # Use secrets module for cryptographic security
        random_bytes = secrets.token_bytes(32)
        
        # Convert to float 0-1
        random_int = int.from_bytes(random_bytes, byteorder='big')
        normalized = random_int / (2**256)
        
        # Scale to desired range
        scaled_value = min_val + (normalized * (max_val - min_val))
        
        # Create verification hash
        verification_data = f"{self.seed}:{self.generation_count}:{random_bytes.hex()}"
        verification_hash = hashlib.sha256(verification_data.encode()).hexdigest()
        
        self.generation_count += 1
        
        return RandomResult(
            value=scaled_value,
            seed_info={'seed': self.seed, 'count': self.generation_count},
            timestamp=time.time(),
            rng_type=RNGType.CRYPTOGRAPHIC,
            verification_hash=verification_hash
        )
    
    def generate_integer_range(self, min_val: int, max_val: int) -> int:
        """
        Generate secure random integer in range
        
        Args:
            min_val: Minimum value (inclusive)
            max_val: Maximum value (inclusive)
            
        Returns:
            Random integer in specified range
        """
        if min_val > max_val:
            raise ValueError("min_val must be <= max_val")
        
        range_size = max_val - min_val + 1
        return min_val + secrets.randbelow(range_size)


class ProvablyFairRNG:
    """
    Provably Fair Random Number Generator
    
    Educational demonstration of provably fair algorithms that allow
    players to verify the fairness of results after they're generated.
    
    This is a key transparency feature in legitimate gaming platforms.
    """
    
    def __init__(self):
        """Initialize with server seed"""
        self.server_seed = secrets.token_hex(32)
        self.server_seed_hash = hashlib.sha256(self.server_seed.encode()).hexdigest()
        
    def get_server_seed_hash(self) -> str:
        """
        Get hash of server seed - this is revealed to player before game
        
        Returns:
            SHA256 hash of server seed
        """
        return self.server_seed_hash
    
    def generate_provably_fair_result(
        self, 
        client_seed: str, 
        nonce: int,
        min_val: float = 0.0,
        max_val: float = 1.0
    ) -> RandomResult:
        """
        Generate provably fair random result
        
        The algorithm allows anyone to verify the result was not manipulated
        by combining server seed, client seed, and nonce.
        
        Args:
            client_seed: Player-provided seed
            nonce: Incrementing counter for each game
            min_val: Minimum value
            max_val: Maximum value
            
        Returns:
            RandomResult that can be independently verified
        """
        # Combine all inputs
        combined_input = f"{self.server_seed}:{client_seed}:{nonce}"
        
        # Generate HMAC for additional security
        result_hash = hmac.new(
            self.server_seed.encode(),
            f"{client_seed}:{nonce}".encode(),
            hashlib.sha256
        ).hexdigest()
        
        # Convert hash to number 0-1
        # Take first 8 hex characters for precision
        hex_substring = result_hash[:8]
        decimal_value = int(hex_substring, 16)
        normalized = decimal_value / (16**8)
        
        # Scale to desired range
        scaled_value = min_val + (normalized * (max_val - min_val))
        
        return RandomResult(
            value=scaled_value,
            seed_info={
                'server_seed_hash': self.server_seed_hash,
                'client_seed': client_seed,
                'nonce': nonce,
                'server_seed': self.server_seed  # Only revealed after game
            },
            timestamp=time.time(),
            rng_type=RNGType.PROVABLY_FAIR,
            verification_hash=result_hash
        )
    
    def verify_result(self, result: RandomResult, client_seed: str, nonce: int) -> bool:
        """
        Verify a provably fair result
        
        Args:
            result: The RandomResult to verify
            client_seed: Original client seed
            nonce: Original nonce
            
        Returns:
            True if result is valid, False otherwise
        """
        # Recreate the hash
        expected_hash = hmac.new(
            self.server_seed.encode(),
            f"{client_seed}:{nonce}".encode(),
            hashlib.sha256
        ).hexdigest()
        
        return expected_hash == result.verification_hash
    
    def reveal_server_seed(self) -> str:
        """
        Reveal server seed after game session
        This allows players to verify all results were fair
        
        Returns:
            The actual server seed
        """
        return self.server_seed


class RNGAnalyzer:
    """
    Educational tool for analyzing RNG quality and distribution
    """
    
    @staticmethod
    def analyze_distribution(results: List[float], bins: int = 10) -> dict:
        """
        Analyze the distribution of random results
        
        Args:
            results: List of random values between 0-1
            bins: Number of bins for histogram analysis
            
        Returns:
            Analysis results including uniformity statistics
        """
        if not results:
            return {'error': 'No results to analyze'}
        
        # Create histogram
        bin_size = 1.0 / bins
        histogram = [0] * bins
        
        for value in results:
            bin_index = min(int(value / bin_size), bins - 1)
            histogram[bin_index] += 1
        
        # Calculate expected count per bin
        expected_per_bin = len(results) / bins
        
        # Calculate chi-square statistic for uniformity test
        chi_square = sum(
            ((observed - expected_per_bin) ** 2) / expected_per_bin
            for observed in histogram
        )
        
        # Calculate variance
        mean_val = sum(results) / len(results)
        variance = sum((x - mean_val) ** 2 for x in results) / len(results)
        
        return {
            'sample_size': len(results),
            'mean': mean_val,
            'variance': variance,
            'expected_mean': 0.5,
            'expected_variance': 1/12,  # Variance of uniform distribution [0,1]
            'histogram': histogram,
            'chi_square': chi_square,
            'uniformity_score': 1 / (1 + abs(chi_square - (bins - 1))),  # Rough uniformity score
            'passes_basic_test': abs(mean_val - 0.5) < 0.05 and abs(variance - 1/12) < 0.01
        }
    
    @staticmethod
    def test_independence(results: List[float], lag: int = 1) -> float:
        """
        Test for independence between consecutive results
        
        Args:
            results: List of random values
            lag: Distance between compared values
            
        Returns:
            Correlation coefficient (should be close to 0 for good RNG)
        """
        if len(results) <= lag:
            return 0.0
        
        # Calculate correlation between results[i] and results[i+lag]
        x_values = results[:-lag]
        y_values = results[lag:]
        
        n = len(x_values)
        if n == 0:
            return 0.0
        
        mean_x = sum(x_values) / n
        mean_y = sum(y_values) / n
        
        numerator = sum((x - mean_x) * (y - mean_y) for x, y in zip(x_values, y_values))
        
        sum_sq_x = sum((x - mean_x) ** 2 for x in x_values)
        sum_sq_y = sum((y - mean_y) ** 2 for y in y_values)
        
        denominator = (sum_sq_x * sum_sq_y) ** 0.5
        
        if denominator == 0:
            return 0.0
        
        return numerator / denominator


def educational_demo():
    """
    Educational demonstration of different RNG techniques
    """
    print("🎓 Educational RNG Demonstration")
    print("=" * 50)
    
    # Demonstrate cryptographic RNG
    print("\n1. Cryptographic RNG:")
    crypto_rng = CryptographicRNG()
    
    results = []
    for i in range(5):
        result = crypto_rng.generate_secure_random()
        results.append(result.value)
        print(f"   Result {i+1}: {result.value:.6f}")
        print(f"   Verification: {result.verification_hash[:16]}...")
    
    # Demonstrate provably fair RNG
    print("\n2. Provably Fair RNG:")
    fair_rng = ProvablyFairRNG()
    
    print(f"   Server Seed Hash: {fair_rng.get_server_seed_hash()[:16]}...")
    
    client_seed = "player_chosen_seed_123"
    
    for nonce in range(3):
        result = fair_rng.generate_provably_fair_result(client_seed, nonce)
        print(f"   Nonce {nonce}: {result.value:.6f}")
        
        # Verify the result
        is_valid = fair_rng.verify_result(result, client_seed, nonce)
        print(f"   Verification: {'✓ Valid' if is_valid else '✗ Invalid'}")
    
    print(f"\n   Server Seed Revealed: {fair_rng.reveal_server_seed()[:16]}...")
    
    # Analyze distribution
    print("\n3. Distribution Analysis:")
    test_results = [crypto_rng.generate_secure_random().value for _ in range(1000)]
    analysis = RNGAnalyzer.analyze_distribution(test_results)
    
    print(f"   Sample Size: {analysis['sample_size']}")
    print(f"   Mean: {analysis['mean']:.6f} (Expected: 0.5)")
    print(f"   Variance: {analysis['variance']:.6f} (Expected: 0.083)")
    print(f"   Uniformity Score: {analysis['uniformity_score']:.3f}")
    print(f"   Basic Test: {'✓ Pass' if analysis['passes_basic_test'] else '✗ Fail'}")
    
    # Test independence
    correlation = RNGAnalyzer.test_independence(test_results)
    print(f"   Independence (correlation): {correlation:.6f} (Should be ~0)")


if __name__ == "__main__":
    educational_demo()
