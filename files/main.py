import os, re, io
import requests
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pypdf import PdfReader
from rank_bm25 import BM25Okapi

app = FastAPI(title="Assistant PDF")
# Autorise la page Hugging Face à appeler cette API
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


def mots(texte):
    return re.findall(r"\w+", texte.lower())


def decouper(contenu, taille=800, chevauchement=150):
    passages = []
    for numero, page in enumerate(PdfReader(io.BytesIO(contenu)).pages, start=1):
        texte = " ".join((page.extract_text() or "").split())
        for debut in range(0, len(texte), taille - chevauchement):
            passages.append(f"[page {numero}] {texte[debut:debut + taille]}")
    return passages


@app.get("/")
def accueil():
    return {"statut": "API en ligne"}


@app.post("/ask")
def ask(fichier: UploadFile = File(...), question: str = Form(...)):
    contenu = fichier.file.read()
    if len(contenu) > 5_000_000:
        raise HTTPException(413, "PDF trop gros (5 Mo maximum).")
    try:
        passages = decouper(contenu)
    except Exception:
        raise HTTPException(400, "PDF illisible.")
    if not passages:
        raise HTTPException(400, "Aucun texte trouvé (PDF scanné ?).")

    # Recherche BM25 : les passages qui partagent les mots importants de la question
    scores = BM25Okapi([mots(p) for p in passages]).get_scores(mots(question))
    meilleurs = sorted(range(len(passages)), key=lambda i: scores[i], reverse=True)[:4]
    contexte = "\n\n".join(passages[i] for i in meilleurs)

    reponse = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={"Authorization": f"Bearer {os.environ['GROQ_API_KEY']}"},
        json={"model": "openai/gpt-oss-20b", "max_tokens": 1500, "messages": [
            {"role": "system", "content": "Réponds en français, uniquement à partir des extraits, "
                                          "et cite la page. Si la réponse n'y est pas, dis-le."},
            {"role": "user", "content": f"Extraits :\n{contexte}\n\nQuestion : {question}"}]},
        timeout=60)
    if reponse.status_code != 200:
        raise HTTPException(502, f"Erreur Groq {reponse.status_code} : {reponse.text[:200]}")
    texte = reponse.json()["choices"][0]["message"]["content"]
    return {"reponse": re.sub(r"<think>.*?</think>", "", texte, flags=re.S).strip()}
