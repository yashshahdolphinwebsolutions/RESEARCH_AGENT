"""
Database migration helper script.

Usage:
    python scripts/init_db.py          # Create all tables
    python scripts/init_db.py --reset  # Drop and recreate (CAUTION: destroys data)
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app import create_app
from app.extensions import db


def init_db(reset: bool = False):
    app = create_app()
    with app.app_context():
        if reset:
            print("⚠️  Dropping all tables...")
            db.drop_all()
        print("Creating all tables...")
        db.create_all()
        print("✅ Database tables created successfully.")


if __name__ == "__main__":
    reset = "--reset" in sys.argv
    init_db(reset=reset)
