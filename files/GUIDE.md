# Guide : 4 étapes

## 1. Clé Groq
console.groq.com > créer un compte > API Keys > Create. Copie la clé et garde-la secrète.

## 2. GitHub
github.com > New repository (Public) > « uploading an existing file » > envoie `main.py`, `requirements.txt`, `index.html`, `README.md`, `pipeline.png` > Commit.

## 3. Render (back)
New > Web Service > ton dépôt.
- Build Command : `pip install -r requirements.txt`
- Start Command : `uvicorn main:app --host 0.0.0.0 --port $PORT`
- Instance : Free
- Environment Variables : nom `GROQ_API_KEY`, valeur = ta clé

Attends « Live », copie l’adresse (https://....onrender.com).

## 4. Hugging Face (front)
1. Dans `index.html`, remplace `https://VOTRE-SERVICE.onrender.com` par ton adresse (sans / à la fin).
2. huggingface.co/new-space > nom > **Static** > Public > Create.
3. Files > Add file > Upload files > `index.html` > Commit.
4. Teste avec un petit PDF contenant du texte.

## À rendre
- Capture pipeline : `pipeline.png`
- Repository : le lien GitHub
- Lien : l’adresse de ton Space

## Pour expliquer au prof
La page envoie le PDF et la question à l’API. L’API découpe le texte, garde les passages qui partagent les mots de la question (BM25), puis le modèle répond à partir de ces passages. C’est du RAG.
