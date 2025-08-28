"""
Educational Gaming Algorithms - Database Models

This module defines database models for educational demonstration
of gaming system data structures and relationships.

⚠️ EDUCATIONAL PURPOSE ONLY ⚠️
"""

from sqlalchemy import (
    create_engine, Column, Integer, String, Float, DateTime, 
    Boolean, Text, ForeignKey, Index, CheckConstraint
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from sqlalchemy.sql import func
from datetime import datetime, timedelta
from typing import Optional


# Constants
USERS_TABLE_REF = 'users.id'

Base = declarative_base()


class User(Base):
    """
    Educational user model demonstrating typical gaming platform user data
    
    Note: In production, additional fields would include:
    - KYC (Know Your Customer) verification status
    - Document verification
    - Deposit/withdrawal methods
    - Compliance flags
    - Jurisdiction restrictions
    """
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)  # Always hash passwords!
    salt = Column(String(32), nullable=False)
    
    # Profile information
    first_name = Column(String(50))
    last_name = Column(String(50))
    date_of_birth = Column(DateTime)  # Age verification crucial for gambling
    country = Column(String(3))  # ISO country code for jurisdiction checks
    
    # Account status
    is_active = Column(Boolean, default=True, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)
    is_restricted = Column(Boolean, default=False, nullable=False)
    
    # Financial information
    balance = Column(Float, default=0.0, nullable=False)
    total_deposited = Column(Float, default=0.0, nullable=False)
    total_withdrawn = Column(Float, default=0.0, nullable=False)
    
    # Responsible gaming
    daily_limit = Column(Float, default=None)  # Daily spending limit
    session_limit_minutes = Column(Integer, default=None)  # Session time limit
    cooling_off_until = Column(DateTime, default=None)  # Temporary restriction
    self_excluded_until = Column(DateTime, default=None)  # Self-exclusion period
    
    # Audit fields
    created_at = Column(DateTime, default=func.now(), nullable=False)
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    last_login = Column(DateTime)
    last_activity = Column(DateTime)
    
    # Relationships
    game_sessions = relationship("GameSession", back_populates="user")
    transactions = relationship("Transaction", back_populates="user")
    security_alerts = relationship("SecurityAlert", back_populates="user")
    
    # Constraints
    __table_args__ = (
        CheckConstraint('balance >= 0', name='positive_balance'),
        CheckConstraint('total_deposited >= 0', name='positive_deposits'),
        CheckConstraint('total_withdrawn >= 0', name='positive_withdrawals'),
        Index('idx_user_status', 'is_active', 'is_verified', 'is_restricted'),
    )
    
    def __repr__(self):
        return f"<User(id={self.id}, username='{self.username}', balance={self.balance})>"


class GameSession(Base):
    """
    Educational game session model demonstrating game outcome tracking
    
    Critical for:
    - Audit trails
    - Fraud detection
    - RTP verification
    - Regulatory compliance
    """
    __tablename__ = 'game_sessions'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False, index=True)
    
    # Game information
    game_type = Column(String(50), nullable=False, index=True)
    game_variant = Column(String(50))  # e.g., "european_roulette", "blackjack_standard"
    
    # Betting information
    bet_amount = Column(Float, nullable=False)
    bet_type = Column(String(50))  # e.g., "straight", "red", "hit", "stand"
    bet_data = Column(Text)  # JSON string with additional bet details
    
    # Game outcome
    result_data = Column(Text, nullable=False)  # JSON string with complete game result
    payout_amount = Column(Float, nullable=False, default=0.0)
    net_result = Column(Float, nullable=False)  # payout - bet_amount
    
    # Provably fair data
    server_seed = Column(String(64))
    client_seed = Column(String(64))
    nonce = Column(Integer)
    
    # Session context
    session_id = Column(String(36), index=True)  # UUID for session grouping
    ip_address = Column(String(45))  # IPv4 or IPv6
    user_agent = Column(String(500))
    
    # Timing
    started_at = Column(DateTime, default=func.now(), nullable=False)
    completed_at = Column(DateTime)
    duration_seconds = Column(Float)
    
    # Audit and compliance
    house_edge = Column(Float)  # Theoretical house edge for this game type
    rtp_contribution = Column(Float)  # This session's contribution to RTP
    
    # Relationships
    user = relationship("User", back_populates="game_sessions")
    
    # Constraints
    __table_args__ = (
        CheckConstraint('bet_amount > 0', name='positive_bet'),
        CheckConstraint('payout_amount >= 0', name='non_negative_payout'),
        Index('idx_game_session_time', 'started_at', 'game_type'),
        Index('idx_game_session_user_time', 'user_id', 'started_at'),
    )
    
    def __repr__(self):
        return f"<GameSession(id={self.id}, user_id={self.user_id}, " \
               f"game_type='{self.game_type}', bet={self.bet_amount}, payout={self.payout_amount})>"


class Transaction(Base):
    """
    Educational transaction model for financial operations
    
    Essential for:
    - Financial audit trails
    - Anti-money laundering (AML) compliance
    - Dispute resolution
    - Tax reporting
    """
    __tablename__ = 'transactions'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False, index=True)
    
    # Transaction details
    transaction_type = Column(String(20), nullable=False, index=True)  # deposit, withdrawal, bet, payout
    amount = Column(Float, nullable=False)
    currency = Column(String(3), default='USD', nullable=False)  # ISO currency code
    
    # Status tracking
    status = Column(String(20), default='pending', nullable=False, index=True)  # pending, completed, failed, cancelled
    
    # External references
    external_transaction_id = Column(String(100), index=True)  # Payment processor reference
    payment_method = Column(String(50))  # credit_card, bank_transfer, crypto, etc.
    
    # Balances (for audit)
    balance_before = Column(Float, nullable=False)
    balance_after = Column(Float, nullable=False)
    
    # Additional data
    metadata = Column(Text)  # JSON string with additional transaction details
    
    # Timing
    created_at = Column(DateTime, default=func.now(), nullable=False)
    processed_at = Column(DateTime)
    
    # Compliance fields
    aml_checked = Column(Boolean, default=False, nullable=False)
    aml_score = Column(Float)  # Risk score from AML system
    requires_manual_review = Column(Boolean, default=False, nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="transactions")
    
    # Constraints
    __table_args__ = (
        CheckConstraint('amount > 0', name='positive_amount'),
        CheckConstraint('balance_before >= 0', name='non_negative_balance_before'),
        CheckConstraint('balance_after >= 0', name='non_negative_balance_after'),
        Index('idx_transaction_user_type', 'user_id', 'transaction_type'),
        Index('idx_transaction_status_time', 'status', 'created_at'),
    )
    
    def __repr__(self):
        return f"<Transaction(id={self.id}, user_id={self.user_id}, " \
               f"type='{self.transaction_type}', amount={self.amount}, status='{self.status}')>"


class SecurityAlert(Base):
    """
    Educational security alert model for fraud detection system
    
    Used for:
    - Fraud pattern detection
    - Risk assessment
    - Compliance monitoring
    - Incident response
    """
    __tablename__ = 'security_alerts'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False, index=True)
    
    # Alert classification
    alert_type = Column(String(50), nullable=False, index=True)  # fraud_type enum values
    severity_level = Column(String(20), nullable=False, index=True)  # low, medium, high, critical
    confidence_score = Column(Float, nullable=False)  # 0.0 to 1.0
    
    # Alert details
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    evidence_data = Column(Text)  # JSON string with supporting evidence
    
    # Status tracking
    status = Column(String(20), default='open', nullable=False, index=True)  # open, investigating, resolved, false_positive
    assigned_to = Column(String(50))  # Staff member investigating
    resolution_notes = Column(Text)
    
    # Timing
    detected_at = Column(DateTime, default=func.now(), nullable=False)
    acknowledged_at = Column(DateTime)
    resolved_at = Column(DateTime)
    
    # Action taken
    automatic_action = Column(String(50))  # account_locked, transaction_blocked, etc.
    manual_action_required = Column(Boolean, default=False, nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="security_alerts")
    
    # Constraints
    __table_args__ = (
        CheckConstraint('confidence_score >= 0 AND confidence_score <= 1', 
                       name='valid_confidence_score'),
        Index('idx_alert_severity_time', 'severity_level', 'detected_at'),
        Index('idx_alert_status_assigned', 'status', 'assigned_to'),
    )
    
    def __repr__(self):
        return f"<SecurityAlert(id={self.id}, user_id={self.user_id}, " \
               f"type='{self.alert_type}', severity='{self.severity_level}')>"


class GameStatistics(Base):
    """
    Educational game statistics model for RTP tracking and analysis
    
    Used for:
    - RTP verification
    - Game balance analysis
    - Regulatory reporting
    - Performance monitoring
    """
    __tablename__ = 'game_statistics'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    
    # Game identification
    game_type = Column(String(50), nullable=False, index=True)
    game_variant = Column(String(50), index=True)
    
    # Time period
    period_start = Column(DateTime, nullable=False)
    period_end = Column(DateTime, nullable=False)
    
    # Volume statistics
    total_sessions = Column(Integer, nullable=False, default=0)
    unique_players = Column(Integer, nullable=False, default=0)
    total_bet_amount = Column(Float, nullable=False, default=0.0)
    total_payout_amount = Column(Float, nullable=False, default=0.0)
    
    # Performance metrics
    actual_rtp = Column(Float, nullable=False)  # Actual return to player
    theoretical_rtp = Column(Float, nullable=False)  # Expected return to player
    house_edge = Column(Float, nullable=False)
    variance = Column(Float)
    
    # Additional metrics
    avg_bet_size = Column(Float)
    max_payout = Column(Float)
    sessions_with_win = Column(Integer, default=0)
    
    # Audit
    calculated_at = Column(DateTime, default=func.now(), nullable=False)
    
    # Constraints
    __table_args__ = (
        CheckConstraint('total_sessions >= 0', name='non_negative_sessions'),
        CheckConstraint('total_bet_amount >= 0', name='non_negative_bets'),
        CheckConstraint('total_payout_amount >= 0', name='non_negative_payouts'),
        CheckConstraint('actual_rtp >= 0 AND actual_rtp <= 2', name='valid_rtp'),
        Index('idx_game_stats_type_period', 'game_type', 'period_start', 'period_end'),
    )
    
    def __repr__(self):
        return f"<GameStatistics(game_type='{self.game_type}', " \
               f"rtp={self.actual_rtp:.4f}, sessions={self.total_sessions})>"


class EducationalDatabase:
    """
    Educational database management class
    
    Demonstrates proper database setup, connection management,
    and basic operations for gaming systems.
    """
    
    def __init__(self, database_url: str = "sqlite:///educational_gaming.db"):
        """
        Initialize database connection
        
        Args:
            database_url: SQLAlchemy database URL
        """
        self.database_url = database_url
        self.engine = create_engine(
            database_url,
            echo=False,  # Set to True for SQL debugging
            pool_pre_ping=True  # Verify connections before use
        )
        self.session_local = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=self.engine
        )
        
        # Create all tables
        self.create_tables()
        
        print(f"📊 Educational database initialized: {database_url}")
    
    def create_tables(self):
        """Create all database tables"""
        Base.metadata.create_all(bind=self.engine)
        print("✅ Database tables created successfully")
    
    def get_session(self):
        """Get database session (context manager)"""
        session = self.session_local()
        try:
            yield session
        finally:
            session.close()
    
    def create_sample_data(self):
        """Create sample data for educational purposes"""
        session = self.session_local()
        
        try:
            # Create sample user
            from ..security.fraud_detection import CryptographicSecurity
            crypto = CryptographicSecurity()
            
            password_hash, salt = crypto.hash_sensitive_data("sample_password_123")
            
            sample_user = User(
                username="educational_user",
                email="user@example.com",
                password_hash=password_hash,
                salt=salt,
                first_name="John",
                last_name="Doe",
                date_of_birth=datetime(1990, 1, 1),
                country="USA",
                is_verified=True,
                balance=1000.0,
                daily_limit=500.0
            )
            
            session.add(sample_user)
            session.commit()
            
            # Create sample game session
            sample_session = GameSession(
                user_id=sample_user.id,
                game_type="slot_machine",
                game_variant="classic_slots",
                bet_amount=10.0,
                bet_type="spin",
                result_data='{"symbols": ["🍒", "🍒", "🍒"], "winning": true}',
                payout_amount=50.0,
                net_result=40.0,
                server_seed="abc123",
                client_seed="def456",
                nonce=1,
                ip_address="192.168.1.100",
                house_edge=0.05,
                rtp_contribution=0.95
            )
            
            session.add(sample_session)
            session.commit()
            
            print("✅ Sample data created successfully")
            
        except Exception as e:
            session.rollback()
            print(f"❌ Error creating sample data: {e}")
        
        finally:
            session.close()
    
    def get_user_statistics(self, user_id: int) -> dict:
        """Get comprehensive statistics for a user"""
        session = self.session_local()
        
        try:
            # Get user
            user = session.query(User).filter(User.id == user_id).first()
            if not user:
                return {'error': 'User not found'}
            
            # Get game sessions
            sessions = session.query(GameSession).filter(
                GameSession.user_id == user_id
            ).all()
            
            # Calculate statistics
            total_sessions = len(sessions)
            total_wagered = sum(s.bet_amount for s in sessions)
            total_won = sum(s.payout_amount for s in sessions)
            net_result = sum(s.net_result for s in sessions)
            
            # Get recent alerts
            recent_alerts = session.query(SecurityAlert).filter(
                SecurityAlert.user_id == user_id,
                SecurityAlert.detected_at >= datetime.now() - timedelta(days=30)
            ).count()
            
            return {
                'user_id': user_id,
                'username': user.username,
                'account_status': {
                    'is_active': user.is_active,
                    'is_verified': user.is_verified,
                    'is_restricted': user.is_restricted
                },
                'financial_summary': {
                    'current_balance': user.balance,
                    'total_deposited': user.total_deposited,
                    'total_withdrawn': user.total_withdrawn,
                    'lifetime_wagered': total_wagered,
                    'lifetime_won': total_won,
                    'net_result': net_result
                },
                'gaming_activity': {
                    'total_sessions': total_sessions,
                    'average_bet': total_wagered / total_sessions if total_sessions > 0 else 0,
                    'win_rate': sum(1 for s in sessions if s.net_result > 0) / total_sessions if total_sessions > 0 else 0
                },
                'security': {
                    'recent_alerts_30d': recent_alerts,
                    'last_activity': user.last_activity
                },
                'responsible_gaming': {
                    'daily_limit': user.daily_limit,
                    'session_limit_minutes': user.session_limit_minutes,
                    'cooling_off_until': user.cooling_off_until,
                    'self_excluded_until': user.self_excluded_until
                }
            }
            
        finally:
            session.close()


def educational_demo():
    """Educational demonstration of database models and operations"""
    print("🗄️ Educational Database Models Demo")
    print("=" * 50)
    
    # Initialize database
    db = EducationalDatabase()
    
    # Create sample data
    print("\n📝 Creating sample data...")
    db.create_sample_data()
    
    # Get user statistics
    print("\n📊 User statistics example:")
    stats = db.get_user_statistics(user_id=1)
    
    if 'error' not in stats:
        print(f"   Username: {stats['username']}")
        print(f"   Balance: ${stats['financial_summary']['current_balance']:.2f}")
        print(f"   Total Sessions: {stats['gaming_activity']['total_sessions']}")
        print(f"   Lifetime Wagered: ${stats['financial_summary']['lifetime_wagered']:.2f}")
        print(f"   Net Result: ${stats['financial_summary']['net_result']:.2f}")
        print(f"   Win Rate: {stats['gaming_activity']['win_rate']:.2%}")
        print(f"   Recent Alerts: {stats['security']['recent_alerts_30d']}")
    else:
        print(f"   {stats['error']}")
    
    print("\n" + "=" * 50)
    print("🎓 Educational Notes:")
    print("• Real systems use more complex user verification")
    print("• Additional tables needed for payments, bonuses, etc.")
    print("• Proper indexing crucial for performance")
    print("• Regular backups and disaster recovery essential")
    print("• Data retention policies must comply with regulations")


if __name__ == "__main__":
    educational_demo()
