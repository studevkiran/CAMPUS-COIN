# Import the Flask app from the parent directory
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import app

# Vercel will call this as a WSGI app
# The 'app' variable is what Vercel expects
