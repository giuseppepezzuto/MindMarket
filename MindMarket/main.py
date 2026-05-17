# -*- coding: utf-8 -*-

import sys

from config import ConfigurazioneScenario
from model import MercatoSimulato
from export import salva_risultati_csv
from charts import genera_grafici


def crea_scenari():
    mercato_normale = ConfigurazioneScenario(
        nome="Mercato normale",
        giorni_simulazione=365,
        scorte_iniziali=1700,
        capacita_massima_scorte=2300,
        rifornimento_giornaliero=111,
        prezzo_iniziale=10,
        segnale_rischio_iniziale=0.0,
        usa_llm=False,
        numero_agenti_llm=0,
        seme_casuale=42
    )

    panic_buying = ConfigurazioneScenario(
        nome="Panic buying",
        giorni_simulazione=365,
        scorte_iniziali=1700,
        capacita_massima_scorte=2300,
        rifornimento_giornaliero=112,
        prezzo_iniziale=10,
        segnale_rischio_iniziale=0.02,
        giorno_evento_panico=90,
        aumento_rischio_panico=0.32,
        riduzione_scorte_panico=0.10,
        durata_effetto_panico=40,
        decadimento_rischio_giornaliero=0.008,
        usa_llm=True,
        numero_agenti_llm=10,
        intervallo_giorni_llm=15,
        modello_llm="llama3.2:1b",
        seme_casuale=42
    )

    shock_finanziario = ConfigurazioneScenario(
        nome="Shock finanziario",
        giorni_simulazione=365,
        scorte_iniziali=1700,
        capacita_massima_scorte=2300,
        rifornimento_giornaliero=111,
        prezzo_iniziale=10,
        segnale_rischio_iniziale=0.0,
        giorno_shock_finanziario=90,
        aumento_disponibilita=0.50,
        spinta_domanda_finanziaria=0.35,
        durata_spinta_finanziaria=75,
        decadimento_spinta_finanziaria_giornaliero=0.004,
        usa_llm=True,
        numero_agenti_llm=10,
        intervallo_giorni_llm=15,
        modello_llm="llama3.2:1b",
        seme_casuale=42
    )

    return [
        mercato_normale,
        panic_buying,
        shock_finanziario
    ]


def stampa_titolo():
    print("=" * 80)
    print(" MINDMARKET - SIMULAZIONE MULTI-AGENTE")
    print("=" * 80)
    print("Popolazione simulata: 100 agenti")
    print("Durata simulazione: 365 giorni")
    print("Scenari: mercato normale, panic buying, shock finanziario")
    print("=" * 80)
    print()


def aggiorna_progress_bar(nome_scenario, giorno_corrente, giorni_totali):
    larghezza_barra = 35

    percentuale = giorno_corrente / giorni_totali
    blocchi_pieni = int(larghezza_barra * percentuale)
    blocchi_vuoti = larghezza_barra - blocchi_pieni

    barra = "#" * blocchi_pieni + "-" * blocchi_vuoti
    percentuale_testo = int(percentuale * 100)

    testo = (
        f"\rScenario: {nome_scenario:<20} "
        f"[{barra}] "
        f"{percentuale_testo:3d}% "
        f"giorno {giorno_corrente}/{giorni_totali}"
    )

    sys.stdout.write(testo)
    sys.stdout.flush()


def esegui_scenario(configurazione):
    print(f"Avvio scenario: {configurazione.nome}")

    if configurazione.usa_llm:
        print(
            f"LLM attivo: {configurazione.numero_agenti_llm} agenti "
            f"con modello {configurazione.modello_llm}"
        )
    else:
        print("LLM non attivo per questo scenario")

    mercato = MercatoSimulato(configurazione)

    for giorno in range(1, configurazione.giorni_simulazione + 1):
        mercato.step()

        aggiorna_progress_bar(
            configurazione.nome,
            giorno,
            configurazione.giorni_simulazione
        )

    print()
    print(f"Scenario completato: {configurazione.nome}")
    print("-" * 80)

    return mercato.risultati


def stampa_riepilogo(risultati):
    print()
    print("=" * 80)
    print(" RIEPILOGO SIMULAZIONE")
    print("=" * 80)

    scenari = {}

    for risultato in risultati:
        nome_scenario = risultato["scenario"]

        if nome_scenario not in scenari:
            scenari[nome_scenario] = []

        scenari[nome_scenario].append(risultato)

    for nome_scenario, righe in scenari.items():
        totale_acquisti = sum(riga["acquisti_totali"] for riga in righe)
        prezzo_massimo = max(riga["prezzo"] for riga in righe)
        prezzo_medio = sum(riga["prezzo"] for riga in righe) / len(righe)
        scorte_minime = min(riga["scorte"] for riga in righe)

        domanda_insoddisfatta_totale = sum(
            riga["domanda_insoddisfatta"] for riga in righe
        )

        massimo_agenti_oltre_fabbisogno = max(
            riga["agenti_oltre_fabbisogno"] for riga in righe
        )

        numero_agenti_llm = max(riga["numero_agenti_llm"] for riga in righe)

        print()
        print(f"Scenario: {nome_scenario}")
        print(f"  Totale acquisti: {totale_acquisti:.2f}")
        print(f"  Prezzo medio: {prezzo_medio:.2f}")
        print(f"  Prezzo massimo: {prezzo_massimo:.2f}")
        print(f"  Scorte minime: {scorte_minime:.2f}")
        print(f"  Domanda insoddisfatta totale: {domanda_insoddisfatta_totale:.2f}")
        print(f"  Numero agenti LLM: {numero_agenti_llm}")
        print(f"  Massimo agenti oltre fabbisogno: {massimo_agenti_oltre_fabbisogno}")

    print()
    print("=" * 80)


def main():
    stampa_titolo()

    tutti_i_risultati = []

    for configurazione in crea_scenari():
        risultati_scenario = esegui_scenario(configurazione)
        tutti_i_risultati.extend(risultati_scenario)

    print()
    print("Generazione file CSV...")
    salva_risultati_csv(tutti_i_risultati)

    print()
    print("Generazione grafici...")
    genera_grafici(tutti_i_risultati)

    stampa_riepilogo(tutti_i_risultati)

    print()
    print("Simulazione completata correttamente.")
    print("I risultati sono disponibili nella cartella output.")


if __name__ == "__main__":
    main()