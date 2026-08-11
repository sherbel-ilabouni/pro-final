# Vercel Flask entrypoint
# Vercel detects Flask automatically when the application instance is exported from app.py.
from main import app

__all__ = ["app"]
