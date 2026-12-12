"""Where a script file is: script/full/NAME (our working copy with the game's Japanese; not in git) if it exists,
else script/en/NAME (the English-only copy in git, made by tools/strip_script.py)."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def path(name):
    full = os.path.join(ROOT, "script", "full", name)
    return full if os.path.exists(full) else os.path.join(ROOT, "script", "en", name)
