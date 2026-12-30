# Assistant IA pour documents PDF

Front : page HTML (Hugging Face Space statique). Back : API FastAPI (Render). Modèle : gpt-oss-20b via Groq.

```mermaid
flowchart TD
  A[Front : Hugging Face] -->|PDF + question, POST /ask| B[API FastAPI : Render]
  B --> C[Extraction et découpage : pypdf]
  C --> D[Recherche BM25 : 4 passages]
  D --> E[gpt-oss-20b via Groq]
  E -->|réponse| A
```

- API : `POST /ask` avec les champs `fichier` et `question`. Documentation : `/docs`.
- Clé : variable d’environnement `GROQ_API_KEY` (jamais dans le code).
