#!/usr/bin/env python3
"""
Local development runner for MCP server.
Loads environment variables from .env file and runs the server.
"""

import os
import sys
from pathlib import Path

def load_env_file():
    """Load environment variables from .env file if it exists."""
    env_file = Path('.env')
    if env_file.exists():
        print(f"Loading environment variables from {env_file}")
        try:
            from dotenv import load_dotenv
            load_dotenv(env_file)
            return True
        except ImportError:
            print("Warning: python-dotenv not installed. Install with: pip install python-dotenv")
            return False
    else:
        print("Warning: .env file not found. Create one from .env.template")
        return False

def check_required_env_vars():
    """Check if all required environment variables are set."""
    required_vars = ["JIRA_EMAIL", "JIRA_API_TOKEN", "CONFLUENCE_API_TOKEN"]
    missing = []
   
    for var in required_vars:
        if not os.getenv(var):
            missing.append(var)
   
    if missing:
        print(f"Error: Missing required environment variables: {', '.join(missing)}")
        print("Please set these in your .env file or environment")
        return False
   
    return True

def main():
    """Main entry point for local development."""
    print("=== MCP Server Local Development Runner ===")
   
    # Try to load .env file
    load_env_file()
   
    # Check required environment variables
    if not check_required_env_vars():
        sys.exit(1)
   
    # Import and run the server
    try:
        from server import main as server_main
        print("Starting MCP server...")
        server_main()
    except ImportError as e:
        print(f"Error importing server: {e}")
        print("Make sure server.py is in the same directory")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nServer stopped by user")
    except Exception as e:
        print(f"Error running server: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()