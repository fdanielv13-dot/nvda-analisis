#!/bin/bash
cd ~/proyectos/nvda-analisis || exit 1
source .venv/bin/activate
python src/incorporar.py "$@"
