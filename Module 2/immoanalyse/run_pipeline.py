"""Execute tout le projet de bout en bout : notebook (comp 1 a 9) puis tests unitaires.
Usage :  python run_pipeline.py"""
import subprocess, sys
from pathlib import Path
racine = Path(__file__).resolve().parent
nb = racine / "notebooks" / "02_preparation_analyse.ipynb"
subprocess.run([sys.executable, "-m", "nbconvert", "--to", "notebook", "--execute", "--inplace",
                "--ExecutePreprocessor.timeout=900", str(nb)], check=True, cwd=racine)
subprocess.run([sys.executable, "-m", "pytest", "tests", "-q"], check=True, cwd=racine)
print("OK : notebook execute, sorties et modele regeneres, tests passes.")
