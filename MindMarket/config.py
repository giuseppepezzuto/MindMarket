# -*- coding: utf-8 -*-

from dataclasses import dataclass


@dataclass
class GruppoSocioEconomico:
    nome: str
    numero_persone: int
    stipendio_mensile_medio: float
    fabbisogno_giornaliero_medio: float
    sensibilita_prezzo_media: float
    sensibilita_rischio_media: float
    propensione_imitazione_media: float
    giorni_scorta_normale: float
    giorni_scorta_massima: float


@dataclass
class ConfigurazioneScenario:
    nome: str
    giorni_simulazione: int

    scorte_iniziali: float
    capacita_massima_scorte: float
    rifornimento_giornaliero: float
    prezzo_iniziale: float

    segnale_rischio_iniziale: float = 0.0

    # Parametri panic buying
    giorno_evento_panico: int | None = None
    aumento_rischio_panico: float = 0.0
    riduzione_scorte_panico: float = 0.0
    durata_effetto_panico: int = 45
    decadimento_rischio_giornaliero: float = 0.01

    # Parametri shock finanziario
    giorno_shock_finanziario: int | None = None
    aumento_disponibilita: float = 0.0
    spinta_domanda_finanziaria: float = 0.0
    durata_spinta_finanziaria: int = 75
    decadimento_spinta_finanziaria_giornaliero: float = 0.004

    # Parametri LLM locale con Ollama
    usa_llm: bool = False
    numero_agenti_llm: int = 0
    intervallo_giorni_llm: int = 15
    modello_llm: str = "llama3.2:1b"

    seme_casuale: int = 42


def crea_gruppi_popolazione():
    return [
        GruppoSocioEconomico(
            nome="Fascia poverta/precariato",
            numero_persone=20,
            stipendio_mensile_medio=800,
            fabbisogno_giornaliero_medio=1.00,
            sensibilita_prezzo_media=0.85,
            sensibilita_rischio_media=1.10,
            propensione_imitazione_media=0.75,
            giorni_scorta_normale=2,
            giorni_scorta_massima=7
        ),
        GruppoSocioEconomico(
            nome="Fascia bassa",
            numero_persone=20,
            stipendio_mensile_medio=1250,
            fabbisogno_giornaliero_medio=1.05,
            sensibilita_prezzo_media=0.70,
            sensibilita_rischio_media=1.00,
            propensione_imitazione_media=0.65,
            giorni_scorta_normale=2.5,
            giorni_scorta_massima=10
        ),
        GruppoSocioEconomico(
            nome="Fascia media",
            numero_persone=30,
            stipendio_mensile_medio=1650,
            fabbisogno_giornaliero_medio=1.10,
            sensibilita_prezzo_media=0.55,
            sensibilita_rischio_media=0.90,
            propensione_imitazione_media=0.55,
            giorni_scorta_normale=3,
            giorni_scorta_massima=14
        ),
        GruppoSocioEconomico(
            nome="Fascia medio-alta",
            numero_persone=20,
            stipendio_mensile_medio=2300,
            fabbisogno_giornaliero_medio=1.20,
            sensibilita_prezzo_media=0.40,
            sensibilita_rischio_media=0.80,
            propensione_imitazione_media=0.45,
            giorni_scorta_normale=4,
            giorni_scorta_massima=18
        ),
        GruppoSocioEconomico(
            nome="Fascia alta",
            numero_persone=10,
            stipendio_mensile_medio=4200,
            fabbisogno_giornaliero_medio=1.30,
            sensibilita_prezzo_media=0.25,
            sensibilita_rischio_media=0.70,
            propensione_imitazione_media=0.35,
            giorni_scorta_normale=5,
            giorni_scorta_massima=25
        )
    ]