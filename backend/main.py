"""
Entry point for the research_agent Flask backend.

Run (development):
    python main.py

Run (production via gunicorn):
    gunicorn -w 4 -b 0.0.0.0:$PORT main:app
"""
import os
from dotenv import load_dotenv

load_dotenv()

from app import create_app

app = create_app()

if __name__ == "__main__":
    port  = int(os.getenv("PORT", 5000))
    debug = os.getenv("FLASK_DEBUG", "0") == "1"
    app.run(host="0.0.0.0", port=port, debug=debug)
