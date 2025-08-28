"""
Educational Gaming Algorithms - Security and Fraud Detection

This module demonstrates security measures and fraud detection algorithms
used in legitimate gaming platforms to ensure fair play and detect suspicious behavior.

⚠️ EDUCATIONAL PURPOSE ONLY ⚠️
"""

import time
import hashlib
import hmac
from typing import List, Dict, Tuple, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import numpy as np
from collections import defaultdict, deque
import json


class SecurityLevel(Enum):
    """Security alert levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class FraudType(Enum):
    """Types of fraud patterns"""
    RAPID_BETTING = "rapid_betting"
    PATTERN_BETTING = "pattern_betting"
    WIN_RATE_ANOMALY = "win_rate_anomaly"
    ACCOUNT_SHARING = "account_sharing"
    BONUS_ABUSE = "bonus_abuse"
    COLLUSION = "collusion"
    SYSTEM_MANIPULATION = "system_manipulation"


@dataclass
class SecurityAlert:
    """Container for security alerts"""
    alert_id: str
    user_id: str
    fraud_type: FraudType
    security_level: SecurityLevel
    confidence_score: float
    timestamp: datetime
    details: Dict[str, Any]
    recommended_action: str


@dataclass
class BettingPattern:
    """Container for betting pattern analysis"""
    user_id: str
    bet_amounts: List[float] = field(default_factory=list)
    bet_times: List[datetime] = field(default_factory=list)
    win_results: List[bool] = field(default_factory=list)
    games_played: List[str] = field(default_factory=list)
    ip_addresses: List[str] = field(default_factory=list)


class CryptographicSecurity:
    """
    Educational demonstration of cryptographic security measures
    used in legitimate gaming platforms.
    """
    
    def __init__(self, secret_key: str = None):
        """
        Initialize cryptographic security system
        
        Args:
            secret_key: Secret key for HMAC operations
        """
        self.secret_key = secret_key or self._generate_secret_key()
        self.nonce_counter = 0
        self.used_nonces = set()
    
    def _generate_secret_key(self) -> str:
        """Generate cryptographically secure secret key"""
        import secrets
        return secrets.token_hex(32)
    
    def generate_secure_session_token(self, user_id: str) -> Tuple[str, str]:
        """
        Generate secure session token with HMAC
        
        Args:
            user_id: User identifier
            
        Returns:
            Tuple of (token, verification_hash)
        """
        timestamp = str(int(time.time()))
        nonce = str(self.nonce_counter)
        self.nonce_counter += 1
        
        # Create token payload
        payload = f"{user_id}:{timestamp}:{nonce}"
        
        # Generate HMAC signature
        signature = hmac.new(
            self.secret_key.encode(),
            payload.encode(),
            hashlib.sha256
        ).hexdigest()
        
        # Combine payload and signature
        token = f"{payload}:{signature}"
        
        # Create verification hash
        verification_hash = hashlib.sha256(token.encode()).hexdigest()
        
        return token, verification_hash
    
    def verify_session_token(self, token: str, user_id: str) -> bool:
        """
        Verify session token authenticity
        
        Args:
            token: Session token to verify
            user_id: Expected user ID
            
        Returns:
            True if token is valid, False otherwise
        """
        try:
            parts = token.split(':')
            if len(parts) != 4:
                return False
            
            token_user_id, timestamp, nonce, signature = parts
            
            # Check user ID match
            if token_user_id != user_id:
                return False
            
            # Check token age (expire after 1 hour)
            token_time = int(timestamp)
            current_time = int(time.time())
            if current_time - token_time > 3600:  # 1 hour
                return False
            
            # Verify HMAC signature
            payload = f"{token_user_id}:{timestamp}:{nonce}"
            expected_signature = hmac.new(
                self.secret_key.encode(),
                payload.encode(),
                hashlib.sha256
            ).hexdigest()
            
            return hmac.compare_digest(signature, expected_signature)
            
        except (ValueError, IndexError):
            return False
    
    def hash_sensitive_data(self, data: str, salt: str = None) -> Tuple[str, str]:
        """
        Hash sensitive data with salt
        
        Args:
            data: Sensitive data to hash
            salt: Optional salt (generated if not provided)
            
        Returns:
            Tuple of (hash, salt)
        """
        if salt is None:
            import secrets
            salt = secrets.token_hex(16)
        
        # Use PBKDF2 for key derivation
        import hashlib
        hash_result = hashlib.pbkdf2_hmac(
            'sha256',
            data.encode(),
            salt.encode(),
            100000  # 100,000 iterations
        ).hex()
        
        return hash_result, salt
    
    def verify_data_integrity(self, data: str, expected_hash: str, salt: str) -> bool:
        """
        Verify data integrity using hash comparison
        
        Args:
            data: Data to verify
            expected_hash: Expected hash value
            salt: Salt used in original hash
            
        Returns:
            True if data is intact, False otherwise
        """
        calculated_hash, _ = self.hash_sensitive_data(data, salt)
        return hmac.compare_digest(calculated_hash, expected_hash)


class FraudDetectionEngine:
    """
    Educational fraud detection engine demonstrating various
    algorithms used to detect suspicious behavior in gaming systems.
    """
    
    def __init__(self):
        """Initialize fraud detection engine"""
        self.user_patterns = {}  # user_id -> BettingPattern
        self.alerts = []
        self.thresholds = {
            'rapid_betting_threshold': 10,  # Bets per minute
            'win_rate_upper_bound': 0.7,    # Suspiciously high win rate
            'win_rate_lower_bound': 0.1,    # Suspiciously low win rate
            'pattern_similarity_threshold': 0.8,  # Pattern similarity score
            'max_consecutive_wins': 15,     # Maximum consecutive wins
            'ip_change_threshold': 5,       # IP changes per session
        }
    
    def record_betting_event(
        self,
        user_id: str,
        bet_amount: float,
        win_result: bool,
        game_type: str,
        ip_address: str
    ) -> List[SecurityAlert]:
        """
        Record a betting event and analyze for fraud patterns
        
        Args:
            user_id: User identifier
            bet_amount: Amount wagered
            win_result: Whether the bet won
            game_type: Type of game played
            ip_address: User's IP address
            
        Returns:
            List of security alerts generated
        """
        current_time = datetime.now()
        
        # Initialize or update user pattern
        if user_id not in self.user_patterns:
            self.user_patterns[user_id] = BettingPattern(user_id=user_id)
        
        pattern = self.user_patterns[user_id]
        pattern.bet_amounts.append(bet_amount)
        pattern.bet_times.append(current_time)
        pattern.win_results.append(win_result)
        pattern.games_played.append(game_type)
        pattern.ip_addresses.append(ip_address)
        
        # Keep only recent data (last 24 hours)
        self._cleanup_old_data(pattern)
        
        # Run fraud detection algorithms
        alerts = []
        alerts.extend(self._detect_rapid_betting(user_id, pattern))
        alerts.extend(self._detect_win_rate_anomalies(user_id, pattern))
        alerts.extend(self._detect_betting_patterns(user_id, pattern))
        alerts.extend(self._detect_ip_anomalies(user_id, pattern))
        alerts.extend(self._detect_martingale_system(user_id, pattern))
        
        # Store alerts
        self.alerts.extend(alerts)
        
        return alerts
    
    def _cleanup_old_data(self, pattern: BettingPattern):
        """Remove data older than 24 hours"""
        cutoff_time = datetime.now() - timedelta(hours=24)
        
        # Find indices to keep
        keep_indices = [
            i for i, bet_time in enumerate(pattern.bet_times)
            if bet_time >= cutoff_time
        ]
        
        # Filter all lists
        pattern.bet_amounts = [pattern.bet_amounts[i] for i in keep_indices]
        pattern.bet_times = [pattern.bet_times[i] for i in keep_indices]
        pattern.win_results = [pattern.win_results[i] for i in keep_indices]
        pattern.games_played = [pattern.games_played[i] for i in keep_indices]
        pattern.ip_addresses = [pattern.ip_addresses[i] for i in keep_indices]
    
    def _detect_rapid_betting(self, user_id: str, pattern: BettingPattern) -> List[SecurityAlert]:
        """Detect rapid betting patterns (potential bot behavior)"""
        alerts = []
        
        if len(pattern.bet_times) < 10:
            return alerts
        
        # Check betting frequency in last 10 minutes
        recent_cutoff = datetime.now() - timedelta(minutes=10)
        recent_bets = [t for t in pattern.bet_times if t >= recent_cutoff]
        
        if len(recent_bets) > self.thresholds['rapid_betting_threshold']:
            # Calculate average interval
            intervals = []
            for i in range(1, len(recent_bets)):
                interval = (recent_bets[i] - recent_bets[i-1]).total_seconds()
                intervals.append(interval)
            
            avg_interval = np.mean(intervals) if intervals else 0
            std_interval = np.std(intervals) if len(intervals) > 1 else 0
            
            # Very consistent timing suggests bot
            if std_interval < 1.0 and avg_interval < 5.0:
                confidence = min(0.95, len(recent_bets) / 20.0)
                
                alert = SecurityAlert(
                    alert_id=self._generate_alert_id(),
                    user_id=user_id,
                    fraud_type=FraudType.RAPID_BETTING,
                    security_level=SecurityLevel.HIGH,
                    confidence_score=confidence,
                    timestamp=datetime.now(),
                    details={
                        'bets_in_10_min': len(recent_bets),
                        'avg_interval_seconds': avg_interval,
                        'std_interval': std_interval,
                        'threshold': self.thresholds['rapid_betting_threshold']
                    },
                    recommended_action="Implement CAPTCHA challenge or temporary account review"
                )
                alerts.append(alert)
        
        return alerts
    
    def _detect_win_rate_anomalies(self, user_id: str, pattern: BettingPattern) -> List[SecurityAlert]:
        """Detect anomalous win rates"""
        alerts = []
        
        if len(pattern.win_results) < 50:  # Need sufficient sample size
            return alerts
        
        win_rate = sum(pattern.win_results) / len(pattern.win_results)
        sample_size = len(pattern.win_results)
        
        # Check for suspiciously high win rate
        if win_rate > self.thresholds['win_rate_upper_bound']:
            # Calculate statistical significance
            expected_rate = 0.45  # Typical game win rate
            std_error = np.sqrt(expected_rate * (1 - expected_rate) / sample_size)
            z_score = (win_rate - expected_rate) / std_error
            
            if z_score > 2.58:  # 99% confidence level
                confidence = min(0.99, z_score / 5.0)
                
                alert = SecurityAlert(
                    alert_id=self._generate_alert_id(),
                    user_id=user_id,
                    fraud_type=FraudType.WIN_RATE_ANOMALY,
                    security_level=SecurityLevel.CRITICAL,
                    confidence_score=confidence,
                    timestamp=datetime.now(),
                    details={
                        'win_rate': win_rate,
                        'sample_size': sample_size,
                        'z_score': z_score,
                        'expected_rate': expected_rate
                    },
                    recommended_action="Immediate account investigation and game logs review"
                )
                alerts.append(alert)
        
        return alerts
    
    def _detect_betting_patterns(self, user_id: str, pattern: BettingPattern) -> List[SecurityAlert]:
        """Detect systematic betting patterns"""
        alerts = []
        
        if len(pattern.bet_amounts) < 20:
            return alerts
        
        # Check for repetitive betting amounts
        unique_amounts = len(set(pattern.bet_amounts))
        total_bets = len(pattern.bet_amounts)
        
        if unique_amounts / total_bets < 0.1:  # Less than 10% unique amounts
            confidence = 1.0 - (unique_amounts / total_bets)
            
            alert = SecurityAlert(
                alert_id=self._generate_alert_id(),
                user_id=user_id,
                fraud_type=FraudType.PATTERN_BETTING,
                security_level=SecurityLevel.MEDIUM,
                confidence_score=confidence,
                timestamp=datetime.now(),
                details={
                    'unique_amounts': unique_amounts,
                    'total_bets': total_bets,
                    'uniqueness_ratio': unique_amounts / total_bets,
                    'most_common_amount': max(set(pattern.bet_amounts), 
                                            key=pattern.bet_amounts.count)
                },
                recommended_action="Monitor for additional pattern indicators"
            )
            alerts.append(alert)
        
        return alerts
    
    def _detect_ip_anomalies(self, user_id: str, pattern: BettingPattern) -> List[SecurityAlert]:
        """Detect suspicious IP address changes"""
        alerts = []
        
        if len(pattern.ip_addresses) < 10:
            return alerts
        
        # Count unique IPs in recent session
        recent_cutoff = datetime.now() - timedelta(hours=1)
        recent_indices = [
            i for i, bet_time in enumerate(pattern.bet_times)
            if bet_time >= recent_cutoff
        ]
        
        if recent_indices:
            recent_ips = [pattern.ip_addresses[i] for i in recent_indices]
            unique_ips = len(set(recent_ips))
            
            if unique_ips > self.thresholds['ip_change_threshold']:
                confidence = min(0.9, unique_ips / 10.0)
                
                alert = SecurityAlert(
                    alert_id=self._generate_alert_id(),
                    user_id=user_id,
                    fraud_type=FraudType.ACCOUNT_SHARING,
                    security_level=SecurityLevel.HIGH,
                    confidence_score=confidence,
                    timestamp=datetime.now(),
                    details={
                        'unique_ips_last_hour': unique_ips,
                        'total_bets_last_hour': len(recent_indices),
                        'threshold': self.thresholds['ip_change_threshold'],
                        'ip_list': list(set(recent_ips))
                    },
                    recommended_action="Require additional authentication or account verification"
                )
                alerts.append(alert)
        
        return alerts
    
    def _detect_martingale_system(self, user_id: str, pattern: BettingPattern) -> List[SecurityAlert]:
        """Detect Martingale betting system usage"""
        alerts = []
        
        if len(pattern.bet_amounts) < 10:
            return alerts
        
        # Look for doubling pattern after losses
        martingale_sequences = 0
        i = 0
        
        while i < len(pattern.bet_amounts) - 2:
            if (not pattern.win_results[i] and  # Loss
                pattern.bet_amounts[i+1] >= pattern.bet_amounts[i] * 1.8):  # ~Double bet
                
                # Check if this continues
                sequence_length = 1
                j = i + 1
                
                while (j < len(pattern.bet_amounts) - 1 and
                       not pattern.win_results[j] and
                       pattern.bet_amounts[j+1] >= pattern.bet_amounts[j] * 1.8):
                    sequence_length += 1
                    j += 1
                
                if sequence_length >= 3:  # At least 3 consecutive doublings
                    martingale_sequences += 1
                
                i = j
            else:
                i += 1
        
        if martingale_sequences >= 2:
            confidence = min(0.8, martingale_sequences / 5.0)
            
            alert = SecurityAlert(
                alert_id=self._generate_alert_id(),
                user_id=user_id,
                fraud_type=FraudType.PATTERN_BETTING,
                security_level=SecurityLevel.MEDIUM,
                confidence_score=confidence,
                timestamp=datetime.now(),
                details={
                    'martingale_sequences': martingale_sequences,
                    'pattern_type': 'Martingale System',
                    'risk_level': 'High betting progression detected'
                },
                recommended_action="Monitor for excessive risk-taking behavior"
            )
            alerts.append(alert)
        
        return alerts
    
    def _generate_alert_id(self) -> str:
        """Generate unique alert ID"""
        timestamp = str(int(time.time() * 1000))
        return f"ALERT_{timestamp}_{len(self.alerts)}"
    
    def get_user_risk_score(self, user_id: str) -> float:
        """
        Calculate overall risk score for user
        
        Args:
            user_id: User identifier
            
        Returns:
            Risk score from 0.0 (low risk) to 1.0 (high risk)
        """
        if user_id not in self.user_patterns:
            return 0.0
        
        # Get recent alerts for this user
        recent_cutoff = datetime.now() - timedelta(hours=24)
        user_alerts = [
            alert for alert in self.alerts
            if alert.user_id == user_id and alert.timestamp >= recent_cutoff
        ]
        
        if not user_alerts:
            return 0.0
        
        # Calculate weighted risk score
        risk_score = 0.0
        for alert in user_alerts:
            weight = {
                SecurityLevel.LOW: 0.1,
                SecurityLevel.MEDIUM: 0.3,
                SecurityLevel.HIGH: 0.6,
                SecurityLevel.CRITICAL: 1.0
            }.get(alert.security_level, 0.0)
            
            risk_score += alert.confidence_score * weight
        
        # Normalize to 0-1 range
        return min(1.0, risk_score / 3.0)
    
    def generate_risk_report(self, user_id: str) -> Dict:
        """Generate comprehensive risk report for user"""
        if user_id not in self.user_patterns:
            return {'error': 'User not found'}
        
        pattern = self.user_patterns[user_id]
        recent_cutoff = datetime.now() - timedelta(hours=24)
        
        # Calculate metrics
        total_bets = len(pattern.bet_amounts)
        total_wagered = sum(pattern.bet_amounts)
        win_rate = sum(pattern.win_results) / len(pattern.win_results) if pattern.win_results else 0
        avg_bet = np.mean(pattern.bet_amounts) if pattern.bet_amounts else 0
        
        # Recent activity
        recent_indices = [
            i for i, bet_time in enumerate(pattern.bet_times)
            if bet_time >= recent_cutoff
        ]
        recent_bets = len(recent_indices)
        
        # Alerts summary
        user_alerts = [
            alert for alert in self.alerts
            if alert.user_id == user_id and alert.timestamp >= recent_cutoff
        ]
        
        alert_summary = defaultdict(int)
        for alert in user_alerts:
            alert_summary[alert.fraud_type.value] += 1
        
        return {
            'user_id': user_id,
            'risk_score': self.get_user_risk_score(user_id),
            'activity_summary': {
                'total_bets': total_bets,
                'total_wagered': total_wagered,
                'win_rate': win_rate,
                'average_bet': avg_bet,
                'recent_bets_24h': recent_bets
            },
            'pattern_analysis': {
                'unique_bet_amounts': len(set(pattern.bet_amounts)),
                'unique_ip_addresses': len(set(pattern.ip_addresses)),
                'games_played': len(set(pattern.games_played)),
                'betting_frequency': recent_bets / 24 if recent_bets > 0 else 0
            },
            'alerts_24h': {
                'total_alerts': len(user_alerts),
                'by_type': dict(alert_summary),
                'highest_severity': max([alert.security_level.value for alert in user_alerts], 
                                      default='none')
            },
            'recommendations': self._generate_recommendations(user_alerts)
        }
    
    def _generate_recommendations(self, alerts: List[SecurityAlert]) -> List[str]:
        """Generate recommendations based on user alerts"""
        recommendations = []
        
        if not alerts:
            return ["Continue normal monitoring"]
        
        # Count alert types
        alert_types = defaultdict(int)
        max_severity = SecurityLevel.LOW
        
        for alert in alerts:
            alert_types[alert.fraud_type] += 1
            if alert.security_level.value > max_severity.value:
                max_severity = alert.security_level
        
        # Generate specific recommendations
        if FraudType.RAPID_BETTING in alert_types:
            recommendations.append("Implement rate limiting or CAPTCHA challenges")
        
        if FraudType.WIN_RATE_ANOMALY in alert_types:
            recommendations.append("Investigate game logs and conduct manual review")
        
        if FraudType.ACCOUNT_SHARING in alert_types:
            recommendations.append("Require additional identity verification")
        
        if FraudType.PATTERN_BETTING in alert_types:
            recommendations.append("Monitor for systematic betting strategies")
        
        if max_severity == SecurityLevel.CRITICAL:
            recommendations.append("Consider temporary account suspension pending investigation")
        elif max_severity == SecurityLevel.HIGH:
            recommendations.append("Increase monitoring frequency and manual oversight")
        
        return recommendations


def educational_demo():
    """Educational demonstration of security and fraud detection"""
    print("🔒 Educational Security & Fraud Detection Demo")
    print("=" * 50)
    
    # Cryptographic Security Demo
    print("\n🔐 CRYPTOGRAPHIC SECURITY")
    print("-" * 30)
    
    crypto = CryptographicSecurity()
    
    # Session token demo
    user_id = "user_123"
    token, verification = crypto.generate_secure_session_token(user_id)
    print(f"Generated session token: {token[:50]}...")
    print(f"Verification hash: {verification[:32]}...")
    
    # Verify token
    is_valid = crypto.verify_session_token(token, user_id)
    print(f"Token verification: {'✓ Valid' if is_valid else '✗ Invalid'}")
    
    # Data hashing demo
    sensitive_data = "user_password_123"
    data_hash, salt = crypto.hash_sensitive_data(sensitive_data)
    print(f"Data hash: {data_hash[:32]}...")
    print(f"Salt: {salt}")
    
    # Verify data integrity
    is_intact = crypto.verify_data_integrity(sensitive_data, data_hash, salt)
    print(f"Data integrity: {'✓ Intact' if is_intact else '✗ Compromised'}")
    
    # Fraud Detection Demo
    print("\n🚨 FRAUD DETECTION ENGINE")
    print("-" * 30)
    
    fraud_detector = FraudDetectionEngine()
    
    # Simulate normal user behavior
    print("\nSimulating normal user behavior...")
    normal_user = "normal_user_456"
    rng = np.random.default_rng(42)  # Use modern numpy RNG
    
    for i in range(20):
        fraud_detector.record_betting_event(
            user_id=normal_user,
            bet_amount=rng.uniform(1, 50),
            win_result=rng.random() < 0.45,  # 45% win rate
            game_type="slot_machine",
            ip_address="192.168.1.100"
        )
        time.sleep(0.1)  # Small delay
    
    normal_risk = fraud_detector.get_user_risk_score(normal_user)
    print(f"Normal user risk score: {normal_risk:.3f}")
    
    # Simulate suspicious user behavior
    print("\nSimulating suspicious user behavior...")
    suspicious_user = "suspicious_user_789"
    
    # Rapid betting pattern
    for i in range(30):
        alerts = fraud_detector.record_betting_event(
            user_id=suspicious_user,
            bet_amount=10.0,  # Same amount every time
            win_result=rng.random() < 0.75,  # Suspiciously high win rate
            game_type="blackjack",
            ip_address=f"192.168.1.{100 + (i % 10)}"  # Changing IPs
        )
        
        if alerts:
            for alert in alerts:
                print(f"🚨 ALERT: {alert.fraud_type.value} - "
                      f"{alert.security_level.value.upper()} "
                      f"(Confidence: {alert.confidence_score:.2f})")
    
    suspicious_risk = fraud_detector.get_user_risk_score(suspicious_user)
    print(f"Suspicious user risk score: {suspicious_risk:.3f}")
    
    # Generate risk report
    print("\nGenerating detailed risk report...")
    risk_report = fraud_detector.generate_risk_report(suspicious_user)
    
    print(f"\nRisk Report for {suspicious_user}:")
    print(f"   Overall Risk Score: {risk_report['risk_score']:.3f}")
    print(f"   Total Bets: {risk_report['activity_summary']['total_bets']}")
    print(f"   Win Rate: {risk_report['activity_summary']['win_rate']:.2f}")
    print(f"   Total Alerts: {risk_report['alerts_24h']['total_alerts']}")
    print(f"   Highest Severity: {risk_report['alerts_24h']['highest_severity']}")
    
    print("\nRecommendations:")
    for i, rec in enumerate(risk_report['recommendations'], 1):
        print(f"   {i}. {rec}")
    
    print("\n" + "=" * 50)
    print("🎓 Educational Notes:")
    print("• Legitimate platforms use multiple detection layers")
    print("• Human oversight is crucial for complex cases")
    print("• Privacy and data protection must be maintained")
    print("• False positives require careful handling")
    print("• Regulatory compliance is mandatory")


if __name__ == "__main__":
    educational_demo()
