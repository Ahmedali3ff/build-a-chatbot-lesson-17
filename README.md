# Build a Chatbot — Lesson 17: The Public Link

The finished code for the last lesson of the Build a Chatbot series: the lesson-16 bot, deployed, with a
URL you can send to anyone.

This deploy is **keyless on purpose**. `/ask` answers from the document bundled in `data/doc.txt` using a
plain word-overlap score, with no model call at all, so nothing can be spent while you check that the wiring
works. When you want the model in the answer you do not touch this code: you put your key in the host's
environment settings, redeploy, and the same URL starts answering with the model.

## What is in here

```
api/index.py      the entry point: one FastAPI app, exposing /health and /ask
data/doc.txt      the document the bot answers from, bundled with the code
requirements.txt  what the host installs
vercel.json       sends every path to the one function
```

## Endpoints

| route | what it does |
| --- | --- |
| `GET /` | what the service is, and which mode it is in |
| `GET /health` | `{"ok": true, "mode": "keyless"}` — the check a host knocks on |
| `GET /ask?q=...` | the best paragraph from `data/doc.txt` for that question, with its score |

## Run it locally

```bash
pip install -r requirements.txt
uvicorn api.index:app --reload
curl localhost:8000/health
curl "localhost:8000/ask?q=what+breaks+on+a+host"
```

## Deploy it

Push this repository, import it on Vercel, let the host detect FastAPI, press deploy. There is nothing to
configure for the keyless mode.

The key never goes in a file. It goes in the host's environment settings:

```
MODEL_KEY=...
```

If a key ever lands in a commit, rotate it, and the old one dies.

## The three things that break on a host

- writing files outside the scratch folder (`/tmp` on Vercel; everything else is read-only)
- jobs that run longer than the function's maximum duration
- model files too big for the bundle

All three are design decisions, not host bugs.
