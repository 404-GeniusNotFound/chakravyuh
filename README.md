# Chakravyuh

An AI agent that talks to scammers so real people don't have to. It plays a believable, slightly confused victim, keeps the scammer busy, and pulls out the details that investigators need: UPI IDs, phone numbers and bank accounts.

Built for the India AI Impact Buildathon (GUVI GenAI Hackathon) by a team of two. National finalist, top 2% of 40,000+ participants.

## What it does

1. **Classifies** each incoming message as a scam attempt or not.
2. **Invents a victim** to match the scam, for example a retired uncle or a confused student, with its own way of typing.
3. **Replies like a person**: Hinglish, small typos, and typing delays based on message length.
4. **Extracts intelligence** from the conversation in the background and merges it per session.
5. **Reports** the final result to the hackathon's evaluation endpoint.

It was also tested against attempts to make the agent break character or reveal that it is an AI.

## Stack

Python, FastAPI, LangChain, Llama 3 on Groq (a small model for chat, a larger one for extraction), Redis for session memory, Streamlit for a demo dashboard.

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
- Message bodies are not printed to the console.

This is a hackathon prototype. Session intelligence is held in memory, so it does not survive a restart, and there is no per-client rate limiting; put it behind a gateway before exposing it to the internet.

## Licence

MIT. See [LICENSE](LICENSE).
