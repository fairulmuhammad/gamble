# Educational Gaming Algorithms Platform

## 🎓 Overview

This project is an **educational platform** designed to demonstrate how gambling algorithms work, built for learning purposes only. It showcases the mathematical concepts, statistical models, and technical implementations behind casino games while highlighting the importance of responsible gaming and understanding algorithmic fairness.

## ⚠️ Educational Purpose Disclaimer

**THIS PROJECT IS FOR EDUCATIONAL PURPOSES ONLY**
- Not intended for real gambling or monetary transactions
- Demonstrates algorithmic concepts and potential manipulation
- Highlights the importance of regulatory oversight in gaming
- Shows how house edge and RTP (Return to Player) work mathematically

## 🏗️ Architecture Overview

```
educational_gaming_algorithms/
├── core/                          # Core algorithm implementations
│   ├── __init__.py               # Package initialization
│   ├── slot_machine.py           # Slot machine RNG and RTP algorithms
│   ├── blackjack.py              # Blackjack game logic and probabilities
│   ├── roulette.py               # Roulette wheel simulation
│   └── fraud_detection.py        # Pattern recognition algorithms
├── web_platform/                 # Full-stack web application
│   ├── backend/                  # FastAPI server implementation
│   │   ├── main.py              # Main server with all APIs
│   │   └── start_server.py      # Server startup script
│   └── frontend/                 # HTML/CSS/JS interfaces
│       ├── index.html           # Player gaming interface
│       ├── admin.html           # Admin management dashboard
│       ├── login.html           # Authentication page
│       └── styles.css           # Styling for all pages
└── README.md                     # This documentation file
```

## 🎰 Core Algorithms Explained

### 1. Slot Machine Algorithm (`core/slot_machine.py`)

**Mathematical Concepts:**
- **RTP (Return to Player)**: 96% - means 96¢ returned for every $1 wagered over time
- **House Edge**: 4% - casino's mathematical advantage
- **Weighted Random Distribution**: Different symbols have different probabilities

**Key Components:**
```python
class SlotMachine:
    def __init__(self, rtp=0.96, num_reels=3):
        self.rtp = rtp                    # Return to Player percentage
        self.house_edge = 1 - rtp         # Casino advantage
        self.reels = self._create_reels() # Weighted symbol distribution
```

**Algorithm Details:**
1. **Symbol Weighting**: Each symbol has a specific frequency on virtual reels
   - Cherry: 30 occurrences (common, low payout)
   - Bar: 20 occurrences (medium frequency, medium payout)
   - Seven: 3 occurrences (rare, high payout)

2. **Payout Calculation**: Mathematical formula ensures house edge
   ```python
   # Probability × Payout = Expected Value
   # Total Expected Value must equal RTP (96%)
   ```

3. **Cryptographic RNG**: Uses `secrets.randbelow()` for true randomness

### 2. Blackjack Algorithm (`core/blackjack.py`)

**Mathematical Concepts:**
- **Basic Strategy**: Mathematically optimal decisions
- **Card Counting**: Tracking card composition effects
- **House Edge**: ~0.5% with perfect basic strategy

**Key Components:**
```python
class BlackjackGame:
    def __init__(self, num_decks=1):
        self.deck = Deck(num_decks)       # Standard 52-card deck(s)
        self.house_edge = 0.005           # 0.5% advantage
```

**Algorithm Details:**
1. **Card Values**: Ace = 1/11, Face cards = 10, Numbers = face value
2. **Dealer Rules**: Hit on soft 17, stand on hard 17+
3. **Basic Strategy Matrix**: Pre-calculated optimal decisions
4. **Shuffle Tracking**: Monitors deck penetration for realistic play

### 3. Roulette Algorithm (`core/roulette.py`)

**Mathematical Concepts:**
- **European Roulette**: 37 numbers (0-36), House edge = 2.70%
- **Probability Distribution**: Each number has 1/37 chance
- **Betting Systems**: Various strategies and their mathematical flaws

**Algorithm Details:**
```python
class Roulette:
    def __init__(self, variant="european"):
        self.numbers = list(range(37))    # 0-36 for European
        self.house_edge = 2/37            # 2.70%
```

**Bet Types and Payouts:**
- Straight (single number): 35:1 payout, 2.70% house edge
- Red/Black: 1:1 payout, 2.70% house edge
- All bets have same house edge due to the zero

### 4. Fraud Detection Algorithm (`core/fraud_detection.py`)

**Machine Learning Concepts:**
- **Anomaly Detection**: Statistical deviation analysis
- **Pattern Recognition**: Identifying suspicious gaming patterns
- **Risk Scoring**: Weighted scoring based on multiple factors

**Algorithm Components:**
```python
class FraudDetectionSystem:
    def analyze_session(self, user_id, game_data):
        # Statistical analysis of betting patterns
        # Time-based pattern detection
        # Anomaly scoring using z-scores
        # Risk assessment and alerting
```

**Detection Metrics:**
1. **Betting Velocity**: Unusual rapid betting patterns
2. **Win Rate Analysis**: Statistical improbability detection
3. **Stake Progression**: Identifying automated betting systems
4. **Session Duration**: Anomalous playing time patterns

## 🌐 Web Platform Architecture

### Backend (FastAPI + SQLite)

**Technology Stack:**
- **FastAPI**: Modern Python web framework
- **SQLite**: Lightweight database for persistence
- **JWT**: Secure authentication tokens
- **WebSockets**: Real-time communication
- **bcrypt**: Password hashing security

**Database Schema:**
```sql
-- Users table with authentication
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username TEXT UNIQUE,
    email TEXT UNIQUE,
    password_hash TEXT,
    balance REAL DEFAULT 1000.0,
    role TEXT DEFAULT 'player'
);

-- Game sessions for tracking
CREATE TABLE game_sessions (
    id INTEGER PRIMARY KEY,
    user_id INTEGER,
    game_type TEXT,
    bet_amount REAL,
    result_data TEXT,
    payout REAL,
    timestamp TIMESTAMP
);

-- Security monitoring
CREATE TABLE security_alerts (
    id INTEGER PRIMARY KEY,
    user_id INTEGER,
    alert_type TEXT,
    severity_level TEXT,
    confidence_score REAL,
    details TEXT,
    status TEXT DEFAULT 'open'
);
```

**API Endpoints:**
```python
# Authentication
POST /api/auth/register    # User registration
POST /api/auth/login       # User login
POST /api/auth/logout      # Session termination

# Gaming
POST /api/games/play       # Play any game type
GET  /api/games/history    # User's game history
GET  /api/user/balance     # Current balance

# Admin (Educational Override System)
POST /api/admin/game-override    # Force game outcomes
GET  /api/admin/statistics       # Platform analytics
GET  /api/admin/security-alerts  # Fraud monitoring
```

### Frontend (Vanilla JavaScript)

**Design Principles:**
- **Responsive Design**: Mobile-first approach
- **Real-time Updates**: WebSocket integration
- **Educational Focus**: Clear algorithm explanations
- **Security Awareness**: Transparent operation display

**Key Features:**
1. **Player Interface** (`index.html`):
   - Game selection and play
   - Balance tracking
   - Game history visualization
   - Algorithm education sections

2. **Admin Dashboard** (`admin.html`):
   - Game outcome override system (for demonstration)
   - User activity monitoring
   - Security alert management
   - Statistical analysis tools

## 🎮 Game Override System (Educational Feature)

### Purpose
Demonstrates how gambling platforms could theoretically manipulate outcomes, highlighting the importance of regulatory oversight.

### Implementation
```python
class GameOutcomeManager:
    def set_outcome_override(self, user_id, game_type, force_outcome, duration_minutes):
        """
        Educational demonstration of outcome manipulation
        Shows potential for abuse in unregulated systems
        """
        expiry_time = datetime.now() + timedelta(minutes=duration_minutes)
        self.active_overrides[user_id] = {
            "game_type": game_type,
            "force_outcome": force_outcome,  # "win", "lose", "big_win", "jackpot"
            "expiry_time": expiry_time
        }
```

**Educational Value:**
- Shows how easy manipulation could be
- Demonstrates need for regulatory oversight
- Highlights importance of algorithmic transparency
- Teaches about ethical gaming practices

## 🔒 Security Implementation

### Authentication & Authorization
```python
# JWT Token Generation
def create_access_token(data: dict, expires_delta: timedelta = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=15))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

# Password Security
def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
```

### Data Protection
- **bcrypt**: Industry-standard password hashing
- **JWT**: Stateless authentication tokens
- **Input Validation**: Pydantic models for data validation
- **SQL Injection Prevention**: Parameterized queries

## 📊 Statistical Analysis Features

### Real-time Analytics
```python
@app.get("/api/admin/statistics")
async def get_admin_statistics():
    """
    Educational statistics showing:
    - House edge in action
    - Player behavior patterns
    - Game fairness metrics
    - Security alert trends
    """
```

**Metrics Tracked:**
1. **House Edge Verification**: Actual vs. theoretical edge
2. **Player Behavior**: Betting patterns and session analysis
3. **Game Fairness**: RNG distribution analysis
4. **Security Events**: Fraud detection effectiveness

## 🚀 Getting Started

### Option 1: Docker Setup (Recommended)

**Quick Start:**
```bash
# 1. Navigate to project directory
cd c:\learning_site\gambling

# 2. Start with Docker Compose
docker-compose up -d

# 3. Access the platform
# Player interface: http://localhost:8001
# Admin interface: http://localhost:8001/admin.html
```

For detailed Docker instructions, see [DOCKER_SETUP.md](DOCKER_SETUP.md)

### Option 2: Manual Setup

**Prerequisites:**
```bash
# Python 3.11 or higher
python --version

# Required packages
pip install fastapi uvicorn aiosqlite bcrypt PyJWT python-multipart
```

**Installation & Setup:**
```bash
# 1. Clone or download the project
cd c:\learning_site\gambling

# 2. Install dependencies
pip install -r requirements.txt

# 3. Start the server
cd educational_gaming_algorithms\web_platform\backend
python start_server.py

# 4. Access the platform
# Player interface: http://localhost:8001
# Admin interface: http://localhost:8001/admin.html
```

### Default Credentials
```
Player Account:
- Username: player1
- Password: password123

Admin Account:
- Username: admin
- Password: admin123
```

## 🧠 Learning Objectives

### For Students
1. **Mathematical Understanding**:
   - Probability theory in practice
   - Statistical distributions
   - Expected value calculations
   - House edge mathematics

2. **Programming Concepts**:
   - Object-oriented design
   - API development
   - Database management
   - Web application architecture

3. **Ethical Awareness**:
   - Responsible gaming principles
   - Algorithmic transparency
   - Regulatory importance
   - Social impact of gambling

### For Educators
1. **Curriculum Integration**:
   - Mathematics: Probability and statistics
   - Computer Science: Algorithms and data structures
   - Ethics: Technology and society
   - Economics: Risk and decision theory

2. **Hands-on Learning**:
   - Code analysis and modification
   - Algorithm testing and validation
   - Statistical analysis exercises
   - Ethical discussion prompts

## 🔍 Code Analysis Guide

### Understanding the Slot Machine
```python
# Start here: core/slot_machine.py
def spin(self, bet_amount):
    """
    1. Generate random positions for each reel
    2. Map positions to symbols
    3. Check for winning combinations
    4. Calculate payout based on bet and multiplier
    5. Update session statistics
    """
```

**Study Questions:**
- How does symbol weighting affect RTP?
- Why use cryptographic random numbers?
- How is the house edge maintained?

### Understanding the Web Platform
```python
# Start here: web_platform/backend/main.py
@app.post("/api/games/play")
async def play_game(request: PlayGameRequest, user: dict = Depends(get_current_user)):
    """
    1. Validate user authentication
    2. Check admin overrides (educational feature)
    3. Execute game logic
    4. Update user balance
    5. Log game session
    6. Trigger fraud detection analysis
    """
```

**Study Questions:**
- How does authentication work?
- What is the override system demonstrating?
- How is game fairness ensured?

## 📚 Advanced Topics

### Cryptographic Security
- **Random Number Generation**: `secrets` module vs `random`
- **Hash Functions**: bcrypt vs SHA256 for passwords
- **Token Security**: JWT structure and validation

### Database Design
- **Normalization**: Efficient table structure
- **Indexing**: Query optimization strategies
- **Transactions**: Data consistency guarantees

### Web Security
- **CORS**: Cross-origin resource sharing
- **Input Validation**: Preventing injection attacks
- **Rate Limiting**: Preventing abuse

## 🎯 Project Extensions

### Suggested Improvements
1. **Additional Games**:
   - Poker probability calculations
   - Baccarat shoe simulation
   - Sports betting odds calculation

2. **Advanced Analytics**:
   - Machine learning fraud detection
   - Player clustering analysis
   - Predictive modeling

3. **Enhanced Security**:
   - Two-factor authentication
   - Advanced rate limiting
   - Audit logging system

### Research Topics
1. **Algorithmic Fairness**: How to ensure truly random outcomes
2. **Regulatory Compliance**: Understanding gaming laws and standards
3. **Responsible Gaming**: Technology solutions for problem gambling
4. **Cryptographic Verification**: Provably fair gaming systems

## 📖 References & Further Reading

### Academic Sources
- "The Mathematics of Gambling" - Edward Thorp
- "Probability Theory and Mathematical Statistics" - Hogg & Craig
- "Introduction to Algorithms" - Cormen, Leiserson, Rivest, Stein

### Technical Documentation
- FastAPI: https://fastapi.tiangolo.com/
- SQLite: https://www.sqlite.org/docs.html
- JWT: https://jwt.io/introduction/
- bcrypt: https://en.wikipedia.org/wiki/Bcrypt

### Regulatory Information
- Gaming Control Boards: Understanding oversight
- Responsible Gaming Organizations: Problem gambling prevention
- Fair Gaming Standards: Industry best practices

## ⚖️ Legal & Ethical Considerations

### Educational Use Only
This project is designed exclusively for educational purposes:
- No real money transactions
- No actual gambling functionality
- Demonstrates potential for manipulation
- Emphasizes need for regulation

### Ethical Guidelines
When studying this code:
1. **Understand the Risks**: Gambling can be addictive
2. **Promote Transparency**: Support algorithmic openness
3. **Advocate for Regulation**: Understand why oversight matters
4. **Practice Responsibility**: Never use knowledge harmfully

### Responsible Gaming Resources
- National Council on Problem Gambling: https://www.ncpgambling.org/
- Gamblers Anonymous: https://www.gamblersanonymous.org/
- International Centre for Youth Gambling: https://www.youthgambling.com/

---

## 🤝 Contributing to Learning

This project encourages educational contributions:
- Code improvements and optimizations
- Additional algorithm implementations
- Enhanced documentation
- Educational exercise development

Remember: The goal is learning and understanding, not enabling harmful gambling practices.

---

**Educational Gaming Algorithms Platform - For Learning Purposes Only**
*Understanding algorithms to promote transparency and responsible gaming*
