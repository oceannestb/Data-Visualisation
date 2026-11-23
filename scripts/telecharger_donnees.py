import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.donnees import telecharger_si_absent

if __name__ == "__main__":
    dossier = telecharger_si_absent()
    print(f"Données disponibles dans : {dossier}")
