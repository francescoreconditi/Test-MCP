# Quick Start Guide

## Issues riscontrati e risolti

Durante l'avvio iniziale, ho risolto i seguenti problemi:

1. **Dependencies non installate**: Le dipendenze Python non erano installate nel venv
2. **PostgreSQL non disponibile su Windows**: Modificato `requirements.txt` per usare SQLite in sviluppo
3. **Config Pydantic**: Aggiustati i tipi per `cors_origins` e `blender_mcp_args`
4. **SQLAlchemy type annotations**: Aggiunto `__allow_unmapped__ = True` a tutti i modelli
5. **Campo riservato**: Rinominato `metadata` in `extra_metadata` nel modello Message

## Setup Rapido

### 1. Configurazione Ambiente

```bash
# Copia il file .env.example
copy .env.example .env

# Modifica .env e aggiungi la tua OPENAI_API_KEY
notepad .env
```

Assicurati di avere almeno:
```env
OPENAI_API_KEY=sk-proj-your-key-here
SECRET_KEY=your-secret-key-at-least-32-chars-random
```

### 2. Installazione Dipendenze Backend

```bash
# Attiva il virtual environment
.venv\Scripts\activate

# Installa le dipendenze core
pip install fastapi uvicorn[standard] pydantic pydantic-settings openai sqlalchemy aiosqlite structlog python-dotenv httpx
```

### 3. Avvio Backend

Apri un terminale CMD e esegui:

```bash
run_backend.bat
```

Oppure manualmente:

```bash
.venv\Scripts\activate
python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

Dovresti vedere:
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

Verifica con: http://localhost:8000/health

### 4. Avvio Frontend (Angular)

In un **nuovo terminale** CMD:

```bash
run_frontend.bat
```

Oppure manualmente:

```bash
cd frontend
npm install  # solo la prima volta
npm start
```

L'app sarà disponibile su: http://localhost:4200

## Verifica Funzionamento

1. **Backend Health**: http://localhost:8000/health
2. **API Docs**: http://localhost:8000/docs
3. **Frontend**: http://localhost:4200

## Troubleshooting

### Il backend non parte

**Errore: "ModuleNotFoundError: No module named 'pydantic'"**

Soluzione:
```bash
.venv\Scripts\activate
pip install -r requirements.txt
```

**Errore: "OPENAI_API_KEY not found"**

Soluzione: Verifica che `.env` esista e contenga `OPENAI_API_KEY=sk-...`

### Il frontend non si connette al backend

**Errore: "[HPM] Error occurred while proxying"**

Soluzione:
1. Verifica che il backend sia in esecuzione su porta 8000
2. Controlla http://localhost:8000/health
3. Se il backend non è avviato, segui la sezione "Avvio Backend"

### Database errors

Il progetto usa SQLite per sviluppo. Il file verrà creato automaticamente in:
- `chatbot.db` (root directory)

Per resettare il database:
```bash
del chatbot.db
# Riavvia il backend
```

## Architettura Veloce

- **Backend**: FastAPI (Python) su porta 8000
  - API REST + SSE Streaming
  - OpenAI integration
  - MCP client (placeholder)
  - SQLite database

- **Frontend**: Angular su porta 4200
  - Chat UI con streaming real-time
  - MCP tool approval interface
  - HTML summary display

## Prossimi Passi

1. Testa la chat di base (senza MCP)
2. Genera un riepilogo HTML
3. Configura MCP servers (opzionale):
   - Excel MCP Server
   - Blender MCP Server

Per MCP avanzato, vedi [README.md](README.md)