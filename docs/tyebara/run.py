"""TYEBARA — Entry point (normal + EXE PyInstaller)"""
import sys
import os
from pathlib import Path

IS_FROZEN = getattr(sys, "frozen", False)

if IS_FROZEN:
    # Mode EXE — ouvre navigateur automatiquement
    base_dir = Path(sys.executable).parent
    os.chdir(base_dir)
    import threading, webbrowser, time
    def _open_browser():
        time.sleep(2.0)
        webbrowser.open("http://localhost:8000")
    threading.Thread(target=_open_browser, daemon=True).start()

import uvicorn
from backend.app.main import app
from backend.app.config import PORT

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=PORT, log_level="info")
