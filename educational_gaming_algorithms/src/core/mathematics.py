"""
Educational Gaming Algorithms - Mathematics Module

This module demonstrates the mathematical foundations behind gaming algorithms,
including probability theory, statistics, and house edge calculations.

⚠️ EDUCATIONAL PURPOSE ONLY ⚠️
"""

import math
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
import numpy as np
from scipy import stats
import matplotlib.pyplot as plt


@dataclass
class ProbabilityAnalysis:
    """Container for probability analysis results"""
    event_name: str
    probability: float
    odds_for: str
    odds_against: str
    expected_value: float
    variance: float
    standard_deviation: float


@dataclass
class HouseEdgeAnalysis:
    """Container for house edge analysis"""
    game_name: str
    player_probability: float
    payout_ratio: float
    house_edge: float
    player_disadvantage: float
    expected_loss_per_unit: float


class ProbabilityCalculator:
    """
    Educational probability calculator for gaming scenarios
    
    Demonstrates fundamental probability theory concepts
    used in game design and analysis.
    """
    
    @staticmethod
    def calculate_basic_probability(favorable_outcomes: int, total_outcomes: int) -> ProbabilityAnalysis:
        """
        Calculate basic probability for an event
        
        Args:
            favorable_outcomes: Number of favorable outcomes
            total_outcomes: Total number of possible outcomes
            
        Returns:
            ProbabilityAnalysis with detailed results
        """
        if total_outcomes <= 0 or favorable_outcomes < 0 or favorable_outcomes > total_outcomes:
            raise ValueError("Invalid outcome counts")
        
        probability = favorable_outcomes / total_outcomes
        
        # Calculate odds
        if probability == 0:
            odds_for = "0:1"
            odds_against = "∞:1"
        elif probability == 1:
            odds_for = "1:0"
            odds_against = "0:1"
        else:
            # Odds for (favorable:unfavorable)
            unfavorable = total_outcomes - favorable_outcomes
            gcd_for = math.gcd(favorable_outcomes, unfavorable)
            odds_for = f"{favorable_outcomes//gcd_for}:{unfavorable//gcd_for}"
            
            # Odds against (unfavorable:favorable)
            gcd_against = math.gcd(unfavorable, favorable_outcomes)
            odds_against = f"{unfavorable//gcd_against}:{favorable_outcomes//gcd_against}"
        
        # For binary outcome (win/lose), variance = p * (1-p)
        variance = probability * (1 - probability)
        standard_deviation = math.sqrt(variance)
        
        return ProbabilityAnalysis(
            event_name=f"{favorable_outcomes} out of {total_outcomes}",
            probability=probability,
            odds_for=odds_for,
            odds_against=odds_against,
            expected_value=probability,  # For binary outcome
            variance=variance,
            standard_deviation=standard_deviation
        )
    
    @staticmethod
    def calculate_combined_probability(events: List[Tuple[float, str]], combination_type: str = "and") -> float:
        """
        Calculate probability of combined events
        
        Args:
            events: List of (probability, description) tuples
            combination_type: "and" (all events) or "or" (any event)
            
        Returns:
            Combined probability
        """
        if not events:
            return 0.0
        
        if combination_type == "and":
            # P(A and B) = P(A) * P(B) for independent events
            result = 1.0
            for prob, _ in events:
                result *= prob
            return result
        
        elif combination_type == "or":
            # P(A or B) = P(A) + P(B) - P(A and B) for independent events
            # For multiple events: use inclusion-exclusion principle
            result = 0.0
            n = len(events)
            
            # Add individual probabilities
            for prob, _ in events:
                result += prob
            
            # Subtract pairwise intersections
            for i in range(n):
                for j in range(i + 1, n):
                    result -= events[i][0] * events[j][0]
            
            # Add triple intersections, subtract quadruple, etc.
            # Simplified for demonstration - full inclusion-exclusion is more complex
            
            return min(result, 1.0)  # Cap at 1.0
        
        else:
            raise ValueError("combination_type must be 'and' or 'or'")
    
    @staticmethod
    def calculate_binomial_probability(n: int, k: int, p: float) -> float:
        """
        Calculate binomial probability: P(exactly k successes in n trials)
        
        Args:
            n: Number of trials
            k: Number of successes
            p: Probability of success in each trial
            
        Returns:
            Binomial probability
        """
        if k > n or k < 0:
            return 0.0
        
        # C(n,k) * p^k * (1-p)^(n-k)
        combination = math.comb(n, k)
        return combination * (p ** k) * ((1 - p) ** (n - k))
    
    @staticmethod
    def calculate_expected_value(outcomes: List[Tuple[float, float]]) -> float:
        """
        Calculate expected value
        
        Args:
            outcomes: List of (value, probability) tuples
            
        Returns:
            Expected value
        """
        return sum(value * probability for value, probability in outcomes)


class HouseEdgeCalculator:
    """
    Educational house edge calculator
    
    Demonstrates how casinos ensure profitability through
    mathematical advantage in game design.
    """
    
    @staticmethod
    def calculate_simple_house_edge(
        win_probability: float,
        payout_ratio: float,
        bet_amount: float = 1.0
    ) -> HouseEdgeAnalysis:
        """
        Calculate house edge for simple win/lose game
        
        Args:
            win_probability: Probability of player winning
            payout_ratio: Payout ratio (e.g., 2.0 means 2:1 payout)
            bet_amount: Amount wagered
            
        Returns:
            HouseEdgeAnalysis with detailed breakdown
        """
        lose_probability = 1 - win_probability
        
        # Expected value from player perspective
        expected_value = (win_probability * payout_ratio * bet_amount) - (lose_probability * bet_amount)
        
        # House edge (negative expected value for player)
        house_edge = -expected_value / bet_amount
        
        # Player disadvantage percentage
        player_disadvantage = house_edge * 100
        
        return HouseEdgeAnalysis(
            game_name="Generic Game",
            player_probability=win_probability,
            payout_ratio=payout_ratio,
            house_edge=house_edge,
            player_disadvantage=player_disadvantage,
            expected_loss_per_unit=house_edge * bet_amount
        )
    
    @staticmethod
    def calculate_roulette_house_edge(wheel_type: str = "european") -> Dict[str, HouseEdgeAnalysis]:
        """
        Calculate house edge for different roulette bets
        
        Args:
            wheel_type: "european" (37 numbers) or "american" (38 numbers)
            
        Returns:
            Dictionary of house edge analyses for different bet types
        """
        total_numbers = 37 if wheel_type == "european" else 38
        
        bet_types = {
            "straight": (1, 35),      # 1 number, 35:1 payout
            "split": (2, 17),         # 2 numbers, 17:1 payout
            "street": (3, 11),        # 3 numbers, 11:1 payout
            "corner": (4, 8),         # 4 numbers, 8:1 payout
            "line": (6, 5),           # 6 numbers, 5:1 payout
            "dozen": (12, 2),         # 12 numbers, 2:1 payout
            "column": (12, 2),        # 12 numbers, 2:1 payout
            "red_black": (18, 1),     # 18 numbers, 1:1 payout
            "odd_even": (18, 1),      # 18 numbers, 1:1 payout
            "high_low": (18, 1),      # 18 numbers, 1:1 payout
        }
        
        results = {}
        
        for bet_name, (winning_numbers, payout_ratio) in bet_types.items():
            win_probability = winning_numbers / total_numbers
            
            # Expected value calculation
            expected_value = (win_probability * payout_ratio) - (1 - win_probability)
            house_edge = -expected_value
            
            results[bet_name] = HouseEdgeAnalysis(
                game_name=f"Roulette ({wheel_type}) - {bet_name}",
                player_probability=win_probability,
                payout_ratio=payout_ratio,
                house_edge=house_edge,
                player_disadvantage=house_edge * 100,
                expected_loss_per_unit=house_edge
            )
        
        return results
    
    @staticmethod
    def calculate_blackjack_house_edge(
        basic_strategy: bool = True,
        deck_count: int = 1,
        dealer_hits_soft_17: bool = True
    ) -> HouseEdgeAnalysis:
        """
        Calculate blackjack house edge based on rules and strategy
        
        Args:
            basic_strategy: Whether player uses basic strategy
            deck_count: Number of decks used
            dealer_hits_soft_17: Whether dealer hits on soft 17
            
        Returns:
            HouseEdgeAnalysis for blackjack
        """
        # Base house edge with basic strategy (approximate)
        base_house_edge = 0.005  # 0.5%
        
        # Adjustments based on rules
        if not basic_strategy:
            base_house_edge += 0.035  # +3.5% for poor play
        
        if deck_count == 1:
            base_house_edge -= 0.002  # -0.2% for single deck
        elif deck_count >= 6:
            base_house_edge += 0.001  # +0.1% for 6+ decks
        
        if dealer_hits_soft_17:
            base_house_edge += 0.002  # +0.2% if dealer hits soft 17
        
        # Approximate player win probability with basic strategy
        player_win_prob = 0.43  # Simplified estimate
        
        return HouseEdgeAnalysis(
            game_name=f"Blackjack ({deck_count} deck{'s' if deck_count > 1 else ''})",
            player_probability=player_win_prob,
            payout_ratio=1.0,  # Even money for regular wins
            house_edge=base_house_edge,
            player_disadvantage=base_house_edge * 100,
            expected_loss_per_unit=base_house_edge
        )
    
    @staticmethod
    def calculate_slot_machine_rtp(
        symbol_probabilities: Dict[str, float],
        payout_table: Dict[str, float],
        num_reels: int = 3
    ) -> Tuple[float, float]:
        """
        Calculate Return to Player (RTP) for slot machine
        
        Args:
            symbol_probabilities: Probability of each symbol on one reel
            payout_table: Payout multipliers for each symbol combination
            num_reels: Number of reels
            
        Returns:
            Tuple of (RTP percentage, House Edge percentage)
        """
        total_rtp = 0.0
        
        # Calculate RTP for each possible winning combination
        for symbol, payout_multiplier in payout_table.items():
            if symbol in symbol_probabilities:
                # Probability of getting this symbol on all reels
                combo_probability = symbol_probabilities[symbol] ** num_reels
                
                # Contribution to RTP
                combo_rtp = combo_probability * payout_multiplier
                total_rtp += combo_rtp
        
        rtp_percentage = total_rtp * 100
        house_edge_percentage = (1 - total_rtp) * 100
        
        return rtp_percentage, house_edge_percentage


class StatisticalAnalyzer:
    """
    Educational statistical analyzer for gaming results
    
    Demonstrates statistical concepts used to analyze
    gaming data and detect anomalies.
    """
    
    @staticmethod
    def analyze_win_rate(results: List[bool], expected_probability: float) -> Dict:
        """
        Analyze win rate and compare to expected probability
        
        Args:
            results: List of boolean results (True = win, False = loss)
            expected_probability: Expected win probability
            
        Returns:
            Statistical analysis results
        """
        if not results:
            return {'error': 'No results to analyze'}
        
        n = len(results)
        wins = sum(results)
        observed_rate = wins / n
        
        # Calculate z-score for hypothesis testing
        expected_wins = n * expected_probability
        variance = n * expected_probability * (1 - expected_probability)
        standard_error = math.sqrt(variance)
        
        z_score = (wins - expected_wins) / standard_error if standard_error > 0 else 0
        
        # Calculate p-value (two-tailed test)
        p_value = 2 * (1 - stats.norm.cdf(abs(z_score)))
        
        # 95% confidence interval for observed rate
        margin_error = 1.96 * math.sqrt(observed_rate * (1 - observed_rate) / n)
        ci_lower = max(0, observed_rate - margin_error)
        ci_upper = min(1, observed_rate + margin_error)
        
        return {
            'sample_size': n,
            'wins': wins,
            'losses': n - wins,
            'observed_rate': observed_rate,
            'expected_rate': expected_probability,
            'difference': observed_rate - expected_probability,
            'z_score': z_score,
            'p_value': p_value,
            'is_significant': p_value < 0.05,
            'confidence_interval_95': (ci_lower, ci_upper),
            'standard_error': standard_error,
            'interpretation': StatisticalAnalyzer._interpret_results(
                observed_rate, expected_probability, p_value
            )
        }
    
    @staticmethod
    def _interpret_results(observed: float, expected: float, p_value: float) -> str:
        """Interpret statistical results in plain language"""
        if p_value >= 0.05:
            return "No significant difference from expected probability"
        elif observed > expected:
            return "Significantly higher win rate than expected (suspicious)"
        else:
            return "Significantly lower win rate than expected"
    
    @staticmethod
    def calculate_variance_and_volatility(payouts: List[float]) -> Dict:
        """
        Calculate variance and volatility measures
        
        Args:
            payouts: List of payout amounts
            
        Returns:
            Variance and volatility analysis
        """
        if not payouts:
            return {'error': 'No payouts to analyze'}
        
        n = len(payouts)
        mean_payout = sum(payouts) / n
        
        # Calculate variance
        variance = sum((x - mean_payout) ** 2 for x in payouts) / n
        standard_deviation = math.sqrt(variance)
        
        # Coefficient of variation (relative volatility)
        cv = standard_deviation / mean_payout if mean_payout != 0 else float('inf')
        
        # Calculate percentiles
        sorted_payouts = sorted(payouts)
        p25 = sorted_payouts[int(0.25 * n)]
        p50 = sorted_payouts[int(0.50 * n)]  # Median
        p75 = sorted_payouts[int(0.75 * n)]
        p95 = sorted_payouts[int(0.95 * n)]
        
        return {
            'sample_size': n,
            'mean': mean_payout,
            'median': p50,
            'variance': variance,
            'standard_deviation': standard_deviation,
            'coefficient_of_variation': cv,
            'min_payout': min(payouts),
            'max_payout': max(payouts),
            'percentiles': {
                '25th': p25,
                '50th': p50,
                '75th': p75,
                '95th': p95
            },
            'volatility_category': StatisticalAnalyzer._categorize_volatility(cv)
        }
    
    @staticmethod
    def _categorize_volatility(cv: float) -> str:
        """Categorize volatility based on coefficient of variation"""
        if cv < 0.5:
            return "Low volatility"
        elif cv < 1.0:
            return "Medium volatility"
        elif cv < 2.0:
            return "High volatility"
        else:
            return "Very high volatility"


def educational_demo():
    """Educational demonstration of gaming mathematics"""
    print("📊 Educational Gaming Mathematics Demo")
    print("=" * 50)
    
    # Basic Probability
    print("\n🎲 BASIC PROBABILITY CALCULATIONS")
    print("-" * 40)
    
    calc = ProbabilityCalculator()
    
    # Dice roll example
    dice_prob = calc.calculate_basic_probability(1, 6)  # Rolling a specific number
    print("Rolling a 6 on fair die:")
    print(f"   Probability: {dice_prob.probability:.3f} ({dice_prob.probability*100:.1f}%)")
    print(f"   Odds for: {dice_prob.odds_for}")
    print(f"   Odds against: {dice_prob.odds_against}")
    print(f"   Standard deviation: {dice_prob.standard_deviation:.3f}")
    
    # Coin flip combinations
    print("\nCoin flip combinations:")
    events = [(0.5, "heads"), (0.5, "tails")]
    prob_both = calc.calculate_combined_probability(events, "and")
    prob_either = calc.calculate_combined_probability(events, "or")
    print(f"   P(heads AND tails in 2 flips): {prob_both:.3f}")
    print(f"   P(heads OR tails in 1 flip): {prob_either:.3f}")
    
    # Binomial probability
    print("\nBinomial probability:")
    prob_3_heads_5_flips = calc.calculate_binomial_probability(5, 3, 0.5)
    print(f"   P(exactly 3 heads in 5 coin flips): {prob_3_heads_5_flips:.3f}")
    
    # House Edge Analysis
    print("\n🏠 HOUSE EDGE ANALYSIS")
    print("-" * 30)
    
    edge_calc = HouseEdgeCalculator()
    
    # Simple game example
    simple_game = edge_calc.calculate_simple_house_edge(
        win_probability=0.45,  # Player wins 45% of time
        payout_ratio=2.0       # 2:1 payout when winning
    )
    print("Simple Game (45% win, 2:1 payout):")
    print(f"   House Edge: {simple_game.house_edge:.3f} ({simple_game.player_disadvantage:.1f}%)")
    print(f"   Expected loss per $1 bet: ${simple_game.expected_loss_per_unit:.3f}")
    
    # Roulette analysis
    print("\nRoulette House Edges (European):")
    roulette_edges = edge_calc.calculate_roulette_house_edge("european")
    
    for bet_type in ["straight", "red_black", "dozen"]:
        edge = roulette_edges[bet_type]
        print(f"   {bet_type.replace('_', '/')}: {edge.house_edge:.3f} "
              f"({edge.player_disadvantage:.2f}%)")
    
    # Blackjack analysis
    bj_basic = edge_calc.calculate_blackjack_house_edge(basic_strategy=True)
    bj_poor = edge_calc.calculate_blackjack_house_edge(basic_strategy=False)
    
    print("\nBlackjack House Edges:")
    print(f"   With basic strategy: {bj_basic.house_edge:.3f} "
          f"({bj_basic.player_disadvantage:.1f}%)")
    print(f"   With poor strategy: {bj_poor.house_edge:.3f} "
          f"({bj_poor.player_disadvantage:.1f}%)")
    
    # Slot Machine RTP
    print("\nSlot Machine Analysis:")
    symbol_probs = {
        '🍒': 0.4,   # 40% chance
        '🍊': 0.3,   # 30% chance
        '🍋': 0.2,   # 20% chance
        '💎': 0.1    # 10% chance
    }
    
    payout_table = {
        '🍒': 5,     # 5x multiplier
        '🍊': 10,    # 10x multiplier
        '🍋': 25,    # 25x multiplier
        '💎': 100    # 100x multiplier
    }
    
    rtp, house_edge = edge_calc.calculate_slot_machine_rtp(symbol_probs, payout_table, 3)
    print(f"   RTP: {rtp:.2f}%")
    print(f"   House Edge: {house_edge:.2f}%")
    
    # Statistical Analysis
    print("\n📈 STATISTICAL ANALYSIS")
    print("-" * 30)
    
    analyzer = StatisticalAnalyzer()
    
    # Simulate some game results
    import random
    random.seed(42)  # For reproducible results
    
    # Simulate 1000 coin flips
    results = [random.random() < 0.5 for _ in range(1000)]
    win_analysis = analyzer.analyze_win_rate(results, 0.5)
    
    print("Win Rate Analysis (1000 samples, expected 50%):")
    print(f"   Observed rate: {win_analysis['observed_rate']:.3f} "
          f"({win_analysis['observed_rate']*100:.1f}%)")
    print(f"   Z-score: {win_analysis['z_score']:.2f}")
    print(f"   P-value: {win_analysis['p_value']:.4f}")
    print(f"   Significant: {'Yes' if win_analysis['is_significant'] else 'No'}")
    print(f"   95% CI: [{win_analysis['confidence_interval_95'][0]:.3f}, "
          f"{win_analysis['confidence_interval_95'][1]:.3f}]")
    print(f"   Interpretation: {win_analysis['interpretation']}")
    
    # Payout volatility analysis
    payouts = [random.uniform(0, 100) for _ in range(500)]
    volatility = analyzer.calculate_variance_and_volatility(payouts)
    
    print("\nPayout Volatility Analysis:")
    print(f"   Mean payout: ${volatility['mean']:.2f}")
    print(f"   Standard deviation: ${volatility['standard_deviation']:.2f}")
    print(f"   Coefficient of variation: {volatility['coefficient_of_variation']:.2f}")
    print(f"   Volatility category: {volatility['volatility_category']}")
    print(f"   95th percentile: ${volatility['percentiles']['95th']:.2f}")


if __name__ == "__main__":
    educational_demo()
