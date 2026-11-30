import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.data import download_if_missing 

if __name__ == "__main__":
    folder = download_if_missing()
    print(f"Data available in: {folder}")
