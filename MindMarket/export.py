# -*- coding: utf-8 -*-

from pathlib import Path
import pandas as pd


def salva_risultati_csv(
    risultati,
    percorso_file="output/risultati_simulazione.csv"
):
    cartella_output = Path(percorso_file).parent
    cartella_output.mkdir(parents=True, exist_ok=True)

    dati = pd.DataFrame(risultati)
    dati.to_csv(percorso_file, index=False, encoding="utf-8-sig")

    print(f"Risultati salvati nel file: {Path(percorso_file).resolve()}")