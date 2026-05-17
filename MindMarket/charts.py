# -*- coding: utf-8 -*-

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt


MESI = [
    "Gen", "Feb", "Mar", "Apr", "Mag", "Giu",
    "Lug", "Ago", "Set", "Ott", "Nov", "Dic"
]

CENTRO_MESI = [
    15,
    45,
    74,
    105,
    135,
    166,
    196,
    227,
    258,
    288,
    319,
    349
]


def crea_grafico_lineare(
    risultati,
    colonna_y,
    titolo,
    etichetta_y,
    nome_file,
    cartella_output="output"
):
    cartella = Path(cartella_output)
    cartella.mkdir(parents=True, exist_ok=True)

    dati = pd.DataFrame(risultati)

    if dati.empty:
        print("Nessun dato disponibile per creare il grafico.")
        return

    plt.figure(figsize=(11, 6))

    for nome_scenario, gruppo in dati.groupby("scenario"):
        gruppo = gruppo.sort_values("giorno")

        plt.plot(
            gruppo["giorno"],
            gruppo[colonna_y],
            label=nome_scenario
        )

    plt.axvline(
        x=90,
        linestyle="--",
        linewidth=1,
        label="Giorno evento"
    )

    plt.title(titolo)
    plt.xlabel("Mese della simulazione")
    plt.ylabel(etichetta_y)

    plt.xticks(CENTRO_MESI, MESI)

    plt.legend()
    plt.grid(True)
    plt.tight_layout()

    percorso_file = cartella / nome_file
    plt.savefig(percorso_file, dpi=300)
    plt.close()

    print(f"Grafico salvato: {percorso_file}")


def genera_grafici(risultati):
    crea_grafico_lineare(
        risultati=risultati,
        colonna_y="scorte",
        titolo="Andamento delle scorte residue",
        etichetta_y="Scorte residue",
        nome_file="stock_residuo.png"
    )

    crea_grafico_lineare(
        risultati=risultati,
        colonna_y="prezzo",
        titolo="Andamento del prezzo del bene",
        etichetta_y="Prezzo del bene",
        nome_file="prezzo_bene.png"
    )

    crea_grafico_lineare(
        risultati=risultati,
        colonna_y="acquisti_totali",
        titolo="Quantita acquistata per giorno",
        etichetta_y="Quantita acquistata",
        nome_file="quantita_acquistata.png"
    )

    crea_grafico_lineare(
        risultati=risultati,
        colonna_y="agenti_oltre_fabbisogno",
        titolo="Agenti che acquistano oltre il fabbisogno",
        etichetta_y="Numero di agenti",
        nome_file="agenti_oltre_fabbisogno.png"
    )