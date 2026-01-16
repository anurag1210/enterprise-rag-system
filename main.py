import subprocess
import sys
from pathlib import Path

INDEX_DIR = Path("data/index/napoleon_hill_faiss")

def run(cmd: list[str]):
    print(f"\n$ {' '.join(cmd)}")
    r = subprocess.run(cmd)
    if r.returncode != 0:
        sys.exit(r.returncode)

def main():
    mode = (sys.argv[1] if len(sys.argv) > 1 else "cli").lower()

    if not INDEX_DIR.exists():
        print("[INFO] Vector index not found. Building it now...")
        run([sys.executable, "scripts/build_index.py"])

    if mode == "ui":
        run(["streamlit", "run", "app.py"])
    else:
        run([sys.executable, "scripts/ask.py"])

if __name__ == "__main__":
    main()