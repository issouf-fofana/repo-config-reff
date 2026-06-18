#!/bin/bash
cd "$(dirname "$0")"
python3 convert_to_csv.py
echo
read -p "Appuyez sur Entree pour fermer..."
