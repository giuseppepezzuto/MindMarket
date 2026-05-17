# -*- coding: utf-8 -*-

import json
import re
import ollama


class MotoreDecisionaleOllama:
    def __init__(self, modello="llama3.2:1b"):
        self.modello = modello

    def valuta_intensita_accumulo(
        self,
        gruppo_sociale,
        giorno,
        prezzo,
        scorte,
        capacita_massima_scorte,
        segnale_rischio,
        acquisto_medio_precedente,
        fabbisogno_giornaliero,
        quantita_posseduta,
        scorta_normale,
        scorta_massima
    ):
        prompt = f"""
Sei il motore decisionale di un agente consumatore in una simulazione di mercato.

Devi restituire solo un JSON valido con un valore numerico chiamato intensita_accumulo compreso tra 0 e 1.

Significato:
- 0 = comportamento normale, nessun accumulo extra.
- 1 = massima tendenza ad accumulare, sempre rispettando la scorta massima.

Dati agente:
- gruppo sociale: {gruppo_sociale}
- fabbisogno giornaliero: {fabbisogno_giornaliero:.2f}
- quantita posseduta: {quantita_posseduta:.2f}
- scorta normale: {scorta_normale:.2f}
- scorta massima: {scorta_massima:.2f}

Dati mercato:
- giorno: {giorno}
- prezzo: {prezzo:.2f}
- scorte disponibili: {scorte:.2f}
- capacita massima scorte: {capacita_massima_scorte:.2f}
- segnale rischio: {segnale_rischio:.2f}
- acquisto medio precedente: {acquisto_medio_precedente:.2f}

Regole:
- Se il mercato e stabile, intensita_accumulo deve essere bassa.
- Se il rischio e alto, le scorte sono basse o gli altri hanno comprato molto, il valore puo aumentare.
- Non devi decidere direttamente la quantita acquistata.
- Non devi superare la scorta massima.
- Rispondi solo in JSON.

Formato obbligatorio:
{{"intensita_accumulo": 0.0}}
"""

        try:
            risposta = ollama.chat(
                model=self.modello,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                options={
                    "temperature": 0.2,
                    "num_predict": 80
                }
            )

            contenuto = risposta["message"]["content"].strip()

            try:
                dati = json.loads(contenuto)
                valore = float(dati.get("intensita_accumulo", 0.0))
            except Exception:
                valore = self._estrai_numero(contenuto)

            valore = max(0.0, min(1.0, valore))
            return valore

        except Exception as errore:
            print("Errore Ollama:", errore)
            return 0.0

    def _estrai_numero(self, testo):
        numeri = re.findall(r"0(?:\.\d+)?|1(?:\.0+)?", testo)

        if not numeri:
            return 0.0

        try:
            return float(numeri[0])
        except Exception:
            return 0.0