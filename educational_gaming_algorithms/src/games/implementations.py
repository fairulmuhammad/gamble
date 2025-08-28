"""
Educational Gaming Algorithms - Game Implementations

This module contains educational implementations of various game algorithms
to demonstrate mathematical concepts and programming techniques.

⚠️ EDUCATIONAL PURPOSE ONLY ⚠️
"""

import random
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from enum import Enum
import json
from datetime import datetime

from ..core.rng import CryptographicRNG, ProvablyFairRNG


class GameType(Enum):
    """Types of games for educational demonstration"""
    SLOT_MACHINE = "slot_machine"
    BLACKJACK = "blackjack"
    ROULETTE = "roulette"
    DICE = "dice"


class Suit(Enum):
    """Card suits"""
    HEARTS = "♥"
    DIAMONDS = "♦"
    CLUBS = "♣"
    SPADES = "♠"


@dataclass
class GameResult:
    """Container for game results with detailed information"""
    game_type: GameType
    bet_amount: float
    result_data: dict
    payout: float
    house_edge: float
    timestamp: datetime
    rng_data: dict


@dataclass
class Card:
    """Playing card representation"""
    rank: str
    suit: Suit
    
    def __post_init__(self):
        if self.rank not in ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']:
            raise ValueError(f"Invalid rank: {self.rank}")
    
    def value(self) -> int:
        """Get numeric value of card"""
        if self.rank in ['J', 'Q', 'K']:
            return 10
        elif self.rank == 'A':
            return 11  # Ace can be 1 or 11, context dependent
        else:
            return int(self.rank)
    
    def __str__(self) -> str:
        return f"{self.rank}{self.suit.value}"


class SlotMachine:
    """
    Educational Slot Machine Implementation
    
    Demonstrates:
    - Symbol weighting and probability
    - Payout table calculations
    - Return to Player (RTP) mathematics
    """
    
    def __init__(self, rtp_percentage: float = 96.0):
        """
        Initialize slot machine with specified RTP
        
        Args:
            rtp_percentage: Return to Player percentage (e.g., 96.0 for 96%)
        """
        self.rtp = rtp_percentage / 100.0
        self.house_edge = 1.0 - self.rtp
        
        # Define reels with weighted symbols
        self.symbols = ['🍒', '🍊', '🍋', '🍇', '🔔', '⭐', '💎']
        
        # Symbol weights (lower number = rarer symbol)
        self.symbol_weights = {
            '🍒': 25,  # Most common
            '🍊': 20,
            '🍋': 15,
            '🍇': 12,
            '🔔': 8,
            '⭐': 5,   # Rare
            '💎': 1    # Rarest
        }
        
        # Payout multipliers for matching symbols
        self.payout_table = {
            '💎': 1000,  # Jackpot
            '⭐': 100,
            '🔔': 50,
            '🍇': 25,
            '🍋': 15,
            '🍊': 10,
            '🍒': 5
        }
        
        self.rng = CryptographicRNG()
        
        # Create weighted reel
        self.reel = []
        for symbol, weight in self.symbol_weights.items():
            self.reel.extend([symbol] * weight)
        
        print(f"🎰 Slot Machine initialized:")
        print(f"   RTP: {rtp_percentage}%")
        print(f"   House Edge: {self.house_edge*100:.2f}%")
        print(f"   Total symbols on reel: {len(self.reel)}")
    
    def spin(self, bet_amount: float = 1.0) -> GameResult:
        """
        Simulate a slot machine spin
        
        Args:
            bet_amount: Amount wagered
            
        Returns:
            GameResult with spin outcome
        """
        # Generate three random positions
        positions = []
        for _ in range(3):
            pos = self.rng.generate_integer_range(0, len(self.reel) - 1)
            positions.append(pos)
        
        # Get symbols at positions
        result_symbols = [self.reel[pos] for pos in positions]
        
        # Calculate payout
        payout = self._calculate_payout(result_symbols, bet_amount)
        
        # Calculate actual return for this spin
        actual_return = payout / bet_amount if bet_amount > 0 else 0
        
        result_data = {
            'symbols': result_symbols,
            'positions': positions,
            'winning_combination': len(set(result_symbols)) == 1,
            'payout_multiplier': payout / bet_amount if bet_amount > 0 else 0,
            'actual_return': actual_return
        }
        
        game_result = GameResult(
            game_type=GameType.SLOT_MACHINE,
            bet_amount=bet_amount,
            result_data=result_data,
            payout=payout,
            house_edge=self.house_edge,
            timestamp=datetime.now(),
            rng_data={'positions': positions, 'reel_size': len(self.reel)}
        )
        
        # Debug: Verify the object has the required attributes
        if not hasattr(game_result, 'result_data'):
            print(f"ERROR: GameResult missing result_data attribute")
            print(f"GameResult type: {type(game_result)}")
            print(f"GameResult attributes: {dir(game_result)}")
        
        return game_result
    
    def _calculate_payout(self, symbols: List[str], bet_amount: float) -> float:
        """Calculate payout for given symbols"""
        if len(set(symbols)) == 1:  # All three symbols match
            symbol = symbols[0]
            multiplier = self.payout_table.get(symbol, 0)
            return bet_amount * multiplier
        return 0.0
    
    def calculate_theoretical_rtp(self) -> float:
        """
        Calculate theoretical RTP based on symbol probabilities
        
        Returns:
            Theoretical RTP percentage
        """
        total_combinations = len(self.reel) ** 3
        expected_return = 0.0
        
        for symbol in self.symbols:
            # Probability of getting three of this symbol
            symbol_count = self.symbol_weights[symbol]
            prob_three_match = (symbol_count / len(self.reel)) ** 3
            
            # Payout for this combination
            payout_multiplier = self.payout_table.get(symbol, 0)
            
            # Add to expected return
            expected_return += prob_three_match * payout_multiplier
        
        return expected_return * 100
    
    def get_symbol_probabilities(self) -> Dict[str, float]:
        """Get probability of each symbol appearing"""
        total_weight = sum(self.symbol_weights.values())
        return {
            symbol: weight / total_weight
            for symbol, weight in self.symbol_weights.items()
        }


class BlackjackGame:
    """
    Educational Blackjack Implementation
    
    Demonstrates:
    - Card shuffling algorithms
    - Game state management
    - Probability calculations
    - Basic strategy mathematics
    """
    
    def __init__(self, num_decks: int = 1):
        """
        Initialize Blackjack game
        
        Args:
            num_decks: Number of decks to use
        """
        self.num_decks = num_decks
        self.house_edge = 0.005  # ~0.5% with basic strategy
        self.rng = CryptographicRNG()
        self.deck = []
        self.player_hand = []
        self.dealer_hand = []
        self.game_state = "ready"
        
        self._create_and_shuffle_deck()
        
        print(f"🃏 Blackjack initialized with {num_decks} deck(s)")
        print(f"   House Edge: {self.house_edge*100:.1f}% (with basic strategy)")
    
    def _create_and_shuffle_deck(self):
        """Create and cryptographically shuffle deck(s)"""
        ranks = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']
        
        # Create deck(s)
        self.deck = []
        for _ in range(self.num_decks):
            for suit in Suit:
                for rank in ranks:
                    self.deck.append(Card(rank, suit))
        
        # Cryptographically secure shuffle
        self._shuffle_deck()
        
        print(f"   Deck created: {len(self.deck)} cards")
    
    def _shuffle_deck(self):
        """Perform cryptographically secure shuffle"""
        # Fisher-Yates shuffle with cryptographic RNG
        for i in range(len(self.deck) - 1, 0, -1):
            j = self.rng.generate_integer_range(0, i)
            self.deck[i], self.deck[j] = self.deck[j], self.deck[i]
    
    def deal_card(self) -> Card:
        """Deal one card from deck"""
        if not self.deck:
            self._create_and_shuffle_deck()
        return self.deck.pop()
    
    def calculate_hand_value(self, hand: List[Card]) -> Tuple[int, bool]:
        """
        Calculate hand value with optimal Ace handling
        
        Args:
            hand: List of cards in hand
            
        Returns:
            Tuple of (value, is_soft) where is_soft indicates if Ace is counted as 11
        """
        value = 0
        aces = 0
        
        # Count non-Ace cards
        for card in hand:
            if card.rank == 'A':
                aces += 1
            else:
                value += card.value()
        
        # Handle Aces optimally
        if aces == 0:
            return value, False
        
        # Try to use one Ace as 11, rest as 1
        if value + 11 + (aces - 1) <= 21:
            return value + 11 + (aces - 1), True
        else:
            return value + aces, False
    
    def start_new_game(self, bet_amount: float = 1.0) -> Dict:
        """Start a new blackjack game"""
        self.player_hand = []
        self.dealer_hand = []
        self.game_state = "playing"
        
        # Deal initial cards
        self.player_hand.append(self.deal_card())
        self.dealer_hand.append(self.deal_card())
        self.player_hand.append(self.deal_card())
        self.dealer_hand.append(self.deal_card())
        
        player_value, player_soft = self.calculate_hand_value(self.player_hand)
        dealer_value, dealer_soft = self.calculate_hand_value([self.dealer_hand[0]])  # Only show first card
        
        # Check for natural blackjack
        if player_value == 21:
            self.game_state = "player_blackjack"
        
        return {
            'player_hand': [str(card) for card in self.player_hand],
            'dealer_hand': [str(self.dealer_hand[0]), 'Hidden'],
            'player_value': player_value,
            'dealer_showing': dealer_value,
            'game_state': self.game_state,
            'can_hit': player_value < 21,
            'can_stand': True,
            'bet_amount': bet_amount
        }
    
    def hit(self) -> Dict:
        """Player hits (takes another card)"""
        if self.game_state != "playing":
            return {'error': 'Game not in playing state'}
        
        self.player_hand.append(self.deal_card())
        player_value, _ = self.calculate_hand_value(self.player_hand)
        
        if player_value > 21:
            self.game_state = "player_bust"
        elif player_value == 21:
            self.game_state = "player_21"
        
        return {
            'player_hand': [str(card) for card in self.player_hand],
            'player_value': player_value,
            'game_state': self.game_state,
            'can_hit': player_value < 21,
            'can_stand': player_value <= 21
        }
    
    def stand(self) -> GameResult:
        """Player stands, dealer plays, game ends"""
        if self.game_state not in ["playing", "player_21", "player_blackjack", "player_bust"]:
            print(f"Warning: Unexpected game state in stand(): {self.game_state}")
        
        # Set default bet amount (should ideally be passed as parameter)
        bet_amount = 1.0
        
        # Calculate player value first
        player_value, _ = self.calculate_hand_value(self.player_hand)
        
        # If player busted, no need for dealer to play
        if player_value > 21:
            dealer_value, _ = self.calculate_hand_value(self.dealer_hand)
            result_data = {
                'player_hand': [str(card) for card in self.player_hand],
                'dealer_hand': [str(card) for card in self.dealer_hand],
                'player_value': player_value,
                'dealer_value': dealer_value,
                'player_bust': True,
                'dealer_bust': False,
                'outcome': 'Player Bust - Dealer Wins'
            }
            payout = 0.0
        else:
            # Dealer plays
            dealer_value, _ = self.calculate_hand_value(self.dealer_hand)
            
            # Dealer hits on soft 17 and below
            while dealer_value < 17:
                self.dealer_hand.append(self.deal_card())
                dealer_value, is_soft = self.calculate_hand_value(self.dealer_hand)
                
                # Some casinos hit on soft 17
                if dealer_value == 17 and is_soft:
                    self.dealer_hand.append(self.deal_card())
                    dealer_value, _ = self.calculate_hand_value(self.dealer_hand)
            
            result_data = {
                'player_hand': [str(card) for card in self.player_hand],
                'dealer_hand': [str(card) for card in self.dealer_hand],
                'player_value': player_value,
                'dealer_value': dealer_value,
                'player_bust': player_value > 21,
                'dealer_bust': dealer_value > 21
            }
            
            # Calculate outcome and payout
            # Check for natural blackjack (21 on first 2 cards)
            if player_value == 21 and len(self.player_hand) == 2 and self.game_state == "player_blackjack":
                if dealer_value == 21 and len(self.dealer_hand) == 2:
                    result_data['outcome'] = 'Push - Both Blackjack'
                    payout = bet_amount  # Return bet
                else:
                    result_data['outcome'] = 'Blackjack - Player Wins'
                    payout = bet_amount * 2.5  # 3:2 payout for blackjack
            elif dealer_value > 21:
                result_data['outcome'] = 'Dealer Bust - Player Wins'
                payout = bet_amount * 2.0
            elif player_value > dealer_value:
                result_data['outcome'] = 'Player Wins'
                payout = bet_amount * 2.0
            elif dealer_value > player_value:
                result_data['outcome'] = 'Dealer Wins'
                payout = 0.0
            else:
                result_data['outcome'] = 'Push (Tie)'
                payout = bet_amount  # Return bet
        
        self.game_state = "finished"
        
        return GameResult(
            game_type=GameType.BLACKJACK,
            bet_amount=bet_amount,
            result_data=result_data,
            payout=payout,
            house_edge=self.house_edge,
            timestamp=datetime.now(),
            rng_data={'cards_remaining': len(self.deck)}
        )


class RouletteWheel:
    """
    Educational Roulette Implementation
    
    Demonstrates:
    - Probability calculations for different bet types
    - House edge mathematics
    - Multiple betting options
    """
    
    def __init__(self, wheel_type: str = "european"):
        """
        Initialize roulette wheel
        
        Args:
            wheel_type: "european" (37 numbers) or "american" (38 numbers)
        """
        self.wheel_type = wheel_type
        self.rng = CryptographicRNG()
        
        if wheel_type == "european":
            self.numbers = list(range(37))  # 0-36
            self.house_edge = 1/37  # 2.7%
        else:  # American
            self.numbers = list(range(37)) + [37]  # 0-36, 00
            self.house_edge = 2/38  # 5.26%
        
        # Define number colors (0 and 00 are green)
        self.red_numbers = [1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36]
        self.black_numbers = [2, 4, 6, 8, 10, 11, 13, 15, 17, 20, 22, 24, 26, 28, 29, 31, 33, 35]
        
        print(f"🎡 {wheel_type.title()} Roulette initialized")
        print(f"   Numbers: {len(self.numbers)}")
        print(f"   House Edge: {self.house_edge*100:.2f}%")
    
    def spin(self) -> int:
        """Spin the roulette wheel"""
        return self.rng.generate_integer_range(0, len(self.numbers) - 1)
    
    def place_bet(self, bet_type: str, bet_value, amount: float = 1.0) -> GameResult:
        """
        Place a bet and spin
        
        Args:
            bet_type: Type of bet (straight, red, black, odd, even, etc.)
            bet_value: Specific value for bet (number for straight bet, etc.)
            amount: Bet amount
            
        Returns:
            GameResult with outcome
        """
        winning_number = self.spin()
        
        # Determine if bet wins
        is_winner = self._check_bet_winner(bet_type, bet_value, winning_number)
        payout_multiplier = self._get_payout_multiplier(bet_type)
        
        payout = amount * payout_multiplier if is_winner else 0.0
        
        result_data = {
            'winning_number': winning_number,
            'bet_type': bet_type,
            'bet_value': bet_value,
            'is_winner': is_winner,
            'payout_multiplier': payout_multiplier,
            'number_color': self._get_number_color(winning_number)
        }
        
        return GameResult(
            game_type=GameType.ROULETTE,
            bet_amount=amount,
            result_data=result_data,
            payout=payout,
            house_edge=self.house_edge,
            timestamp=datetime.now(),
            rng_data={'wheel_type': self.wheel_type, 'total_numbers': len(self.numbers)}
        )
    
    def _check_bet_winner(self, bet_type: str, bet_value, winning_number: int) -> bool:
        """Check if bet wins based on winning number"""
        if bet_type == "straight":
            return winning_number == bet_value
        elif bet_type == "red":
            return winning_number in self.red_numbers
        elif bet_type == "black":
            return winning_number in self.black_numbers
        elif bet_type == "odd":
            return winning_number > 0 and winning_number % 2 == 1
        elif bet_type == "even":
            return winning_number > 0 and winning_number % 2 == 0
        elif bet_type == "low":
            return 1 <= winning_number <= 18
        elif bet_type == "high":
            return 19 <= winning_number <= 36
        elif bet_type == "first_dozen":
            return 1 <= winning_number <= 12
        elif bet_type == "second_dozen":
            return 13 <= winning_number <= 24
        elif bet_type == "third_dozen":
            return 25 <= winning_number <= 36
        
        return False
    
    def _get_payout_multiplier(self, bet_type: str) -> float:
        """Get payout multiplier for bet type (includes original bet)"""
        payouts = {
            "straight": 36,      # Single number (35:1 + original bet)
            "red": 2,           # Red/Black (1:1 + original bet)
            "black": 2,
            "odd": 2,           # Odd/Even (1:1 + original bet)
            "even": 2,
            "low": 2,           # 1-18/19-36 (1:1 + original bet)
            "high": 2,
            "first_dozen": 3,   # Dozens (2:1 + original bet)
            "second_dozen": 3,
            "third_dozen": 3
        }
        return payouts.get(bet_type, 0)
    
    def _get_number_color(self, number: int) -> str:
        """Get color of number"""
        if number == 0 or (self.wheel_type == "american" and number == 37):
            return "green"
        elif number in self.red_numbers:
            return "red"
        else:
            return "black"
    
    def calculate_bet_probability(self, bet_type: str) -> float:
        """Calculate probability of winning for bet type"""
        if bet_type == "straight":
            return 1 / len(self.numbers)
        elif bet_type in ["red", "black", "odd", "even", "low", "high"]:
            return 18 / len(self.numbers)
        elif bet_type in ["first_dozen", "second_dozen", "third_dozen"]:
            return 12 / len(self.numbers)
        
        return 0.0


def educational_demo():
    """Educational demonstration of game algorithms"""
    print("🎮 Educational Game Algorithms Demo")
    print("=" * 50)
    
    # Slot Machine Demo
    print("\n🎰 SLOT MACHINE DEMONSTRATION")
    print("-" * 30)
    
    slot = SlotMachine(rtp_percentage=95.0)
    
    print("\nSymbol Probabilities:")
    probs = slot.get_symbol_probabilities()
    for symbol, prob in probs.items():
        print(f"   {symbol}: {prob:.3f} ({prob*100:.1f}%)")
    
    print(f"\nTheoretical RTP: {slot.calculate_theoretical_rtp():.2f}%")
    
    print("\nSample Spins:")
    total_bet = 0
    total_payout = 0
    
    for i in range(5):
        result = slot.spin(bet_amount=1.0)
        symbols = result.result_data['symbols']
        payout = result.payout
        
        total_bet += result.bet_amount
        total_payout += payout
        
        print(f"   Spin {i+1}: {' '.join(symbols)} -> "
              f"${payout:.2f} {'🎉' if payout > 0 else ''}")
    
    actual_rtp = (total_payout / total_bet * 100) if total_bet > 0 else 0
    print(f"\nActual RTP (5 spins): {actual_rtp:.1f}%")
    
    # Blackjack Demo
    print("\n🃏 BLACKJACK DEMONSTRATION")
    print("-" * 30)
    
    bj = BlackjackGame()
    
    print("\nSample Game:")
    game_state = bj.start_new_game()
    print(f"   Player: {game_state['player_hand']} (Value: {game_state['player_value']})")
    print(f"   Dealer: {game_state['dealer_hand'][0]}, Hidden")
    
    # Simulate a simple game
    if game_state['player_value'] < 17:
        print("   Player hits...")
        hit_result = bj.hit()
        print(f"   New hand: {hit_result['player_hand']} (Value: {hit_result['player_value']})")
    
    print("   Player stands...")
    final_result = bj.stand()
    
    if final_result:
        print(f"   Final Player: {final_result.result_data['player_hand']} "
              f"(Value: {final_result.result_data['player_value']})")
        print(f"   Final Dealer: {final_result.result_data['dealer_hand']} "
              f"(Value: {final_result.result_data['dealer_value']})")
        print(f"   Outcome: {final_result.result_data['outcome']}")
        print(f"   Payout: ${final_result.payout:.2f}")
    
    # Roulette Demo
    print("\n🎡 ROULETTE DEMONSTRATION")
    print("-" * 30)
    
    roulette = RouletteWheel("european")
    
    print("\nBet Probabilities:")
    bet_types = ["straight", "red", "black", "odd", "even", "first_dozen"]
    for bet_type in bet_types:
        prob = roulette.calculate_bet_probability(bet_type)
        expected_return = prob * roulette._get_payout_multiplier(bet_type)
        house_edge = 1 - expected_return
        print(f"   {bet_type.replace('_', ' ').title()}: {prob:.3f} "
              f"({prob*100:.1f}%) - House Edge: {house_edge*100:.2f}%")
    
    print("\nSample Spins:")
    for bet_type in ["red", "straight"]:
        bet_value = 7 if bet_type == "straight" else None
        result = roulette.place_bet(bet_type, bet_value, amount=1.0)
        
        winning_num = result.result_data['winning_number']
        color = result.result_data['number_color']
        is_winner = result.result_data['is_winner']
        payout = result.payout
        
        print(f"   Bet: ${result.bet_amount:.2f} on {bet_type} "
              f"({bet_value if bet_value else 'N/A'})")
        print(f"   Result: {winning_num} ({color}) -> "
              f"{'WIN' if is_winner else 'LOSE'} ${payout:.2f}")


if __name__ == "__main__":
    educational_demo()
