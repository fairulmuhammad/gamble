"""
Educational Gaming Platform - Advanced Backend API

This is an advanced web-based implementation demonstrating:
- RESTful API design for gaming platforms
- Real-time WebSocket connections
- Advanced authentication and authorization
- Comprehensive admin controls
- Real-time fraud detection
- Advanced analytics and reporting

⚠️ EDUCATIONAL PURPOSE ONLY ⚠️
Never use this for actual gambling operations!
"""

from fastapi import FastAPI, HTTPException, Depends, WebSocket, WebSocketDisconnect
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
import asyncio
import json
import uuid
from datetime import datetime, timedelta, timezone
from typing import List, Dict, Optional, Any
import jwt
import bcrypt
from pydantic import BaseModel, EmailStr
import sqlite3
import aiosqlite
from contextlib import asynccontextmanager
import logging
import sys
import os

# Add parent directories to Python path to import our core modules
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(os.path.dirname(current_dir))
src_dir = os.path.join(parent_dir, 'src')
sys.path.insert(0, parent_dir)
sys.path.insert(0, src_dir)

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from src.core.rng import CryptographicRNG, ProvablyFairRNG
from src.games.implementations import SlotMachine, BlackjackGame, RouletteWheel
from src.security.fraud_detection import FraudDetectionEngine, SecurityLevel
from src.core.mathematics import HouseEdgeCalculator


# Configuration
class Config:
    SECRET_KEY = "educational_secret_key_change_in_production"
    ACCESS_TOKEN_EXPIRE_MINUTES = 30
    DATABASE_URL = "educational_gaming_platform.db"
    CORS_ORIGINS = ["http://localhost:3000", "http://localhost:8080"]
    

# Pydantic Models
class UserRegistration(BaseModel):
    username: str
    email: EmailStr
    password: str
    first_name: str
    last_name: str
    date_of_birth: str
    country: str


class UserLogin(BaseModel):
    username: str
    password: str


class GameBet(BaseModel):
    game_type: str
    bet_amount: float
    game_data: Dict[str, Any] = {}


class AdminAction(BaseModel):
    action_type: str
    target_user_id: Optional[int] = None
    parameters: Dict[str, Any] = {}


class GameOutcomeOverride(BaseModel):
    user_id: int
    game_type: str
    force_outcome: str  # "win", "lose", "big_win", "jackpot"
    duration_minutes: int = 5  # How long the override lasts


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    balance: float
    is_verified: bool
    created_at: str


class GameResult(BaseModel):
    session_id: str
    game_type: str
    bet_amount: float
    result_data: Dict[str, Any]
    payout: float
    net_result: float
    timestamp: str


# Database Manager
class DatabaseManager:
    def __init__(self, db_path: str):
        self.db_path = db_path
        
    async def init_database(self):
        """Initialize database with tables"""
        async with aiosqlite.connect(self.db_path) as db:
            # Users table
            await db.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    first_name TEXT,
                    last_name TEXT,
                    date_of_birth TEXT,
                    country TEXT,
                    balance REAL DEFAULT 0.0,
                    is_verified BOOLEAN DEFAULT FALSE,
                    is_admin BOOLEAN DEFAULT FALSE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_login TIMESTAMP
                )
            """)
            
            # Game sessions table
            await db.execute("""
                CREATE TABLE IF NOT EXISTS game_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    user_id INTEGER NOT NULL,
                    game_type TEXT NOT NULL,
                    bet_amount REAL NOT NULL,
                    result_data TEXT NOT NULL,
                    payout REAL NOT NULL,
                    net_result REAL NOT NULL,
                    server_seed TEXT,
                    client_seed TEXT,
                    nonce INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (id)
                )
            """)
            
            # Security alerts table
            await db.execute("""
                CREATE TABLE IF NOT EXISTS security_alerts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    alert_type TEXT NOT NULL,
                    severity_level TEXT NOT NULL,
                    confidence_score REAL NOT NULL,
                    details TEXT NOT NULL,
                    status TEXT DEFAULT 'open',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (id)
                )
            """)
            
            # Admin actions table
            await db.execute("""
                CREATE TABLE IF NOT EXISTS admin_actions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    admin_user_id INTEGER NOT NULL,
                    action_type TEXT NOT NULL,
                    target_user_id INTEGER,
                    parameters TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (admin_user_id) REFERENCES users (id),
                    FOREIGN KEY (target_user_id) REFERENCES users (id)
                )
            """)
            
            # User transactions table
            await db.execute("""
                CREATE TABLE IF NOT EXISTS user_transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    transaction_type TEXT NOT NULL,
                    amount REAL NOT NULL,
                    payment_method TEXT,
                    description TEXT,
                    balance_after REAL NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (id)
                )
            """)
            
            await db.commit()
            
        # Create default admin user
        await self.create_default_admin()
    
    async def create_default_admin(self):
        """Create default admin user for educational purposes"""
        async with aiosqlite.connect(self.db_path) as db:
            # Check if admin exists
            cursor = await db.execute(
                "SELECT id FROM users WHERE username = ?", ("admin",)
            )
            if await cursor.fetchone():
                return
            
            # Create admin user
            password_hash = bcrypt.hashpw("admin123".encode(), bcrypt.gensalt()).decode()
            await db.execute("""
                INSERT INTO users (username, email, password_hash, first_name, 
                                 last_name, balance, is_verified, is_admin)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, ("admin", "admin@educational.com", password_hash, "Admin", 
                  "User", 10000.0, True, True))
            
            await db.commit()


# Authentication
class AuthManager:
    def __init__(self, secret_key: str):
        self.secret_key = secret_key
        
    def create_access_token(self, user_id: int, username: str, is_admin: bool = False):
        """Create JWT access token"""
        payload = {
            "user_id": user_id,
            "username": username,
            "is_admin": is_admin,
            "exp": datetime.now(timezone.utc) + timedelta(minutes=Config.ACCESS_TOKEN_EXPIRE_MINUTES)
        }
        return jwt.encode(payload, self.secret_key, algorithm="HS256")
    
    def verify_token(self, token: str) -> Dict[str, Any]:
        """Verify JWT token"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=["HS256"])
            return payload
        except jwt.ExpiredSignatureError:
            raise HTTPException(status_code=401, detail="Token expired")
        except jwt.InvalidTokenError:
            raise HTTPException(status_code=401, detail="Invalid token")


# WebSocket Connection Manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[int, WebSocket] = {}
        
    async def connect(self, websocket: WebSocket, user_id: int):
        await websocket.accept()
        self.active_connections[user_id] = websocket
        
    def disconnect(self, user_id: int):
        if user_id in self.active_connections:
            del self.active_connections[user_id]
            
    async def send_personal_message(self, message: str, user_id: int):
        if user_id in self.active_connections:
            await self.active_connections[user_id].send_text(message)
            
    async def broadcast_to_admins(self, message: str, admin_users: List[int]):
        for admin_id in admin_users:
            await self.send_personal_message(message, admin_id)


class GameOutcomeManager:
    """Manages admin overrides for game outcomes - EDUCATIONAL DEMONSTRATION ONLY"""
    
    def __init__(self):
        self.active_overrides = {}  # composite_key -> override_data
    
    def _get_key(self, user_id: int, game_type: str) -> str:
        """Generate composite key for overrides"""
        return f"{user_id}_{game_type}"
    
    def set_outcome_override(self, user_id: int, game_type: str, force_outcome: str, duration_minutes: int):
        """Set an outcome override for a specific user"""
        expiry_time = datetime.now(timezone.utc) + timedelta(minutes=duration_minutes)
        key = self._get_key(user_id, game_type)
        
        self.active_overrides[key] = {
            "user_id": user_id,
            "game_type": game_type,
            "force_outcome": force_outcome,
            "expiry_time": expiry_time,
            "created_at": datetime.now(timezone.utc)
        }
    
    def get_override(self, user_id: int, game_type: str):
        """Get active override for user and game type"""
        # First check for specific game type override
        specific_key = self._get_key(user_id, game_type)
        if specific_key in self.active_overrides:
            override = self.active_overrides[specific_key]
            # Check if expired
            if datetime.now(timezone.utc) > override["expiry_time"]:
                del self.active_overrides[specific_key]
                return None
            return override
        
        # Then check for "all" games override
        all_key = self._get_key(user_id, "all")
        if all_key in self.active_overrides:
            override = self.active_overrides[all_key]
            # Check if expired
            if datetime.now(timezone.utc) > override["expiry_time"]:
                del self.active_overrides[all_key]
                return None
            return override
        
        return None
    
    def remove_override(self, user_id: int, game_type: Optional[str] = None) -> bool:
        """Remove override for a user and game type. Returns True if removed."""
        if game_type:
            key = self._get_key(user_id, game_type)
            if key in self.active_overrides:
                del self.active_overrides[key]
                return True
        else:
            # Remove all overrides for user
            keys_to_remove = [k for k in self.active_overrides.keys() if k.startswith(f"{user_id}_")]
            for key in keys_to_remove:
                del self.active_overrides[key]
            return len(keys_to_remove) > 0
        return False
    
    def list_active_overrides(self):
        """List all active overrides"""
        current_time = datetime.now(timezone.utc)
        active = {}
        
        # Iterate over a copy to safely modify the original dict when cleaning up
        for key, override in list(self.active_overrides.items()):
            if current_time <= override["expiry_time"]:
                active[key] = override
            else:
                # Clean up expired overrides
                del self.active_overrides[key]
        
        return active


# Game Engine
class AdvancedGameEngine:
    def __init__(self):
        self.rng = CryptographicRNG()
        self.fair_rng = ProvablyFairRNG()
        self.fraud_detector = FraudDetectionEngine()
        self.games = {
            "slot_machine": SlotMachine(),
            "blackjack": BlackjackGame(),
            "roulette": RouletteWheel()
        }
        
    async def play_game(self, user_id: int, game_type: str, bet_amount: float, 
                       game_data: Dict[str, Any]) -> Dict[str, Any]:
        """Play a game and return results"""
        
        if game_type not in self.games:
            raise HTTPException(status_code=400, detail="Invalid game type")
        
        # Check for admin override first
        admin_override = outcome_manager.get_override(user_id, game_type)
        
        # Generate session ID
        session_id = str(uuid.uuid4())
        
        # Record betting event for fraud detection
        alerts = self.fraud_detector.record_betting_event(
            user_id=str(user_id),
            bet_amount=bet_amount,
            win_result=False,  # Will update after game
            game_type=game_type,
            ip_address="127.0.0.1"  # In real app, get from request
        )
        
        # Play the game or apply override
        game = self.games[game_type]
        
        if admin_override:
            # Admin has forced an outcome - simulate the result
            force_outcome = admin_override["force_outcome"]
            
            if force_outcome == "win":
                # Force a win scenario
                if game_type == "slot_machine":
                    # Create a winning result
                    result = type('GameResult', (), {
                        'symbols': ['7', '7', '7'],
                        'payout': bet_amount * 10,
                        'bet_amount': bet_amount,
                        'win_amount': bet_amount * 9,
                        'is_jackpot': False,
                        'result_data': {
                            'symbols': ['7', '7', '7'],
                            'outcome': 'Player Wins'
                        }
                    })()
                elif game_type == "blackjack":
                    result = type('GameResult', (), {
                        'player_hand': ['A', 'K'],
                        'dealer_hand': ['10', '9'],
                        'player_value': 21,
                        'dealer_value': 19,
                        'outcome': 'blackjack',
                        'payout': bet_amount * 2.5,
                        'bet_amount': bet_amount,
                        'win_amount': bet_amount * 1.5,
                        'result_data': {
                            'player_hand': ['A', 'K'],
                            'dealer_hand': ['10', '9'],
                            'player_value': 21,
                            'dealer_value': 19,
                            'outcome': 'Blackjack - Player Wins'
                        }
                    })()
                elif game_type == "roulette":
                    result = type('GameResult', (), {
                        'winning_number': 7,
                        'winning_color': 'red',
                        'payout': bet_amount * 2,
                        'bet_amount': bet_amount,
                        'win_amount': bet_amount,
                        'result_data': {
                            'winning_number': 7,
                            'winning_color': 'red',
                            'outcome': 'Player Wins'
                        }
                    })()
            
            elif force_outcome == "lose":
                # Force a lose scenario
                if game_type == "slot_machine":
                    result = type('GameResult', (), {
                        'symbols': ['cherry', 'lemon', 'bar'],
                        'payout': 0,
                        'bet_amount': bet_amount,
                        'win_amount': 0,
                        'is_jackpot': False,
                        'result_data': {
                            'symbols': ['cherry', 'lemon', 'bar'],
                            'outcome': 'No Win'
                        }
                    })()
                elif game_type == "blackjack":
                    result = type('GameResult', (), {
                        'player_hand': ['10', '9'],
                        'dealer_hand': ['A', 'K'],
                        'player_value': 19,
                        'dealer_value': 21,
                        'outcome': 'dealer_blackjack',
                        'payout': 0,
                        'bet_amount': bet_amount,
                        'win_amount': 0,
                        'result_data': {
                            'player_hand': ['10', '9'],
                            'dealer_hand': ['A', 'K'],
                            'player_value': 19,
                            'dealer_value': 21,
                            'outcome': 'Dealer Wins'
                        }
                    })()
                elif game_type == "roulette":
                    result = type('GameResult', (), {
                        'winning_number': 0,
                        'winning_color': 'green',
                        'payout': 0,
                        'bet_amount': bet_amount,
                        'win_amount': 0,
                        'result_data': {
                            'winning_number': 0,
                            'winning_color': 'green',
                            'outcome': 'House Wins'
                        }
                    })()
            
            elif force_outcome == "jackpot" and game_type == "slot_machine":
                # Force a jackpot
                result = type('GameResult', (), {
                    'symbols': ['JACKPOT', 'JACKPOT', 'JACKPOT'],
                    'payout': bet_amount * 1000,
                    'bet_amount': bet_amount,
                    'win_amount': bet_amount * 999,
                    'is_jackpot': True,
                    'result_data': {
                        'symbols': ['JACKPOT', 'JACKPOT', 'JACKPOT'],
                        'outcome': 'Jackpot Win'
                    }
                })()
            
            # Mark that override was used successfully - will be removed at the end
            override_used = True
            
        else:
            # Normal game logic
            try:
                game = self.games[game_type]
                
                if game_type == "slot_machine":
                    result = game.spin(bet_amount)
                elif game_type == "blackjack":
                    # Simplified blackjack for demo
                    game_state = game.start_new_game(bet_amount)
                    
                    # Check for natural blackjack
                    if game_state['game_state'] == "player_blackjack":
                        # Player has natural blackjack, finish the game
                        result = game.stand()
                    elif game_state['player_value'] >= 17:
                        # Player stands on 17 or higher
                        result = game.stand()
                    else:
                        # Player hits on 16 or lower
                        hit_result = game.hit()
                        if hit_result.get('game_state') == "player_bust":
                            # Player busted, game is over
                            result = game.stand()
                        else:
                            # Player didn't bust, dealer plays
                            result = game.stand()
                elif game_type == "roulette":
                    bet_type = game_data.get("bet_type", "red")
                    bet_value = game_data.get("bet_value")
                    result = game.place_bet(bet_type, bet_value, bet_amount)
                else:
                    raise ValueError(f"Unsupported game type: {game_type}")
                    
                # Validate result object
                if not hasattr(result, 'result_data') or not hasattr(result, 'payout'):
                    print(f"Result object type: {type(result)}")
                    print(f"Result object attributes: {dir(result)}")
                    raise AttributeError(f"Invalid game result object for {game_type}: missing required attributes")
                    
            except Exception as e:
                print(f"Game logic error for {game_type}: {str(e)}")
                import traceback
                print(f"Traceback: {traceback.format_exc()}")
                raise HTTPException(status_code=500, detail=f"Game logic error: {str(e)}")
        
        # Update fraud detection with actual result
        win_result = result.payout > result.bet_amount
        alerts.extend(self.fraud_detector.record_betting_event(
            user_id=str(user_id),
            bet_amount=bet_amount,
            win_result=win_result,
            game_type=game_type,
            ip_address="127.0.0.1"
        ))
        
        # NOTE: Override removal is handled automatically by time-based expiry in get_override()
        # Do NOT manually remove override here - let it expire naturally after duration_minutes
        
        return {
            "session_id": session_id,
            "game_type": game_type,
            "bet_amount": bet_amount,
            "result_data": result.result_data,
            "payout": result.payout,
            "net_result": result.payout - bet_amount,
            "timestamp": datetime.now().isoformat(),
            "alerts": [
                {
                    "type": alert.fraud_type.value,
                    "severity": alert.security_level.value,
                    "confidence": alert.confidence_score
                } for alert in alerts
            ]
        }


# Initialize components
db_manager = DatabaseManager(Config.DATABASE_URL)
auth_manager = AuthManager(Config.SECRET_KEY)
connection_manager = ConnectionManager()
outcome_manager = GameOutcomeManager()
game_engine = AdvancedGameEngine()
security = HTTPBearer()


# FastAPI App
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await db_manager.init_database()
    logging.info("Educational gaming platform started")
    yield
    # Shutdown
    logging.info("Educational gaming platform shutting down")


app = FastAPI(
    title="Educational Gaming Platform API",
    description="Advanced educational demonstration of gaming platform architecture",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=Config.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files
app.mount("/static", StaticFiles(directory=os.path.join(os.path.dirname(__file__), "../frontend")), name="static")


# Health check endpoint for Docker
@app.get("/health")
async def health_check():
    """Health check endpoint for Docker containers and load balancers"""
    try:
        # Test database connection
        async with aiosqlite.connect(Config.DATABASE_URL) as db:
            await db.execute("SELECT 1")
        
        return {
            "status": "healthy",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "version": "1.0.0",
            "services": {
                "database": "operational",
                "api": "operational",
                "websocket": "operational"
            }
        }
    except Exception as e:
        logging.error(f"Health check failed: {e}")
        raise HTTPException(status_code=503, detail="Service unhealthy")


# Dependency to get current user
async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Get current authenticated user"""
    token = credentials.credentials
    payload = auth_manager.verify_token(token)
    
    # Handle both token formats (user_id from regular login, sub from admin login)
    user_id = payload.get("user_id") or payload.get("sub")
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid token format")
    
    async with aiosqlite.connect(Config.DATABASE_URL) as db:
        cursor = await db.execute(
            "SELECT id, username, email, balance, is_verified, is_admin FROM users WHERE id = ?",
            (int(user_id),)
        )
        user = await cursor.fetchone()
        
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
        
    return {
        "id": user[0],
        "username": user[1],
        "email": user[2],
        "balance": user[3],
        "is_verified": user[4],
        "is_admin": user[5]
    }


def get_admin_user(current_user: dict = Depends(get_current_user)):
    """Ensure user is admin"""
    if not current_user["is_admin"]:
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user


# Authentication Routes
@app.post("/api/auth/register")
async def register_user(user_data: UserRegistration):
    """Register new user"""
    
    # Validate age (18+)
    try:
        birth_date = datetime.strptime(user_data.date_of_birth, "%Y-%m-%d")
        age = (datetime.now() - birth_date).days / 365.25
        if age < 18:
            raise HTTPException(status_code=400, detail="Must be 18 or older")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format")
    
    # Hash password
    password_hash = bcrypt.hashpw(user_data.password.encode(), bcrypt.gensalt()).decode()
    
    async with aiosqlite.connect(Config.DATABASE_URL) as db:
        try:
            cursor = await db.execute("""
                INSERT INTO users (username, email, password_hash, first_name, 
                                 last_name, date_of_birth, country, balance)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (user_data.username, user_data.email, password_hash,
                  user_data.first_name, user_data.last_name, 
                  user_data.date_of_birth, user_data.country, 1000.0))  # Educational balance
            
            user_id = cursor.lastrowid
            await db.commit()
            
            # Create access token
            token = auth_manager.create_access_token(user_id, user_data.username)
            
            return {
                "message": "User registered successfully",
                "access_token": token,
                "token_type": "bearer",
                "user": {
                    "id": user_id,
                    "username": user_data.username,
                    "email": user_data.email,
                    "balance": 1000.0
                }
            }
            
        except aiosqlite.IntegrityError:
            raise HTTPException(status_code=400, detail="Username or email already exists")


@app.post("/api/auth/login")
async def login_user(login_data: UserLogin):
    """Login user"""
    
    async with aiosqlite.connect(Config.DATABASE_URL) as db:
        cursor = await db.execute(
            "SELECT id, username, email, password_hash, balance, is_verified, is_admin FROM users WHERE username = ?",
            (login_data.username,)
        )
        user = await cursor.fetchone()
        
    if not user or not bcrypt.checkpw(login_data.password.encode(), user[3].encode()):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Update last login
    async with aiosqlite.connect(Config.DATABASE_URL) as db:
        await db.execute(
            "UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = ?",
            (user[0],)
        )
        await db.commit()
    
    # Create access token
    token = auth_manager.create_access_token(user[0], user[1], user[6])
    
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user[0],
            "username": user[1],
            "email": user[2],
            "balance": user[4],
            "is_verified": user[5],
            "is_admin": user[6]
        }
    }


# Admin Authentication Routes
@app.post("/api/admin/login")
async def admin_login(login_data: UserLogin):
    """Admin login endpoint"""
    async with aiosqlite.connect(Config.DATABASE_URL) as db:
        cursor = await db.execute(
            "SELECT id, username, password_hash, email, balance, is_verified, is_admin FROM users WHERE username = ?",
            (login_data.username,)
        )
        user = await cursor.fetchone()
        
        if not user or not bcrypt.checkpw(login_data.password.encode(), user[2].encode()):
            raise HTTPException(status_code=401, detail="Invalid admin credentials")
        
        # Check if user is admin
        if not user[6]:  # is_admin column
            raise HTTPException(status_code=403, detail="Admin access required")
        
        # Generate token using AuthManager for consistency
        access_token = auth_manager.create_access_token(
            user_id=user[0],
            username=user[1],
            is_admin=user[6]
        )
        
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user": {
                "id": user[0],
                "username": user[1],
                "email": user[3],
                "balance": user[4],
                "is_verified": user[5],
                "is_admin": user[6]
            }
        }


@app.get("/api/admin/profile")
async def get_admin_profile(admin_user: dict = Depends(get_admin_user)):
    """Get admin user profile"""
    return {
        "id": admin_user["id"],
        "username": admin_user["username"],
        "email": admin_user["email"],
        "is_admin": admin_user["is_admin"]
    }


# Game Routes
@app.post("/api/games/play")
async def play_game(bet_data: GameBet, current_user: dict = Depends(get_current_user)):
    """Play a game"""
    
    try:
        # Check balance
        if current_user["balance"] < bet_data.bet_amount:
            raise HTTPException(status_code=400, detail="Insufficient balance")
        
        # Check minimum bet
        if bet_data.bet_amount < 0.1:
            raise HTTPException(status_code=400, detail="Minimum bet is 0.1")
        
        # Play game
        game_result = await game_engine.play_game(
            user_id=current_user["id"],
            game_type=bet_data.game_type,
            bet_amount=bet_data.bet_amount,
            game_data=bet_data.game_data
        )
        
        # Update user balance
        new_balance = current_user["balance"] - bet_data.bet_amount + game_result["payout"]
        
        async with aiosqlite.connect(Config.DATABASE_URL) as db:
            # Update balance
            await db.execute(
                "UPDATE users SET balance = ? WHERE id = ?",
                (new_balance, current_user["id"])
            )
            
            # Record game session
            await db.execute("""
                INSERT INTO game_sessions (session_id, user_id, game_type, bet_amount,
                                         result_data, payout, net_result)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (game_result["session_id"], current_user["id"], game_result["game_type"],
                  game_result["bet_amount"], json.dumps(game_result["result_data"]),
                  game_result["payout"], game_result["net_result"]))
            
            await db.commit()
        
        # Send real-time update
        await connection_manager.send_personal_message(
            json.dumps({
                "type": "balance_update",
                "balance": new_balance
            }),
            current_user["id"]
        )
        
        # Check for security alerts
        if game_result.get("alerts"):
            high_priority_alerts = [
                alert for alert in game_result["alerts"] 
                if alert["severity"] in ["high", "critical"]
            ]
            
            if high_priority_alerts:
                # Store alerts in database
                async with aiosqlite.connect(Config.DATABASE_URL) as db:
                    for alert in high_priority_alerts:
                        await db.execute("""
                            INSERT INTO security_alerts (user_id, alert_type, severity_level,
                                                       confidence_score, details)
                            VALUES (?, ?, ?, ?, ?)
                        """, (current_user["id"], alert["type"], alert["severity"],
                              alert["confidence"], json.dumps(alert)))
                    await db.commit()
                
                # Notify admins
                admin_message = json.dumps({
                    "type": "security_alert",
                    "user_id": current_user["id"],
                    "username": current_user["username"],
                    "alerts": high_priority_alerts
                })
                
                # Get admin user IDs
                async with aiosqlite.connect(Config.DATABASE_URL) as db:
                    cursor = await db.execute("SELECT id FROM users WHERE is_admin = 1")
                    admin_ids = [row[0] for row in await cursor.fetchall()]
                
                await connection_manager.broadcast_to_admins(admin_message, admin_ids)
        
        game_result["new_balance"] = new_balance
        return game_result
    
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as e:
        # Log the full error for debugging
        import traceback
        print(f"Game play error: {str(e)}")
        print(f"Traceback: {traceback.format_exc()}")
        
        # Return a JSON error response instead of letting it become HTML
        raise HTTPException(
            status_code=500, 
            detail=f"Internal game error: {str(e)}"
        )


@app.get("/api/games/history")
async def get_game_history(current_user: dict = Depends(get_current_user), limit: int = 50):
    """Get user's game history"""
    
    async with aiosqlite.connect(Config.DATABASE_URL) as db:
        cursor = await db.execute("""
            SELECT session_id, game_type, bet_amount, result_data, payout, 
                   net_result, created_at
            FROM game_sessions 
            WHERE user_id = ? 
            ORDER BY created_at DESC 
            LIMIT ?
        """, (current_user["id"], limit))
        
        sessions = await cursor.fetchall()
    
    return [
        {
            "session_id": session[0],
            "game_type": session[1],
            "bet_amount": session[2],
            "result_data": json.loads(session[3]),
            "payout": session[4],
            "net_result": session[5],
            "timestamp": session[6]
        }
        for session in sessions
    ]


# User Routes  
@app.post("/api/users/add-funds")
async def add_funds(
    fund_data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Add funds to user account (educational demo)"""
    
    amount = fund_data.get("amount")
    payment_method = fund_data.get("payment_method", "demo_credit")
    
    # Validate amount
    if not amount or amount < 1 or amount > 1000:
        raise HTTPException(
            status_code=400, 
            detail="Amount must be between $1.00 and $1000.00"
        )
    
    # For educational purposes, we'll simulate different processing times
    import asyncio
    if payment_method == "credit_card":
        await asyncio.sleep(0.5)  # Simulate card processing
    elif payment_method == "bank_transfer":
        await asyncio.sleep(1.0)  # Simulate bank processing
    
    # Update user balance
    new_balance = current_user["balance"] + amount
    
    async with aiosqlite.connect(Config.DATABASE_URL) as db:
        await db.execute(
            "UPDATE users SET balance = ? WHERE id = ?",
            (new_balance, current_user["id"])
        )
        
        # Record the transaction
        await db.execute("""
            INSERT INTO user_transactions (user_id, transaction_type, amount, 
                                         payment_method, description, balance_after)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            current_user["id"],
            "deposit",
            amount,
            payment_method,
            f"Educational demo deposit via {payment_method}",
            new_balance
        ))
        
        await db.commit()
    
    # Send real-time balance update
    await connection_manager.send_personal_message(
        json.dumps({
            "type": "balance_update",
            "balance": new_balance
        }),
        current_user["id"]
    )
    
    return {
        "message": f"Successfully added ${amount:.2f} to your account",
        "amount_added": amount,
        "new_balance": new_balance,
        "payment_method": payment_method,
        "transaction_id": f"demo_txn_{current_user['id']}_{int(datetime.now().timestamp())}"
    }


# Admin Routes
@app.get("/api/admin/dashboard")
async def get_admin_dashboard(admin_user: dict = Depends(get_admin_user)):
    """Get admin dashboard data"""
    
    async with aiosqlite.connect(Config.DATABASE_URL) as db:
        # Total users
        cursor = await db.execute("SELECT COUNT(*) FROM users")
        total_users = (await cursor.fetchone())[0]
        
        # Active users (logged in last 24h)
        cursor = await db.execute("""
            SELECT COUNT(*) FROM users 
            WHERE last_login > datetime('now', '-1 day')
        """)
        active_users = (await cursor.fetchone())[0]
        
        # Total game sessions today
        cursor = await db.execute("""
            SELECT COUNT(*) FROM game_sessions 
            WHERE date(created_at) = date('now')
        """)
        sessions_today = (await cursor.fetchone())[0]
        
        # Total volume today
        cursor = await db.execute("""
            SELECT COALESCE(SUM(bet_amount), 0) FROM game_sessions 
            WHERE date(created_at) = date('now')
        """)
        volume_today = (await cursor.fetchone())[0]
        
        # Open security alerts
        cursor = await db.execute("""
            SELECT COUNT(*) FROM security_alerts 
            WHERE status = 'open'
        """)
        open_alerts = (await cursor.fetchone())[0]
        
        # Recent high-value sessions
        cursor = await db.execute("""
            SELECT gs.session_id, u.username, gs.game_type, gs.bet_amount, 
                   gs.payout, gs.net_result, gs.created_at
            FROM game_sessions gs
            JOIN users u ON gs.user_id = u.id
            WHERE gs.bet_amount > 100 OR gs.payout > 500
            ORDER BY gs.created_at DESC
            LIMIT 10
        """)
        high_value_sessions = await cursor.fetchall()
    
    return {
        "stats": {
            "total_users": total_users,
            "active_users": active_users,
            "sessions_today": sessions_today,
            "volume_today": volume_today,
            "open_alerts": open_alerts
        },
        "recent_high_value": [
            {
                "session_id": session[0],
                "username": session[1],
                "game_type": session[2],
                "bet_amount": session[3],
                "payout": session[4],
                "net_result": session[5],
                "timestamp": session[6]
            }
            for session in high_value_sessions
        ]
    }


@app.get("/api/admin/users")
async def get_users(admin_user: dict = Depends(get_admin_user), page: int = 1, limit: int = 50):
    """Get users list for admin"""
    
    offset = (page - 1) * limit
    
    async with aiosqlite.connect(Config.DATABASE_URL) as db:
        cursor = await db.execute("""
            SELECT id, username, email, balance, is_verified, created_at, last_login
            FROM users 
            ORDER BY created_at DESC 
            LIMIT ? OFFSET ?
        """, (limit, offset))
        
        users = await cursor.fetchall()
        
        # Get total count
        cursor = await db.execute("SELECT COUNT(*) FROM users")
        total = (await cursor.fetchone())[0]
    
    return {
        "users": [
            {
                "id": user[0],
                "username": user[1],
                "email": user[2],
                "balance": user[3],
                "is_verified": user[4],
                "created_at": user[5],
                "last_login": user[6]
            }
            for user in users
        ],
        "total": total,
        "page": page,
        "limit": limit
    }


@app.get("/api/admin/alerts")
async def get_security_alerts(admin_user: dict = Depends(get_admin_user)):
    """Get security alerts for admin"""
    
    async with aiosqlite.connect(Config.DATABASE_URL) as db:
        cursor = await db.execute("""
            SELECT sa.id, sa.user_id, u.username, sa.alert_type, sa.severity_level,
                   sa.confidence_score, sa.details, sa.status, sa.created_at
            FROM security_alerts sa
            JOIN users u ON sa.user_id = u.id
            WHERE sa.status = 'open'
            ORDER BY sa.severity_level DESC, sa.created_at DESC
            LIMIT 100
        """)
        
        alerts = await cursor.fetchall()
    
    return [
        {
            "id": alert[0],
            "user_id": alert[1],
            "username": alert[2],
            "alert_type": alert[3],
            "severity_level": alert[4],
            "confidence_score": alert[5],
            "details": json.loads(alert[6]),
            "status": alert[7],
            "created_at": alert[8]
        }
        for alert in alerts
    ]


@app.post("/api/admin/action")
async def admin_action(action: AdminAction, admin_user: dict = Depends(get_admin_user)):
    """Execute admin action"""
    
    async with aiosqlite.connect(Config.DATABASE_URL) as db:
        # Log admin action
        await db.execute("""
            INSERT INTO admin_actions (admin_user_id, action_type, target_user_id, parameters)
            VALUES (?, ?, ?, ?)
        """, (admin_user["id"], action.action_type, action.target_user_id,
              json.dumps(action.parameters)))
        
        # Execute action
        if action.action_type == "suspend_user":
            await db.execute(
                "UPDATE users SET is_verified = 0 WHERE id = ?",
                (action.target_user_id,)
            )
            result = f"User {action.target_user_id} suspended"
            
        elif action.action_type == "adjust_balance":
            new_balance = action.parameters.get("new_balance", 0)
            await db.execute(
                "UPDATE users SET balance = ? WHERE id = ?",
                (new_balance, action.target_user_id)
            )
            result = f"Balance adjusted to {new_balance}"
            
        elif action.action_type == "close_alert":
            await db.execute(
                "UPDATE security_alerts SET status = 'resolved' WHERE id = ?",
                (action.parameters.get("alert_id"),)
            )
            result = "Alert closed"
            
        else:
            raise HTTPException(status_code=400, detail="Invalid action type")
        
        await db.commit()
    
    return {"message": result}


@app.get("/api/admin/statistics")
async def get_admin_statistics(admin_user: dict = Depends(get_admin_user)):
    """Get platform statistics for admin dashboard"""
    async with aiosqlite.connect(Config.DATABASE_URL) as db:
        # Total users
        cursor = await db.execute("SELECT COUNT(*) FROM users")
        total_users = (await cursor.fetchone())[0]
        
        # Games today
        cursor = await db.execute("""
            SELECT COUNT(*) FROM game_sessions 
            WHERE date(created_at) = date('now')
        """)
        games_today = (await cursor.fetchone())[0]
        
        # Total revenue (house edge from all games)
        cursor = await db.execute("SELECT SUM(bet_amount - payout) FROM game_sessions")
        total_revenue = (await cursor.fetchone())[0] or 0
        
        # Security alerts
        cursor = await db.execute("SELECT COUNT(*) FROM security_alerts WHERE status = 'open'")
        security_alerts = (await cursor.fetchone())[0]
        
    return {
        "total_users": total_users,
        "games_today": games_today,
        "total_revenue": total_revenue,
        "security_alerts": security_alerts
    }


@app.get("/api/admin/game-sessions")
async def get_game_sessions(admin_user: dict = Depends(get_admin_user), limit: int = 50):
    """Get recent game sessions for admin"""
    async with aiosqlite.connect(Config.DATABASE_URL) as db:
        cursor = await db.execute("""
            SELECT gs.id, u.username, gs.game_type, gs.bet_amount, gs.payout, 
                   (gs.payout - gs.bet_amount) as net_result, gs.created_at
            FROM game_sessions gs
            JOIN users u ON gs.user_id = u.id
            ORDER BY gs.created_at DESC
            LIMIT ?
        """, (limit,))
        
        sessions = await cursor.fetchall()
        
    return [
        {
            "id": session[0],
            "user": {"username": session[1]},
            "game_type": session[2],
            "bet_amount": session[3],
            "payout": session[4],
            "net_result": session[5],
            "timestamp": session[6]
        }
        for session in sessions
    ]


@app.get("/api/admin/security-alerts")
async def get_security_alerts(admin_user: dict = Depends(get_admin_user), limit: int = 20):
    """Get security alerts for admin"""
    async with aiosqlite.connect(Config.DATABASE_URL) as db:
        cursor = await db.execute("""
            SELECT sa.id, u.username, sa.alert_type, sa.severity_level, sa.details, sa.created_at
            FROM security_alerts sa
            LEFT JOIN users u ON sa.user_id = u.id
            WHERE sa.status = 'open'
            ORDER BY sa.created_at DESC
            LIMIT ?
        """, (limit,))
        
        alerts = await cursor.fetchall()
        
    return [
        {
            "id": alert[0],
            "user": {"username": alert[1]} if alert[1] else None,
            "alert_type": alert[2],
            "severity_level": alert[3],
            "details": alert[4],
            "timestamp": alert[5]
        }
        for alert in alerts
    ]


@app.get("/api/admin/analytics")
async def get_analytics(admin_user: dict = Depends(get_admin_user)):
    """Get analytics data for admin dashboard"""
    # Return sample analytics data for now
    return {
        "revenue_trend": [100, 150, 200, 180, 220, 250, 300],
        "game_popularity": {
            "slot_machine": 45,
            "blackjack": 30,
            "roulette": 25
        }
    }


@app.get("/api/admin/users/{user_id}")
async def get_user_details(user_id: int, admin_user: dict = Depends(get_admin_user)):
    """Get detailed user information"""
    async with aiosqlite.connect(Config.DATABASE_URL) as db:
        cursor = await db.execute("""
            SELECT id, username, email, first_name, last_name, country, balance, 
                   is_verified, created_at, last_login
            FROM users WHERE id = ?
        """, (user_id,))
        
        user = await cursor.fetchone()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Get user stats
        cursor = await db.execute("""
            SELECT COUNT(*), SUM(bet_amount), SUM(payout)
            FROM game_sessions WHERE user_id = ?
        """, (user_id,))
        
        stats = await cursor.fetchone()
        
    return {
        "id": user[0],
        "username": user[1],
        "email": user[2],
        "first_name": user[3],
        "last_name": user[4],
        "country": user[5],
        "balance": user[6],
        "is_active": user[7],
        "created_at": user[8],
        "last_login": user[9],
        "total_games": stats[0] or 0,
        "total_wagered": stats[1] or 0,
        "total_payout": stats[2] or 0
    }


@app.post("/api/admin/users/{user_id}/toggle-status")
async def toggle_user_status(user_id: int, admin_user: dict = Depends(get_admin_user)):
    """Toggle user active status"""
    async with aiosqlite.connect(Config.DATABASE_URL) as db:
        cursor = await db.execute("SELECT is_verified FROM users WHERE id = ?", (user_id,))
        user = await cursor.fetchone()
        
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        new_status = not user[0]
        await db.execute("UPDATE users SET is_verified = ? WHERE id = ?", (new_status, user_id))
        await db.commit()
        
    return {"success": True, "new_status": new_status}


# Game Outcome Override Routes
@app.post("/api/admin/game-override")
async def set_game_override(
    override_data: GameOutcomeOverride, 
    admin_user: dict = Depends(get_admin_user)
):
    """Set a game outcome override for a specific user"""
    outcome_manager.set_outcome_override(
        override_data.user_id,
        override_data.game_type,
        override_data.force_outcome,
        override_data.duration_minutes
    )
    
    return {
        "success": True,
        "message": f"Override set for user {override_data.user_id} in {override_data.game_type} to {override_data.force_outcome}"
    }


@app.get("/api/admin/game-overrides")
async def get_active_overrides(admin_user: dict = Depends(get_admin_user)):
    """Get all active game outcome overrides"""
    overrides = outcome_manager.list_active_overrides()
    
    # Add username to each override
    result = []
    async with aiosqlite.connect(Config.DATABASE_URL) as db:
        for override_key, override_data in overrides.items():
            user_id = override_data.get('user_id', override_key)
            cursor = await db.execute("SELECT username FROM users WHERE id = ?", (user_id,))
            user = await cursor.fetchone()
            
            result.append({
                "key": override_key,
                "user_id": user_id,
                "username": user[0] if user else "Unknown",
                "game_type": override_data['game_type'],
                "force_outcome": override_data['force_outcome'],
                "expires_at": (override_data.get('expires_at') or override_data.get('expiry_time')).isoformat()
            })
    
    return result


@app.delete("/api/admin/game-override/{user_id}/{game_type}")
async def remove_game_override(
    user_id: int, 
    game_type: str, 
    admin_user: dict = Depends(get_admin_user)
):
    """Remove a specific game outcome override"""
    removed = outcome_manager.remove_override(user_id, game_type)
    
    if removed:
        return {"success": True, "message": "Override removed successfully"}
    else:
        return {"success": False, "message": "No override found for this user and game type"}


@app.get("/api/admin/game-override/{user_id}/{game_type}")
async def get_game_override(
    user_id: int, 
    game_type: str, 
    admin_user: dict = Depends(get_admin_user)
):
    """Get specific game outcome override"""
    override = outcome_manager.get_override(user_id, game_type)
    
    if override:
        return {
            "user_id": user_id,
            "game_type": override["game_type"],
            "force_outcome": override["force_outcome"],
            "expires_at": (override.get("expires_at") or override.get("expiry_time")).isoformat()
        }
    else:
        raise HTTPException(status_code=404, detail="No override found")


@app.delete("/api/admin/users/{user_id}")
async def delete_user(user_id: int, admin_user: dict = Depends(get_admin_user)):
    """Delete a user account"""
    async with aiosqlite.connect(Config.DATABASE_URL) as db:
        cursor = await db.execute("SELECT id FROM users WHERE id = ?", (user_id,))
        user = await cursor.fetchone()
        
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Delete user and related data
        await db.execute("DELETE FROM game_sessions WHERE user_id = ?", (user_id,))
        await db.execute("DELETE FROM security_alerts WHERE user_id = ?", (user_id,))
        await db.execute("DELETE FROM users WHERE id = ?", (user_id,))
        await db.commit()
        
    return {"message": "User deleted successfully"}


# WebSocket for real-time updates
@app.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: int):
    await connection_manager.connect(websocket, user_id)
    try:
        while True:
            # Keep connection alive
            data = await websocket.receive_text()
            # Echo back for heartbeat
            await websocket.send_text(f"Heartbeat: {data}")
    except WebSocketDisconnect:
        connection_manager.disconnect(user_id)


# Admin WebSocket (alias for admin dashboard expectations)
@app.websocket("/ws/admin/{admin_id}")
async def websocket_admin_endpoint(websocket: WebSocket, admin_id: int):
    await connection_manager.connect(websocket, admin_id)
    try:
        while True:
            data = await websocket.receive_text()
            await websocket.send_text(f"Heartbeat: {data}")
    except WebSocketDisconnect:
        connection_manager.disconnect(admin_id)


# Serve frontend
@app.get("/")
async def serve_frontend():
    return HTMLResponse("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Educational Gaming Platform</title>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <style>
            body { font-family: Arial, sans-serif; margin: 0; padding: 20px; }
            .container { max-width: 1200px; margin: 0 auto; }
            .warning { background: #ff6b6b; color: white; padding: 15px; margin-bottom: 20px; border-radius: 5px; }
            .button { display: inline-block; padding: 10px 20px; background: #4CAF50; color: white; text-decoration: none; border-radius: 5px; margin: 5px; }
            .admin-button { background: #2196F3; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🎓 Educational Gaming Platform</h1>
            <div class="warning">
                <strong>⚠️ EDUCATIONAL PURPOSE ONLY</strong><br>
                This is a demonstration platform for learning about gaming system architecture.
                Never use for actual gambling operations!
            </div>
            
            <h2>Available Interfaces:</h2>
            <a href="/player.html" class="button">🎮 Player Interface</a>
            <a href="/admin-login.html" class="button admin-button">�️ Admin Login</a>
            
            <h2>API Documentation:</h2>
            <a href="/docs" class="button">📚 API Docs (Swagger)</a>
            
            <h2>Learning Resources:</h2>
            <ul>
                <li><strong>Backend API:</strong> FastAPI with WebSocket support</li>
                <li><strong>Authentication:</strong> JWT tokens with role-based access</li>
                <li><strong>Real-time Features:</strong> WebSocket connections for live updates</li>
                <li><strong>Security:</strong> Advanced fraud detection and monitoring</li>
                <li><strong>Admin Tools:</strong> Comprehensive administrative controls</li>
            </ul>
        </div>
    </body>
    </html>
    """)


@app.get("/player.html")
async def serve_player():
    """Serve the player interface"""
    frontend_path = os.path.join(os.path.dirname(__file__), "../frontend")
    try:
        with open(os.path.join(frontend_path, "player.html"), "r", encoding="utf-8") as f:
            content = f.read()
        return HTMLResponse(content)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Player interface not found")

@app.get("/admin-login.html")
async def serve_admin_login():
    """Serve the admin login page"""
    frontend_path = os.path.join(os.path.dirname(__file__), "../frontend")
    try:
        with open(os.path.join(frontend_path, "admin-login.html"), "r", encoding="utf-8") as f:
            content = f.read()
        return HTMLResponse(content)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Admin login page not found")

@app.get("/admin.html")
async def serve_admin():
    """Serve the admin dashboard"""
    frontend_path = os.path.join(os.path.dirname(__file__), "../frontend")
    try:
        with open(os.path.join(frontend_path, "admin.html"), "r", encoding="utf-8") as f:
            content = f.read()
        return HTMLResponse(content)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Admin dashboard not found")


if __name__ == "__main__":
    import uvicorn
    print("🎓 Starting Educational Gaming Platform")
    print("⚠️  FOR EDUCATIONAL PURPOSES ONLY")
    print("Access at: http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
