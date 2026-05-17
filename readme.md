# MindMarket

MindMarket è un applicativo sviluppato per la prova finale in Ingegneria Informatica.

Il progetto implementa una simulazione di mercato tramite Sistemi Multi-Agente (MAS).  
L’obiettivo è osservare come le decisioni dei singoli agenti possano produrre effetti collettivi sul mercato.

La simulazione confronta tre scenari principali:

- mercato in condizioni normali;
- panic buying in presenza di scarsità percepita;
- shock finanziario con aumento temporaneo della disponibilità economica.

Il progetto è stato sviluppato in Python e utilizza la libreria Mesa per la gestione del sistema multi-agente.  
Negli scenari di panic buying e shock finanziario viene utilizzato anche un LLM locale tramite Ollama, come supporto decisionale per una parte degli agenti.

## Struttura del progetto

Il progetto contiene i principali moduli della simulazione:

- `main.py`: avvio della simulazione;
- `model.py`: gestione del mercato simulato;
- `agents.py`: definizione degli agenti consumatori;
- `config.py`: configurazione degli scenari;
- `llm_client.py`: integrazione con Ollama;
- `charts.py`: generazione dei grafici;
- `export.py`: esportazione dei risultati in CSV.

## Requisiti

Per eseguire il progetto sono necessari:

- Python 3.11 o superiore;
- Mesa;
- pandas;
- matplotlib;
- ollama.

Le librerie Python possono essere installate con:

```bash
pip install mesa pandas matplotlib ollama