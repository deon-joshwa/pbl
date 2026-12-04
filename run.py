"""Entry point for the AquaPriority application.

Run with:  python run.py
Then open: http://127.0.0.1:5000
"""
from app import create_app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
