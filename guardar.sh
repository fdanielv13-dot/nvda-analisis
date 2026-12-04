#!/bin/bash
cd ~/proyectos/nvda-analisis || exit 1
git add .
git commit -m "Avance $(date +%F)"
git push
