import os
import sys
from pathlib import Path

# keep data next to the .exe when packaged
app_file = sys.executable if getattr(sys, "frozen", False) else __file__
os.chdir(Path(app_file).resolve().parent)

from src.ui.main_window import main

main()
