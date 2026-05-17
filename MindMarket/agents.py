# -*- coding: utf-8 -*-

import random
import mesa


class AgenteConsumatore(mesa.Agent):
    def __init__(
        self,
        model,
        gruppo_sociale,
        stipendio_mensile,
        giorno_stipendio_mese,
        fabbisogno_giornaliero,
        sensibilita_prezzo,
        sensibilita_rischio,
        propensione_imitazione,
        giorni_scorta_normale,
        giorni_scorta_massima
    ):
        super().__init__(model)

        self.gruppo_sociale = gruppo_sociale

        self.stipendio_mensile = stipendio_mensile
        self.giorno_stipendio_mese = giorno_stipendio_mese

        self.disponibilita_economica = stipendio_mensile * random.uniform(0.10, 0.25)

        self.fabbisogno_giornaliero = fabbisogno_giornaliero

        self.scorta_personale_normale = (
            self.fabbisogno_giornaliero * giorni_scorta_normale
        )

        self.scorta_personale_massima = (
            self.fabbisogno_giornaliero * giorni_scorta_massima
        )

        self.quantita_posseduta = self.scorta_personale_normale

        self.sensibilita_prezzo = sensibilita_prezzo
        self.sensibilita_rischio = sensibilita_rischio
        self.propensione_imitazione = propensione_imitazione

        self.quantita_desiderata = 0.0
        self.quantita_acquistata = 0.0

        self.usa_llm = False
        self.intensita_llm_precedente = 0.0

    def ricevi_stipendio(self, giorno_corrente):
        giorno_del_mese = ((giorno_corrente - 1) % 30) + 1

        if giorno_del_mese == self.giorno_stipendio_mese:
            self.disponibilita_economica += self.stipendio_mensile

    def consuma_bene(self):
        variazione = random.uniform(-0.06, 0.06)
        consumo = self.fabbisogno_giornaliero * (1.0 + variazione)

        self.quantita_posseduta = max(
            0.0,
            self.quantita_posseduta - consumo
        )

    def calcola_rischio_percepito(self):
        mercato = self.model

        rapporto_scorte = mercato.scorte / mercato.capacita_massima_scorte

        if rapporto_scorte < 0.40:
            scarsita_percepita = (0.40 - rapporto_scorte) / 0.40
        else:
            scarsita_percepita = 0.0

        if mercato.fabbisogno_medio > 0:
            segnale_sociale = max(
                0.0,
                (
                    mercato.acquisto_medio_precedente
                    - mercato.fabbisogno_medio * 1.15
                )
                / mercato.fabbisogno_medio
            )
        else:
            segnale_sociale = 0.0

        segnale_sociale = min(1.0, segnale_sociale)

        rischio_percepito = (
            mercato.segnale_rischio
            + 0.20 * scarsita_percepita
            + 0.18 * self.propensione_imitazione * segnale_sociale
        )

        rischio_percepito = min(1.0, max(0.0, rischio_percepito))

        return rischio_percepito

    def calcola_intensita_llm(self):
        mercato = self.model

        if not self.usa_llm:
            return 0.0

        if mercato.motore_llm is None:
            return 0.0

        intervallo = mercato.configurazione.intervallo_giorni_llm

        evento_rilevante = mercato.evento_corrente in [
            "panic_buying",
            "shock_finanziario"
        ]

        giorno_valido = (
            intervallo > 0
            and mercato.giorno_corrente % intervallo == 0
        )

        if not evento_rilevante and not giorno_valido:
            self.intensita_llm_precedente *= 0.95
            return self.intensita_llm_precedente

        intensita = mercato.motore_llm.valuta_intensita_accumulo(
            gruppo_sociale=self.gruppo_sociale,
            giorno=mercato.giorno_corrente,
            prezzo=mercato.prezzo,
            scorte=mercato.scorte,
            capacita_massima_scorte=mercato.capacita_massima_scorte,
            segnale_rischio=mercato.segnale_rischio,
            acquisto_medio_precedente=mercato.acquisto_medio_precedente,
            fabbisogno_giornaliero=self.fabbisogno_giornaliero,
            quantita_posseduta=self.quantita_posseduta,
            scorta_normale=self.scorta_personale_normale,
            scorta_massima=self.scorta_personale_massima
        )

        # Limite prudenziale: l'LLM influenza il comportamento,
        # ma non puo generare accumulo estremo.
        intensita = min(0.45, max(0.0, intensita))

        self.intensita_llm_precedente = intensita

        return intensita

    def calcola_quantita_desiderata(self):
        mercato = self.model

        rischio_percepito = self.calcola_rischio_percepito()

        intensita_panico = min(
            1.0,
            rischio_percepito * self.sensibilita_rischio
        )

        intensita_finanziaria = min(
            0.15,
            mercato.spinta_domanda_finanziaria * 0.10
        )

        intensita_llm = self.calcola_intensita_llm()

        intensita_accumulo = max(
            intensita_panico,
            intensita_finanziaria,
            intensita_llm
        )

        scorta_obiettivo = (
            self.scorta_personale_normale
            + (
                self.scorta_personale_massima
                - self.scorta_personale_normale
            )
            * intensita_accumulo
        )

        quantita_necessaria = max(
            0.0,
            scorta_obiettivo - self.quantita_posseduta
        )

        pressione_prezzo = max(
            0.0,
            (mercato.prezzo - mercato.prezzo_iniziale) / mercato.prezzo_iniziale
        )

        fattore_prezzo = max(
            0.45,
            1.0 - self.sensibilita_prezzo * pressione_prezzo
        )

        spazio_personale_disponibile = max(
            0.0,
            self.scorta_personale_massima - self.quantita_posseduta
        )

        moltiplicatore_giornaliero = (
            1.20
            + 0.90 * intensita_panico
            + 0.20 * mercato.spinta_domanda_finanziaria
            + 0.30 * intensita_llm
        )

        moltiplicatore_giornaliero = min(
            2.20,
            max(1.10, moltiplicatore_giornaliero)
        )

        limite_acquisto_giornaliero = (
            self.fabbisogno_giornaliero * moltiplicatore_giornaliero
        )

        self.quantita_desiderata = min(
            quantita_necessaria * fattore_prezzo,
            spazio_personale_disponibile,
            limite_acquisto_giornaliero
        )

        self.quantita_desiderata = max(0.0, self.quantita_desiderata)

        return self.quantita_desiderata

    def acquista(self):
        mercato = self.model

        if mercato.prezzo <= 0 or mercato.scorte <= 0:
            self.quantita_acquistata = 0.0
            return 0.0

        quantita_massima_acquistabile = (
            self.disponibilita_economica / mercato.prezzo
        )

        spazio_personale_disponibile = max(
            0.0,
            self.scorta_personale_massima - self.quantita_posseduta
        )

        quantita_acquistata = min(
            self.quantita_desiderata,
            quantita_massima_acquistabile,
            mercato.scorte,
            spazio_personale_disponibile
        )

        self.disponibilita_economica -= quantita_acquistata * mercato.prezzo
        self.quantita_posseduta += quantita_acquistata
        mercato.scorte -= quantita_acquistata

        self.quantita_acquistata = quantita_acquistata

        return quantita_acquistata