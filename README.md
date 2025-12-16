# Bot fiscal – Recherche IA dans des PDFs avec Flask & OpenAI

Ce projet montre comment :

* **charger des PDFs** (ex. documents fiscaux de la DGI),
* les indexer dans un **vector store OpenAI**,
* exposer une **API Flask `/ask`** qui envoie une question à un modèle de langage,
* et renvoyer une **réponse JSON** basée sur ces documents (via l’outil `file_search` de l’API OpenAI).

C’est un bon exemple d’intégration “IA + appli web” pour un bot de questions/réponses sur un corpus de documents.

---

## 1. Architecture du projet

* `prepare_vector_store.py`
  Script qui :

  * crée un **vector store**,
  * parcourt le dossier `files/`,
  * envoie tous les PDFs vers OpenAI,
  * attend la fin de l’indexation,
  * affiche le `VECTOR_STORE_ID` à réutiliser.

* `app.py`
  API Flask qui expose :

  * une route `POST /ask`
  * qui prend un JSON `{ "question": "..." }`,
  * appelle l’API OpenAI (`responses.create`) avec l’outil `file_search` sur ton vector store,
  * renvoie un JSON `{ "question": "...", "answer": "..." }`.

* `files/`
  Dossier où tu mets tes **PDFs** (documents fiscaux, guides, textes de loi, etc.).

---

## 2. Prérequis

* Python 3.10+ (recommandé)
* `pip`
* Optionnel mais recommandé : un environnement virtuel (`venv`)
* Un compte OpenAI avec une **clé API** valide

---

## 3. Installation

Clone ou copie le projet, puis installe les dépendances.

### 3.1. Créer et activer l’environnement virtuel

Dans ton terminal, à la racine du projet :

```bash
cd mpako-doc-bot

# Crée un environnement virtuel (macOS / Linux)
python3 -m venv .venv
source .venv/bin/activate

# Sous Windows (PowerShell)
# python -m venv .venv
# .venv\Scripts\activate
```

### 3.2. Installer les packages Python

```bash
pip install openai flask
```

(Ou `pip install -r requirements.txt` si tu as créé ce fichier.)

---

## 4. Configuration des variables d’environnement

Pour **ne pas mettre ta clé API dans le code**, on passe par des variables d’environnement.

Dans ton terminal (avec l’environnement virtuel activé) :

```bash
export OPENAI_API_KEY="ta_cle_api_openai"

# Tu ajouteras ensuite VECTOR_STORE_ID après avoir lancé le script de préparation.
```

Sur Windows PowerShell, ce serait :

```powershell
$env:OPENAI_API_KEY="ta_cle_api_openai"
```

La librairie Python `OpenAI()` lira automatiquement `OPENAI_API_KEY` dans l’environnement.

---

## 5. Préparer les documents et le vector store

### 5.1. Ajouter tes PDFs

Place tous tes documents dans le dossier :

```text
mpako-doc-bot/
└── files/
    ├── doc1.pdf
    ├── doc2.pdf
    └── facture_normalisee.pdf
```

### 5.2. Lancer `prepare_vector_store.py`

Ce script va :

* créer un vector store,
* envoyer chaque PDF,
* attendre l’indexation,
* afficher l’ID du vector store.

Exécution :

```bash
cd mpako-doc-bot
python prepare_vector_store.py
```

À la fin, tu verras quelque chose comme :

```text
Vector Store ID : vs_6940aaff54b48191aea5c9f9ea989259

Tous les fichiers sont indexés ✅
IMPORTANT : copie ce vector_store_id dans ta config / variable d'environnement :
VECTOR_STORE_ID = vs_6940aaff54b48191aea5c9f9ea989259
```

Ensuite, exporte cette valeur :

```bash
export VECTOR_STORE_ID="vs_6940aaff54b48191aea5c9f9ea989259"
```

(Sur PowerShell : `$env:VECTOR_STORE_ID="vs_..."`)

---

## 6. Lancer l’API Flask

Assure-toi que :

* ton environnement virtuel est activé,
* `OPENAI_API_KEY` et `VECTOR_STORE_ID` sont définies.

Puis :

```bash
cd mpako-doc-bot
python app.py
```

Tu devrais voir :

```text
 * Running on http://127.0.0.1:5000 (Press CTRL+C to quit)
```

---

## 7. Tester l’API `/ask`

Depuis un autre terminal (ou Postman/Insomnia), tu peux tester avec `curl` :

```bash
curl -X POST http://127.0.0.1:5000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "Quels sont les éléments obligatoires d une facture normalisée ?"}'
```

Réponse attendue (exemple) :

```json
{
  "question": "Quels sont les éléments obligatoires d une facture normalisée ?",
  "answer": "… réponse générée à partir des PDF indexés …"
}
```

Ton application web peut ensuite consommer ce JSON pour afficher la réponse dans une interface.

---

## 8. Gestion des vector stores (lister, modifier, supprimer, gérer les fichiers)

Cette section explique comment **gérer tes vector stores** côté Python, en plus du script initial.

### 8.1. Lister tous tes vector stores

Tu peux créer un petit script `list_vector_stores.py` :

```python
from openai import OpenAI

client = OpenAI()

def main():
    vector_stores = client.vector_stores.list()
    for vs in vector_stores.data:
        print(f"- {vs.id} | name={vs.name} | status={vs.status} | size={vs.usage_bytes} bytes")

if __name__ == "__main__":
    main()
```

Exécution :

```bash
python list_vector_stores.py
```

---

### 8.2. Modifier un vector store (nom, expiration, métadonnées)

Pour **renommer** ou mettre à jour certaines propriétés :

```python
from openai import OpenAI

client = OpenAI()

VECTOR_STORE_ID = "vs_6940aaff54b48191aea5c9f9ea989259"

# Exemple : renommer le vector store
client.vector_stores.update(
    vector_store_id=VECTOR_STORE_ID,
    name="DGI - Facture normalisée (prod)"
)

# Exemple : ajouter une règle d’expiration
client.vector_stores.update(
    vector_store_id=VECTOR_STORE_ID,
    expires_after={
        "anchor": "last_active_at",
        "days": 7
    }
)
```

---

### 8.3. Supprimer un vector store

```python
from openai import OpenAI

client = OpenAI()

VECTOR_STORE_ID = "vs_123"

client.vector_stores.delete(
    vector_store_id=VECTOR_STORE_ID
)

print("Vector store supprimé :", VECTOR_STORE_ID)
```

---

### 8.4. Gérer les fichiers dans un vector store

#### Lister les fichiers d’un vector store

```python
from openai import OpenAI

client = OpenAI()
VECTOR_STORE_ID = "vs_123"

files = client.vector_stores.files.list(
    vector_store_id=VECTOR_STORE_ID
)

for f in files.data:
    print(f"- {f.id} | status={f.status}")
```

#### Ajouter un nouveau fichier PDF

```python
from openai import OpenAI

client = OpenAI()
VECTOR_STORE_ID = "vs_123"

with open("nouveau_doc.pdf", "rb") as f:
    client.vector_stores.files.upload_and_poll(
        vector_store_id=VECTOR_STORE_ID,
        file=f
    )
```

#### Supprimer un fichier d’un vector store

```python
from openai import OpenAI

client = OpenAI()
VECTOR_STORE_ID = "vs_123"
FILE_ID = "file_abc123"

client.vector_stores.files.delete(
    vector_store_id=VECTOR_STORE_ID,
    file_id=FILE_ID
)
```

---

## 9. Aller plus loin

* Ajouter une **interface web** (HTML/JS) qui consomme `/ask`.
* Ajouter des logs pour garder l’historique des questions/réponses.
* Gérer plusieurs vector stores selon les thématiques (fiscal, RH, juridique...).

---

## 10. Résumé

Ce projet montre comment :

* connecter une **appli web Python (Flask)** à une **API d’IA**,
* construire une **base de connaissances** à partir de PDFs via les **vector stores**,
* exposer un **endpoint HTTP** pour interroger cette base,
* et **gérer** tes vector stores (liste, mise à jour, suppression, gestion des fichiers).
