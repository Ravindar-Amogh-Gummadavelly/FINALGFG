"""Pytest configuration — add the backend directory to sys.path."""
import sys
import os

# Ensure backend root is importable
sys.path.insert(0, os.path.dirname(__file__))
