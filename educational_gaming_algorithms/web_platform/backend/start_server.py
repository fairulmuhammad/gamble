#!/usr/bin/env python3
"""
Start script for the Educational Gaming Algorithms Platform
This script handles the initialization and startup of the FastAPI server
"""

import sys
import os
import logging
import uvicorn
from pathlib import Path

# Add the educational_gaming_algorithms to Python path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, os.path.abspath('../../../'))

# Configure logging for Docker environment
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

# Add file logging if logs directory exists
logs_dir = Path('/app/logs')
if logs_dir.exists():
    logging.getLogger().addHandler(
        logging.FileHandler('/app/logs/server.log')
    )

logger = logging.getLogger(__name__)

def main():
    """Main startup function"""
    try:
        logger.info("🎓 Starting Educational Gaming Platform")
        logger.info("⚠️  FOR EDUCATIONAL PURPOSES ONLY")
        logger.info("Access at: http://localhost:8001")
        
        # Import the FastAPI app
        from main import app
        
        # Run the server
        uvicorn.run(
            app,
            host="0.0.0.0",
            port=8001,
            log_level="info",
            access_log=True
        )
        
    except Exception as e:
        logger.error(f"Failed to start server: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
