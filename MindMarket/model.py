# -*- coding: utf-8 -*-

import random
import mesa

from agents import AgenteConsumatore
from config import ConfigurazioneScenario, crea_gruppi_popolazione
from llm_client import MotoreDecisionaleOllama


class MercatoSimulato(mesa.Model):
    def __init__(self, configurazione: ConfigurazioneScenario):
        super().__init__()

        self.configurazione = configurazione

        random.seed(configurazione.seme_casuale)

        self.scorte_iniziali = configurazione.scorte_iniziali
        self.capacita_massima_scorte = configurazione.capacita_massima_scorte
        self.scorte = configurazione.scorte_iniziali

        self.prezzo_iniziale = configurazione.prezzo_iniziale
        self.prezzo = configurazione.prezzo_iniziale

        self.segnale_rischio_base = configurazione.segnale_rischio_iniziale
        self.segnale_rischio = configurazione.segnale_rischio_iniziale

        self.spinta_domanda_finanziaria = 0.0

        self.giorno_fine_panico = None
        self.giorno_fine_spinta_finanziaria = None

        self.giorno_corrente = 1

        self.acquisto_medio_precedente = 0.0
        self.fabbisogno_medio = 0.0

        self.evento_corrente = "nessuno"
        self.risultati = []

        if self.configurazione.usa_llm:
            self.motore_llm = MotoreDecisionaleOllama(
                modello=self.configurazione.modello_llm
            )
        else:
            self.motore_llm = None

        self.crea_agenti()

    def crea_agenti(self):
        fabbisogni = []

        for gruppo in crea_gruppi_popolazione():
            for _ in range(gruppo.numero_persone):
                stipendio = random.uniform(
                    gruppo.stipendio_mensile_medio * 0.90,
                    gruppo.stipendio_mensile_medio * 1.10
                )

                giorno_stipendio_mese = random.randint(1, 28)

                fabbisogno = random.uniform(
                    gruppo.fabbisogno_giornaliero_medio * 0.90,
                    gruppo.fabbisogno_giornaliero_medio * 1.10
                )

                sensibilita_prezzo = random.uniform(
                    gruppo.sensibilita_prezzo_media * 0.85,
                    gruppo.sensibilita_prezzo_media * 1.15
                )

                sensibilita_rischio = random.uniform(
                    gruppo.sensibilita_rischio_media * 0.85,
                    gruppo.sensibilita_rischio_media * 1.15
                )

                propensione_imitazione = random.uniform(
                    gruppo.propensione_imitazione_media * 0.85,
                    gruppo.propensione_imitazione_media * 1.15
                )

                fabbisogni.append(fabbisogno)

                AgenteConsumatore(
                    model=self,
                    gruppo_sociale=gruppo.nome,
                    stipendio_mensile=stipendio,
                    giorno_stipendio_mese=giorno_stipendio_mese,
                    fabbisogno_giornaliero=fabbisogno,
                    sensibilita_prezzo=sensibilita_prezzo,
                    sensibilita_rischio=sensibilita_rischio,
                    propensione_imitazione=propensione_imitazione,
                    giorni_scorta_normale=gruppo.giorni_scorta_normale,
                    giorni_scorta_massima=gruppo.giorni_scorta_massima
                )

        self.fabbisogno_medio = sum(fabbisogni) / len(fabbisogni)

        if self.configurazione.usa_llm:
            agenti = list(self.agents)
            random.shuffle(agenti)

            numero_agenti_llm = min(
                self.configurazione.numero_agenti_llm,
                len(agenti)
            )

            for agente in agenti[:numero_agenti_llm]:
                agente.usa_llm = True

    def applica_eventi_esterni(self):
        self.evento_corrente = "nessuno"

        if (
            self.configurazione.giorno_evento_panico is not None
            and self.giorno_corrente == self.configurazione.giorno_evento_panico
        ):
            self.segnale_rischio = min(
                1.0,
                self.segnale_rischio
                + self.configurazione.aumento_rischio_panico
            )

            riduzione = (
                self.scorte
                * self.configurazione.riduzione_scorte_panico
            )

            self.scorte = max(0.0, self.scorte - riduzione)

            self.giorno_fine_panico = (
                self.giorno_corrente
                + self.configurazione.durata_effetto_panico
            )

            self.evento_corrente = "panic_buying"

        if (
            self.configurazione.giorno_shock_finanziario is not None
            and self.giorno_corrente == self.configurazione.giorno_shock_finanziario
        ):
            for agente in self.agents:
                agente.disponibilita_economica += (
                    agente.stipendio_mensile
                    * self.configurazione.aumento_disponibilita
                )

            self.spinta_domanda_finanziaria = (
                self.configurazione.spinta_domanda_finanziaria
            )

            self.giorno_fine_spinta_finanziaria = (
                self.giorno_corrente
                + self.configurazione.durata_spinta_finanziaria
            )

            self.evento_corrente = "shock_finanziario"

    def aggiorna_effetti_temporanei(self):
        if self.giorno_fine_panico is not None:
            if self.giorno_corrente <= self.giorno_fine_panico:
                self.segnale_rischio = max(
                    self.segnale_rischio_base,
                    self.segnale_rischio
                    - self.configurazione.decadimento_rischio_giornaliero
                )
            else:
                self.segnale_rischio = self.segnale_rischio_base

        if self.giorno_fine_spinta_finanziaria is not None:
            if self.giorno_corrente <= self.giorno_fine_spinta_finanziaria:
                self.spinta_domanda_finanziaria = max(
                    0.0,
                    self.spinta_domanda_finanziaria
                    - self.configurazione.decadimento_spinta_finanziaria_giornaliero
                )
            else:
                self.spinta_domanda_finanziaria = 0.0

    def fase_stipendi(self):
        for agente in self.agents:
            agente.ricevi_stipendio(self.giorno_corrente)

    def fase_consumo(self):
        for agente in self.agents:
            agente.consuma_bene()

    def fase_decisione(self):
        for agente in self.agents:
            agente.calcola_quantita_desiderata()

    def fase_acquisto(self):
        agenti = list(self.agents)
        random.shuffle(agenti)

        for agente in agenti:
            agente.acquista()

    def aggiorna_prezzo(self, domanda_totale, acquisti_totali):
        numero_agenti = len(self.agents)
        domanda_attesa = self.fabbisogno_medio * numero_agenti

        if domanda_attesa <= 0:
            return

        rapporto_domanda = domanda_totale / domanda_attesa

        domanda_insoddisfatta = max(0.0, domanda_totale - acquisti_totali)

        if domanda_totale > 0:
            rapporto_domanda_insoddisfatta = domanda_insoddisfatta / domanda_totale
        else:
            rapporto_domanda_insoddisfatta = 0.0

        rapporto_scorte = self.scorte / self.capacita_massima_scorte

        if rapporto_scorte < 0.35:
            pressione_scorte = (0.35 - rapporto_scorte) / 0.35
        else:
            pressione_scorte = 0.0

        pressione_domanda = max(0.0, rapporto_domanda - 1.0)
        pressione_finanziaria = self.spinta_domanda_finanziaria

        variazione_target = (
            0.06 * pressione_domanda
            + 0.12 * pressione_scorte
            + 0.10 * rapporto_domanda_insoddisfatta
            + 0.40 * pressione_finanziaria
            + 0.16 * self.segnale_rischio
        )

        prezzo_target = self.prezzo_iniziale * (1.0 + variazione_target)

        prezzo_minimo = self.prezzo_iniziale * 0.98
        prezzo_massimo = self.prezzo_iniziale * 1.80

        prezzo_target = min(
            prezzo_massimo,
            max(prezzo_minimo, prezzo_target)
        )

        forza_aggiustamento = 0.035

        self.prezzo = (
            self.prezzo
            + forza_aggiustamento * (prezzo_target - self.prezzo)
        )

    def rifornisci_scorte(self):
        variazione = random.uniform(-0.02, 0.02)

        rifornimento_effettivo = (
            self.configurazione.rifornimento_giornaliero
            * (1.0 + variazione)
        )

        self.scorte = min(
            self.capacita_massima_scorte,
            self.scorte + rifornimento_effettivo
        )

    def calcola_metriche_agenti(self):
        agenti_oltre_fabbisogno = 0

        for agente in self.agents:
            if agente.quantita_acquistata > agente.fabbisogno_giornaliero * 1.25:
                agenti_oltre_fabbisogno += 1

        return agenti_oltre_fabbisogno

    def registra_risultati(self, domanda_totale, acquisti_totali):
        domanda_insoddisfatta = max(0.0, domanda_totale - acquisti_totali)

        agenti_oltre_fabbisogno = self.calcola_metriche_agenti()

        numero_agenti_llm = 0

        for agente in self.agents:
            if agente.usa_llm:
                numero_agenti_llm += 1

        risultato = {
            "scenario": self.configurazione.nome,
            "giorno": self.giorno_corrente,
            "evento": self.evento_corrente,
            "domanda_totale": domanda_totale,
            "acquisti_totali": acquisti_totali,
            "domanda_insoddisfatta": domanda_insoddisfatta,
            "prezzo": self.prezzo,
            "scorte": self.scorte,
            "segnale_rischio": self.segnale_rischio,
            "spinta_domanda_finanziaria": self.spinta_domanda_finanziaria,
            "acquisto_medio": acquisti_totali / len(self.agents),
            "agenti_oltre_fabbisogno": agenti_oltre_fabbisogno,
            "usa_llm": self.configurazione.usa_llm,
            "numero_agenti_llm": numero_agenti_llm
        }

        self.risultati.append(risultato)

    def step(self):
        self.applica_eventi_esterni()

        self.fase_stipendi()
        self.fase_consumo()
        self.fase_decisione()
        self.fase_acquisto()

        domanda_totale = sum(
            agente.quantita_desiderata for agente in self.agents
        )

        acquisti_totali = sum(
            agente.quantita_acquistata for agente in self.agents
        )

        self.aggiorna_prezzo(domanda_totale, acquisti_totali)
        self.registra_risultati(domanda_totale, acquisti_totali)

        self.acquisto_medio_precedente = acquisti_totali / len(self.agents)

        self.rifornisci_scorte()
        self.aggiorna_effetti_temporanei()

        self.giorno_corrente += 1