"""
Educational Gaming Algorithms - Setup Script

This script helps set up the educational environment and runs
initial demonstrations.

⚠️ FOR EDUCATIONAL PURPOSES ONLY ⚠️
"""

import os
import sys
import subprocess
import platform


def print_header():
    """Print educational header"""
    print("🎓 Educational Gaming Algorithms Setup")
    print("=" * 50)
    print("Setting up educational environment...")
    print()


def check_python_version():
    """Check if Python version is suitable"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8 or higher is required")
        print(f"   Current version: {version.major}.{version.minor}.{version.micro}")
        return False
    
    print(f"✅ Python version: {version.major}.{version.minor}.{version.micro}")
    return True


def install_requirements():
    """Install required packages"""
    print("\n📦 Installing requirements...")
    
    try:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-r", "requirements.txt"
        ])
        print("✅ Requirements installed successfully")
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to install requirements")
        print("   Please run manually: pip install -r requirements.txt")
        return False


def create_directories():
    """Create necessary directories"""
    print("\n📁 Creating directories...")
    
    directories = [
        "examples",
        "docs",
        "src/__pycache__",
        "src/core/__pycache__",
        "src/games/__pycache__",
        "src/security/__pycache__",
        "src/database/__pycache__"
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
    
    print("✅ Directories created")


def run_basic_test():
    """Run basic functionality test"""
    print("\n🧪 Running basic tests...")
    
    try:
        # Test imports
        from src.core.rng import CryptographicRNG
        from src.core.mathematics import ProbabilityCalculator
        from src.games.implementations import SlotMachine
        from src.security.fraud_detection import FraudDetectionEngine
        
        # Quick functionality test
        rng = CryptographicRNG()
        result = rng.generate_secure_random()
        
        calc = ProbabilityCalculator()
        prob = calc.calculate_basic_probability(1, 6)
        
        slot = SlotMachine()
        spin_result = slot.spin()
        
        fraud = FraudDetectionEngine()
        
        print("✅ All modules imported successfully")
        print(f"   RNG test: {result.value:.4f}")
        print(f"   Probability test: {prob.probability:.4f}")
        print(f"   Slot test: {len(spin_result.result_data['symbols'])} symbols")
        print(f"   Fraud detector initialized")
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False


def show_next_steps():
    """Show what to do next"""
    print("\n🚀 Setup Complete! Next Steps:")
    print("=" * 50)
    print("1. Run the main educational demo:")
    print("   python main.py")
    print()
    print("2. Try specific modules:")
    print("   python examples/demo_rng.py")
    print("   python -m src.core.rng")
    print("   python -m src.core.mathematics")
    print("   python -m src.games.implementations")
    print()
    print("3. Read the educational documentation:")
    print("   EDUCATIONAL_README.md")
    print()
    print("⚠️  Remember: This is for EDUCATIONAL PURPOSES ONLY!")
    print("   Never use for actual gambling operations.")


def main():
    """Main setup function"""
    print_header()
    
    # Educational disclaimer
    print("⚠️  EDUCATIONAL DISCLAIMER ⚠️")
    print("This project is for educational and learning purposes only.")
    print("It demonstrates technical concepts in gaming algorithms.")
    print("DO NOT use this for actual gambling operations!")
    print()
    
    consent = input("Do you understand this is for education only? (yes/no): ")
    if consent.lower().strip() != 'yes':
        print("Setup cancelled. Please only use for educational purposes.")
        return
    
    success = True
    
    # Check Python version
    if not check_python_version():
        success = False
    
    # Install requirements
    if success:
        if not install_requirements():
            success = False
    
    # Create directories
    if success:
        create_directories()
    
    # Run tests
    if success:
        if not run_basic_test():
            success = False
    
    # Show results
    print("\n" + "=" * 50)
    if success:
        print("🎉 Educational setup completed successfully!")
        show_next_steps()
    else:
        print("❌ Setup encountered issues.")
        print("Please check error messages above and try again.")
        print()
        print("Common solutions:")
        print("- Ensure Python 3.8+ is installed")
        print("- Check internet connection for package downloads")
        print("- Try running as administrator if permission errors")


if __name__ == "__main__":
    main()
