#!/bin/bash
cd ~/proyectos/nvda-analisis || exit 1
source .venv/bin/activate
python src/descargar.py
[ -f src/crear_db.py ] && python src/crear_db.py
jupyter lab notebooks/Nvidia.ipynb
