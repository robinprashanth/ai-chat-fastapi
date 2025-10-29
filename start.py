#!/usr/bin/env python3
"""
Start script for AI Chat API
"""

import os
import sys
import uvicorn
from pathlib import Path

# Add src to Python path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

# Set environment variables
os.environ.setdefault("DEBUG", "True")
os.environ.setdefault("HOST", "0.0.0.0")
os.environ.setdefault("PORT", "8000")

def main():
    """Main function to start the application."""
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    debug = os.getenv("DEBUG", "True").lower() == "true"
    
    print(f"🚀 Starting AI Chat API")
    print(f"📁 Source directory: {src_path}")
    print(f"🌐 Host: {host}")
    print(f"🔌 Port: {port}")
    print(f"🔧 Debug mode: {debug}")
    print(f"📚 API docs: http://{host}:{port}/docs")
    print(f"📖 ReDoc: http://{host}:{port}/redoc")
    print(f"🏥 Health check: http://{host}:{port}/health")
    print("=" * 50)
    
    # Import and run the app
    from app.main import app
    
    uvicorn.run(
        "app.main:app",
        host=host,
        port=port,
        reload=debug,
        log_level="info" if debug else "warning"
    )

if __name__ == "__main__":
    main()
