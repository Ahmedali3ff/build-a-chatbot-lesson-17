"""Lesson 17 demo: the lesson-16 endpoint, deployed, answering from the bundled document with no
model call. Keyless mode is the default so nothing can be spent while the wiring is checked.

The host mounts this file at /api/index and rewrites the public paths onto it, so the app takes the
whole path and routes on the part after the mount point. That keeps /health and /ask clean in a
browser while working the same way on the function's own address.
"""
import math, os, re
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

app = FastAPI(title="Build a Chatbot - Lesson 17 demo")

DOC_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "doc.txt")


def load_chunks():
    with open(DOC_PATH, encoding="utf-8") as fh:
        text = fh.read()
    return [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]


CHUNKS = load_chunks()


def toks(s):
    return re.findall(r"[a-z0-9]+", s.lower())


def score(q, chunk):
    qt, ct = toks(q), toks(chunk)
    if not qt or not ct:
        return 0.0
    counts = {}
    for t in ct:
        counts[t] = counts.get(t, 0) + 1
    hit = sum(counts.get(t, 0) for t in qt)
    return hit / math.sqrt(len(ct))


def payload(path, q):
    p = path
    for pre in ("/api/index", "/api"):
        if p == pre or p.startswith(pre + "/"):
            p = p[len(pre):] or "/"
    if p in ("", "/"):
        return {"service": "build-a-chatbot-lesson-17", "mode": "keyless",
                "endpoints": ["/health", "/ask?q=..."], "chunks": len(CHUNKS)}
    if p == "/health":
        return {"ok": True, "mode": "keyless", "chunks": len(CHUNKS)}
    if p == "/ask":
        if not q:
            return JSONResponse({"detail": "give q, e.g. /ask?q=what breaks on a host"}, status_code=400)
        best = max(CHUNKS, key=lambda c: score(q, c)) if CHUNKS else ""
        return {"q": q, "answer": best, "score": round(score(q, best), 3),
                "mode": "local retrieval, no model call", "model_used": False}
    return JSONResponse({"detail": "Not Found"}, status_code=404)


@app.get("/{full:path}")
def catch(full: str = "", request: Request = None):
    return payload("/" + full, request.query_params.get("q") if request else None)
