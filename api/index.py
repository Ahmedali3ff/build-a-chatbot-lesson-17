"""Lesson 17 demo: the lesson-16 endpoint, deployed, answering from the bundled document with no
model call. Keyless mode is the default so nothing can be spent while the wiring is checked."""
import json, math, os, re
from fastapi import FastAPI, Query
from fastapi.responses import JSONResponse

app = FastAPI(title="Build a Chatbot - Lesson 17 demo")

DOC_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "doc.txt")

def load_chunks():
    with open(DOC_PATH, encoding="utf-8") as fh:
        text = fh.read()
    paras = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    return paras

CHUNKS = load_chunks()

def toks(s):
    return re.findall(r"[a-z0-9]+", s.lower())

def score(q, chunk):
    qt = toks(q)
    ct = toks(chunk)
    if not qt or not ct:
        return 0.0
    cset = {}
    for t in ct:
        cset[t] = cset.get(t, 0) + 1
    hit = sum(cset.get(t, 0) for t in qt)
    return hit / math.sqrt(len(ct))

@app.get("/")
def root():
    return {
        "service": "lesson17-demo",
        "mode": "keyless: answers come from the bundled document, no model call",
        "endpoints": ["/health", "/ask?q=..."],
        "chunks": len(CHUNKS),
    }

@app.get("/health")
def health():
    return {"ok": True, "mode": "keyless", "chunks": len(CHUNKS)}

@app.get("/ask")
def ask(q: str = Query(..., min_length=2)):
    ranked = sorted(CHUNKS, key=lambda c: score(q, c), reverse=True)
    best = ranked[0] if ranked else ""
    s = score(q, best)
    return JSONResponse({
        "q": q,
        "answer": best,
        "score": round(s, 3),
        "mode": "local retrieval, no model call",
        "model_used": False,
    })
