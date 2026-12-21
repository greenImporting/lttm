"""
this module will check if necessary files exist,
and if not, create them!
"""
import shutil
from api import app_dir
from pathlib import Path


files = [
    (app_dir / ".env", app_dir / ".env.example"),
]


def env_exists() -> bool:
    """checks if necessary files exist, touch and fill if not"""
    for file, template in files:
        file.parent.mkdir(parents=True, exist_ok=True)
        if not file.exists():
            shutil.copy(template,file)
            return False
    return True

