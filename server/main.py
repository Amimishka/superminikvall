"""Run the original Python 3.11 application extracted from main.exe on macOS."""

import os
from pathlib import Path
import runpy
import sys
from unittest.mock import patch

from flask import Flask


def main():
    if sys.version_info[:2] != (3, 11):
        raise SystemExit("Нужен Python 3.11. Запусти npm run server из папки проекта.")
    directory = Path(__file__).resolve().parent
    os.chdir(directory)
    # Only replace the startup call: routes, models and handlers stay original.
    with patch.object(Flask, "run"):
        namespace = runpy.run_path(str(directory / "original_main.pyc"), run_name="__main__")
    port = int(os.environ.get("PORT", "5001"))
    print(f"Сервер из main.exe: http://127.0.0.1:{port}", flush=True)
    namespace["app"].run(host="127.0.0.1", port=port)


if __name__ == "__main__":
    main()
