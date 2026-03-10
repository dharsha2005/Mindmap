#!/usr/bin/env python3
"""
Web Interface Launcher
Simple script to run the Flask web application.
"""

import os
import sys

# Add current directory to path
sys.path.insert(0, os.path.dirname(__file__))

from web import app

if __name__ == '__main__':
    print("=" * 60)
    print("    Mind Map Generator - Web Interface")
    print("=" * 60)
    print()
    print("Starting Flask web server...")
    print("Access the application at: http://localhost:5000")
    print()
    print("Press Ctrl+C to stop the server")
    print()

    # Run the Flask app
    app.run(debug=True, host='0.0.0.0', port=5000)