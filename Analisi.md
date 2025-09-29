Obiettivo funzionale

Vuoi un chatbot che:

usi i modelli “classici” OpenAI (chat, reasoning, visione, struttura JSON, ecc.);

si colleghi a server MCP per esporre strumenti/risorse;

replichi features “stile Claude”:

generare riepiloghi in HTML di output precedenti;

interagire con app come Blender o Excel tramite MCP (strumenti remoti).

Architettura di riferimento (proposta)

Frontend (Angular)

UI chat con streaming testo, anteprima HTML sicura, pannello “strumenti” MCP abilitabili/approvabili.

Trasporto: SSE per token streaming dal backend.

Backend (Python / FastAPI)

Orchestratore:

chiama OpenAI Responses API (tool calling nativo);

opzionalmente usa OpenAI Agents SDK per integrare MCP “chiavi in mano” (consigliato: semplifica);

gestisce permessi/approval dei tool MCP;

memoria conversazioni (Postgres/SQLite) e file store.

Integrazione MCP in due modi alternativi (puoi supportarli entrambi):

A) Hosted MCP via Responses: il modello chiama server MCP pubblici/connector senza round-trip al tuo backend (latency minore, setup semplice). 
OpenAI GitHub Pages

B) Client-managed MCP: il tuo backend apre connessioni a server MCP (Streamable HTTP, HTTP+SSE o stdio) e renderizza i tool all’LLM (utile con server locali, es. Blender su macchina utente). 
OpenAI GitHub Pages

Server MCP tipici

Blender: plugin/Server MCP già pronti (third-party) per creare/modificare scene da prompt. 
GitHub

Excel: server MCP open-source per creare/leggere/scrivere file, tabelle, pivot e grafici; supporto stdio/SSE/Streamable HTTP. 
GitHub

Modelli OpenAI

Usa la Responses API (agente “di default” con tool loop e streaming). Modelli a scelta (p.es. serie o3 per reasoning, o GPT testuale “general purpose”): vedi docs “Models” e “Responses API”. 
OpenAI Platform
+1

Flussi chiave
1) Chat + riassunti HTML

La cronologia (messaggi + eventuali risultati tool) è nel DB.

Un comando “Crea riepilogo HTML” invia al modello i contenuti selezionati e chiede output HTML pulito (senza CSS inline; heading, liste, tabelle, code-blocks).

In Angular mostri l’HTML con DomSanitizer e una “preview card”.

2) Interazione con app via MCP (Blender, Excel)

Il backend espone una lista di MCP server disponibili (locali/remote).

Ogni tool MCP richiede approval umano (UI toggle + motivazione).

Il modello può:

eseguire comandi Blender (crea mesh, applica materiali, scatta screenshot viewport, ecc.); 
GitHub

manipolare file Excel (fogli, formule, tabelle, pivot, grafici) anche senza Excel installato. 
GitHub

Sicurezza, privacy e governance (fondamentali)

Token OpenAI solo server-side; mai nel browser.

Consent & control: MCP può eseguire codice/azioni; interporre schermata di approvazione e allowlist per tool “pericolosi” (esecuzione codice Blender). Le linee guida MCP raccomandano consenso esplicito e controllo granulari. 
Model Context Protocol

Sandbox per server locali (container/utente non privilegiato), timeout/limiti I/O.

Auditing: log di tool call + parametri + output; firma e retention.

CORS & CSRF: SSE con header dedicati; rate limiting e backoff.

DLP: filtra contenuti sensibili prima di spedirli ai modelli/servers.

Scelte tecniche consigliate

Backend: FastAPI + OpenAI SDK + (opzionale) OpenAI Agents SDK per MCP (supporta Hosted MCP, Streamable HTTP, SSE, stdio; gestione approval; caching lista tool). 
OpenAI GitHub Pages

Transport streaming: SSE (semplice da gestire in Angular).

DB: Postgres (tabelle: sessions, messages, tool_calls, attachments).

File storage: percorso locale o S3-compatibile per allegati e file Excel/Blender export.

MCP servers:

Blender: repo open-source “blender-mcp”. 
GitHub

Excel: “excel-mcp-server” con Streamable HTTP consigliato per remoto. 
GitHub

Modelli: Responses API con tool calling; verifica i modelli disponibili al momento del deploy (pagina Models). 
OpenAI Platform

Esempi di implementazione
Backend: FastAPI con Responses API (streaming SSE) + MCP (client-managed)
# app/main.py
import os, json, asyncio
from fastapi import FastAPI, Depends, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from openai import OpenAI
from agents import Agent, Runner
from agents.model_settings import ModelSettings
from agents.mcp import MCPServerStreamableHttp, MCPServerStdio  # OpenAI Agents SDK

app = FastAPI()
client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])

class ChatIn(BaseModel):
    session_id: str
    user_message: str
    use_mcp: bool = True
    mcp_servers: list[dict] = []  # es: [{"type":"streamable-http","name":"excel","url":"http://localhost:8017/mcp"}]

async def build_agent(mcp_servers_cfg: list[dict]):
    mcp_servers = []
    for cfg in mcp_servers_cfg:
        if cfg["type"] == "streamable-http":
            server = MCPServerStreamableHttp(name=cfg["name"], params={"url": cfg["url"]}, cache_tools_list=True)
        elif cfg["type"] == "stdio":
            server = MCPServerStdio(name=cfg["name"], params={"command": cfg["command"], "args": cfg.get("args", [])})
        else:
            continue
        await server.__aenter__()   # gestito manualmente per semplicità
        mcp_servers.append(server)
    # tool_choice="auto" consente al modello di scegliere se usare tool MCP
    return Agent(name="Assistant", mcp_servers=mcp_servers, model_settings=ModelSettings(tool_choice="auto"))

@app.post("/api/chat/stream")
async def chat_stream(payload: ChatIn):
    # per brevità, session/memory omessi: recupera ultimi N messaggi dal DB e includili come contesto
    async def event_gen():
        # Caso senza MCP: streaming diretto Responses API
        if not payload.use_mcp:
            stream = client.responses.stream(
                model="gpt-4.1",  # o un reasoning model tipo "o3" a seconda del task
                input=[{"role":"user","content":payload.user_message}],
            )
            with stream as s:
                for event in s:
                    if event.type == "response.output_text.delta":
                        yield f"data: {json.dumps({'type':'text','delta':event.delta})}\n\n"
                yield f"data: {json.dumps({'type':'done'})}\n\n"
            return

        # Con MCP via Agents SDK (client-managed)
        agent = await build_agent(payload.mcp_servers)
        result = Runner.run_streamed(agent, payload.user_message)
        async for ev in result.stream_events():
            if ev.type == "response.delta":
                yield f"data: {json.dumps({'type':'text','delta':ev.delta})}\n\n"
            elif ev.type == "run_item_stream_event":
                # eventi tool MCP (progress, chunks)
                yield f"data: {json.dumps({'type':'tool','item':ev.item})}\n\n"
        yield f"data: {json.dumps({'type':'final','text':result.final_output})}\n\n"
        # chiude connessioni MCP
        for s in agent.mcp_servers:
            await s.__aexit__(None, None, None)

    return StreamingResponse(event_gen(), media_type="text/event-stream")


Nota: l’Agents SDK gestisce i diversi trasporti MCP (Streamable HTTP, HTTP/SSE, stdio) e le policy di approval opzionali; vedi guida ufficiale. 
OpenAI GitHub Pages

Variante “Hosted MCP” (meno codice tuo)

Se vuoi lasciare che sia direttamente la Responses API a parlare con un server MCP pubblico/connector, fornisci un tool di tipo mcp nella richiesta; l’SDK documenta il formato e gestisce streaming/approval. 
OpenAI GitHub Pages

Esempio di “Riepilogo HTML” (server-side)

Idea: esponi un’azione back-end che prende gli ultimi messaggi e chiede HTML semanticamente pulito.

# app/summarize.py
from openai import OpenAI
client = OpenAI()

SYSTEM = """Sei un assistente che produce un RIEPILOGO HTML minimal, accessibile.
Usa <h2>/<h3>, <ul>/<ol>, <code>, <table> quando serve. Niente CSS inline. Nessun testo fuori da <html>."""
def make_html_summary(messages: list[dict]) -> str:
    # messages: [{"role":"user"/"assistant","content":"..."}]
    resp = client.responses.create(
        model="gpt-4.1",
        input=[
            {"role":"system","content":SYSTEM},
            {"role":"user","content":"Crea un riepilogo HTML dei seguenti scambi:"},
            {"role":"user","content":"\n\n".join([f"{m['role']}: {m['content']}" for m in messages])},
        ],
        response_format={"type": "text"}  # il prompt impone HTML
    )
    return resp.output_text


Nel client Angular mostrerai l’HTML su card dedicata (vedi sotto).

Frontend Angular (SSE + preview HTML)

Service SSE

// src/app/services/chat.service.ts
import { Injectable, NgZone } from '@angular/core';
import { Observable } from 'rxjs';

@Injectable({ providedIn: 'root' })
export class ChatService {
  streamMessage(body: any): Observable<any> {
    return new Observable((observer) => {
      const es = new EventSource(`/api/chat/stream`, { withCredentials: true });
      es.onmessage = (e) => observer.next(JSON.parse(e.data));
      es.onerror = (e) => { observer.error(e); es.close(); };
      // invio body iniziale via POST non è nativo in EventSource -> usa un endpoint che accetti query o apri la SSE dopo la POST
      // pratica comune: 1) POST /api/chat/start -> id, 2) GET /api/chat/stream?id=...
    });
  }
}


Componente con anteprima HTML

// src/app/components/message-preview.component.ts
import { Component, Input } from '@angular/core';
import { DomSanitizer, SafeHtml } from '@angular/platform-browser';

@Component({
  selector: 'app-html-preview',
  template: `<div class="prose" [innerHTML]="safeHtml"></div>`
})
export class HtmlPreviewComponent {
  @Input() set html(value: string) {
    // eventuale sanitize extra lato server
    this.safeHtml = this.sanitizer.bypassSecurityTrustHtml(value ?? '');
  }
  safeHtml: SafeHtml = '';
  constructor(private sanitizer: DomSanitizer) {}
}


UI per approval MCP
Pannello con lista tool/descrizione e toggle “Consenti una volta / Sempre / Mai”, coerente con le policy di approval che l’SDK espone. 
OpenAI GitHub Pages

Integrazione MCP con Blender ed Excel

Blender (locale)

Installa e avvia il server MCP “blender-mcp” (addon + server Python); espone strumenti per creare oggetti, materiali, screenshot, ed esecuzione codice Python in Blender (pericoloso → richiedi approval sempre). 
GitHub

Trasporto tipico: stdio o locale TCP; con Agents SDK usa MCPServerStdio e definisci tool filter/approval.

Excel (locale o remoto)

Server “excel-mcp-server” supporta Streamable HTTP (consigliato per remoto), SSE (deprecato) e stdio; strumenti per fogli, formule, grafici, tabelle, pivot. 
GitHub

Esempio configurazione (Streamable HTTP): url: http://localhost:8017/mcp e variabile EXCEL_FILES_PATH per la cartella operativa. 
GitHub

Persistenza & memoria conversazionale

Schema minimo

sessions(id, user_id, title, created_at)

messages(id, session_id, role, content, created_at)

tool_calls(id, session_id, server, tool, args, output, approved_by, created_at)

Recall: risintetizza contesto lungo con “recap” periodici (il tuo “riepilogo HTML” può fungere da memory chunk).

DevOps e osservabilità

Container separati per: FastAPI, Angular static, MCP servers che vuoi gestire tu.

Reverse proxy con supporto SSE (nginx: proxy_set_header Connection ''; + chunked_transfer_encoding off;).

Tracing: loggare eventi streaming/tool; l’Agents SDK espone hooks di tracing e caching della tools list. 
OpenAI GitHub Pages

Roadmap di implementazione (pragmatica)

MVP chat: FastAPI + SSE + Responses API (solo testo). 
OpenAI Platform

Riepilogo HTML: endpoint dedicato + preview Angular.

MCP (client-managed): integra excel-mcp-server in locale (Streamable HTTP) → aggiungi UI di approval. 
GitHub

Blender: integra blender-mcp via stdio, imponi allowlist strumenti (no “exec code” senza conferma). 
GitHub

Hosted MCP per servizi pubblici/connector quando vuoi delegare il round-trip alla Responses API. 
OpenAI GitHub Pages

Hardening (sandbox, ruoli, rate limit) seguendo le best practice di sicurezza MCP. 
Model Context Protocol

Riferimenti utili (aggiornati)

Spec MCP (transports, tools/resources/prompts, sicurezza). 
Model Context Protocol

SDK MCP Python (ufficiale): server & client, Streamable HTTP/SSE/stdio, esempi. 
GitHub

OpenAI Agents SDK – integrazione MCP (Hosted MCP, Streamable HTTP, SSE, stdio, approval, streaming). 
OpenAI GitHub Pages

Responses API / modelli OpenAI (endpoint unificato agentico). 
OpenAI Platform
+1

Blender MCP (third-party). 
GitHub

Excel MCP server (pivot/grafici, trasporti, EXCEL_FILES_PATH). 
GitHub