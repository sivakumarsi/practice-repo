"""Load either your exercise or the reference solution in tests.

    pytest modules/03_agent_loop              # tests YOUR exercise.py
    SOLUTION=1 pytest modules/03_agent_loop   # tests solution.py
"""
import importlib.util
import os
import sys
from pathlib import Path


def load(test_file: str, name: str | None = None):
    folder = Path(test_file).parent
    name = name or ("solution" if os.environ.get("SOLUTION") else "exercise")
    path = folder / f"{name}.py"
    mod_name = f"{folder.name}_{name}"
    spec = importlib.util.spec_from_file_location(mod_name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(folder))
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.path.remove(str(folder))
    return mod
