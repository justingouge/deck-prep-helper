# Deck Prep Starter v0.1

A local, editable Yu-Gi-Oh! deck preparation prototype for VS Code. Python 3.11+ recommended.

## Quick start on Windows

Extract this folder, open it in VS Code, then run these commands in the terminal from the project folder.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1
```

Open http://127.0.0.1:8000. No Node installation or API key is needed for deck import and calculations.

macOS/Linux equivalents

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
cp .env.example .env
.venv/bin/python -m uvicorn app.main:app --reload --host 127.0.0.1
```

## Download the complete card catalog

The included offline catalog has only three demonstration cards. The sample list is intentionally incomplete and triggers deck-size warnings. It is not a competitive deck.

```powershell
.\.venv\Scripts\python.exe sync_cards.py
```

Restart the server and reload the page. The sync script makes one request, keeps only text fields, saves locally, and replaces the prior catalog only after a successful response. It does not download or hotlink artwork. Re-run explicitly when you need an updated catalog. An internet connection to YGOPRODeck is required.

Card data source and API usage guidance https://ygoprodeck.com/api-guide/
Review provider terms and attribution requirements before public or commercial release. This project has no affiliation with Konami or YGOPRODeck.

## Enable actual AI chat

Install/start Ollama separately and download a model supported by your hardware. In `.env`, set `LLM_MODEL` to the exact locally installed model name shown by `ollama list`. The default endpoint is `http://localhost:11434/v1`. Restart the application after editing `.env`.

The adapter uses the chat-completions request format. You can configure another compatible server with `LLM_BASE_URL`, `LLM_MODEL`, and `LLM_API_KEY`. Credentials stay on the backend. Using an external provider sends the deck, goals and conversation to that provider. Local Ollama can keep these requests local.

Compatibility reference https://github.com/ollama/ollama/blob/main/docs/api/openai-compatibility.mdx

Without a configured model, the UI shows a setup message for chat. It does not fabricate AI output. The model adapter was tested with a mocked provider response; no live model was available during starter verification.

## Deck input

Named text

```text
Main
3 Blue-Eyes White Dragon
3 Dark Magician
Extra
Side
1 Dark Magician Girl
```

Names must match the downloaded English catalog. `3x Card Name` and one card name per line also work. `.ydk` files use `#main`, `#extra`, `!side` and one numeric card passcode per line. Numeric IDs are also accepted in pasted lists. Unknown cards produce a line-specific error instead of being silently removed. Import is atomic. Editing the list or player goals clears the chat so old answers do not appear to apply to the changed deck.

## What works

- Responsive browser UI served by FastAPI from one local process.
- Text and .ydk import, exact card matching and duplicate aggregation.
- Basic standard constructed section sizes, three-copy counts, and Extra Deck type placement checks.
- User-selected Main Deck targets and exact hypergeometric draw calculations.
- Backend-connected AI deck discussion and follow-up chat with card text in context.
- Downloadable session JSON containing the confirmed list, analysis and conversation.
- API documentation at `/docs`.

## Boundaries of v0.1

This is a local development starter. Basic structure checks do not establish tournament legality. Current banlists, release eligibility, shared-name restrictions, special formats and rules exceptions need a versioned rules source. The app does not assign reliable starter/extender roles automatically. Users select probability targets themselves. Draw odds do not imply playable hands or combo success.

The chat has no reviewed strategy retrieval, price feed, game simulator, source verification or reliable ruling engine. Treat strategic suggestions as unverified drafts. Card facts are passed as context, but model grounding is not a correctness guarantee. Session history is held in the browser tab, limited to nine completed exchanges, and cleared on reload. Download JSON to retain a record; session re-import is a future task.

Payments, accounts, multiuser persistence, quotas, scanner integration and deployment are future work. Before exposing this server publicly, implement authentication, request-body limits, rate limits, cost controls, secure session storage, purchase entitlements, and provider error monitoring. Bind to localhost during development.

## Project map

- `app/main.py` — HTTP routes and model adapter.
- `app/decks.py` — parsing, structural validation and probability math.
- `app/static/` — plain HTML/CSS/JavaScript interface, intentionally avoiding a separate frontend build for this starter.
- `data/demo_cards.json` — tiny offline fixture.
- `sync_cards.py` — explicit full catalog refresh.
- `tests/test_app.py` — parsing, probability, API and mocked model checks.
- `.env.example` — server-side configuration template.

## Verify

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Recommended next implementation steps

1. Pick one supported format and a few archetypes.
2. Add dated banlist snapshots and separate confirmed legality from basic validation.
3. Add reviewed strategy documents with source metadata and retrieval.
4. Build a human-reviewed benchmark of deck questions and known bad answers.
5. Store deck versions, reports and conversations in a database with ownership checks.
6. Add tool calling for probability requests and card lookup, retaining server-side validation.
7. Add payment entitlements and bounded chat usage after measuring actual model costs.
8. Connect scanner input through shared card IDs later.

Future games should have their own parsing/legality/strategy modules. Keep payment, accounts and conversations independent of a game's rules when adding them.
