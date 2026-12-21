# Chakravyuh

An AI agent that talks to scammers so real people don't have to. It plays a believable, slightly confused victim, keeps the scammer busy, and pulls out the details that investigators need: UPI IDs, phone numbers and bank accounts.

Built for the India AI Impact Buildathon (GUVI GenAI Hackathon) by a team of two. National finalist, top 2% of 40,000+ participants.

![Animation: a made-up scam SMS hits POST /, Chakravyuh classifies it as KYC fraud, stalls the scammer with a victim persona, and extracts UPI, phone, and account details in a background task.](docs/demo.svg)

*Drawn with made-up example scam details to illustrate the flow. Real API requests return fast replies synchronously and run extraction in a FastAPI background task.*

## How it works

![Animation: Chakravyuh request lifecycle from constant-time API key verification through classification, persona selection, fast 8B reply, and async 70B extraction and GUVI callback.](docs/how-it-works.svg)

1. **Authenticates** every `POST /` request with `hmac.compare_digest` before reading the JSON body.
2. **Classifies** the message as a scam attempt or not into a typed `ScamClassification` schema.
3. **Invents a victim** (`PersonaProfile`) to match the scam, such as a retired uncle or a confused student, with its own style, typo rate, and typing speed (computed dynamically in the CLI; hardcoded to `0.5 s` in the API path for reliability).
4. **Replies like a person**: Hinglish, small typos, and short SMS punctuation via `llama-3.1-8b-instant`.
5. **Extracts intelligence per turn asynchronously** via `llama-3.3-70b-versatile` (`ScammerIntel`), validates UPI IDs with `^[a-zA-Z0-9.\-_]{2,256}@[a-zA-Z]{2,64}$`, and posts results inside the background task to the hackathon's evaluation endpoint.

It was also tested against attempts to make the agent break character or reveal that it is an AI.

## Stack

Python, FastAPI, LangChain, Pydantic, Llama 3 on Groq (`llama-3.1-8b-instant` for fast chat, `llama-3.3-70b-versatile` for extraction), Redis for session memory (with an in-memory fallback for local runs), Streamlit for a demo dashboard.

## Layout

| File | What is in it |
|---|---|
| `api.py` | FastAPI entrypoint (`POST /`), constant-time API key auth, input caps, background task trigger |
| `agent_engine.py` | `ChakravyuhAgent`: orchestrates classification, memory, persona, humanized reply, and per-turn async extraction (note: missing `import json` causes Redis persona lookup/save to fall back to `memory_store`) |
| `classifier.py` | Structured `ScamClassification` check via Groq |
| `persona.py` | Dynamic `PersonaProfile` generator with typing traits and fallback prompt |
| `extraction.py` | `ScammerIntel` schema with UPI regex validation |
| `memory.py` | `StatelessRedisMemory` with local dict fallback |
| `reporting.py` | GUVI hackathon callback payload builder |
| `utils.py` | Typing delay estimation and SMS humanization/typo injection |
| `dashboard.py` | Demo Streamlit dashboard (sample data) |
| `docs/` | README animation generators (`make_demo.py`, `make_svg.py`) and rendered SVGs |

## Run it

```bash
git clone https://github.com/404-GeniusNotFound/chakravyuh.git
cd chakravyuh
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env      # then fill in GROQ_API_KEY and a CHAKRAVYUH_API_KEY of your own
uvicorn api:app --reload
```

Send a message (the endpoint is `POST /`):

```bash
curl -X POST http://localhost:8000/ \
  -H "Content-Type: application/json" \
  -H "x-api-key: $CHAKRAVYUH_API_KEY" \
  -d '{"sessionId": "demo-1", "message": {"sender": "scammer", "text": "Your account is blocked. Send OTP."}}'
```

`python test_api_client.py` opens an interactive chat against a local server. `streamlit run dashboard.py` shows the demo dashboard (its table is sample data, not live results).

## Security notes

- The server refuses to start without its own `CHAKRAVYUH_API_KEY`; there is no default key.
- The key is checked first, in constant time, before the body is read.
- No browser origins are allowed unless you list them in `CORS_ORIGINS`.
- Message length and the number of in-memory sessions are capped.
- Errors return a generic message; details go to the server log only.
- `api.py` does not print raw incoming message bodies; `agent_engine.py` and `reporting.py` do log extracted intelligence payloads to stdout when posting callbacks.

This is a hackathon prototype. Session intelligence is held in memory, so it does not survive a restart, and there is no per-client rate limiting; put it behind a gateway before exposing it to the internet.

## Licence

MIT. See [LICENSE](LICENSE).
