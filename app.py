import os
from flask import Flask, request, jsonify
from openai import OpenAI

client = OpenAI()
# Vector store ID (défini après avoir lancé prepare_vector_store.py)
VECTOR_STORE_ID = os.environ.get("VECTOR_STORE_ID")

if not VECTOR_STORE_ID:
    raise RuntimeError(
        "La variable d'environnement VECTOR_STORE_ID n'est pas définie. "
        "Lance d'abord prepare_vector_store.py puis exporte VECTOR_STORE_ID."
    )

app = Flask(__name__)

@app.route("/ask", methods=["POST"])
def ask():
    """
    Endpoint principal :
    - Reçoit un JSON { "question": "..." }
    - Appelle l'API OpenAI avec l'outil file_search sur le vector store
    - Retourne un JSON { "question": "...", "answer": "..." }
    """
    data = request.get_json(silent=True) or {}
    question = data.get("question")

    if not question:
        return jsonify({"error": "Le champ 'question' est obligatoire."}), 400

    try:
        # Appel à l'API Responses avec l'outil file_search
        response = client.responses.create(
            model="gpt-4.1",  # ou gpt-5.2/gpt-5-mini selon ce que tu veux montrer :contentReference[oaicite:4]{index=4}
            input=question,
            instructions=(
                "Tu es un assistant fiscal. "
                "Tu dois répondre en français uniquement à partir des documents fournis. "
                "Si l'information n'est pas disponible dans les documents, dis-le clairement."
            ),
            tools=[{
                "type": "file_search",
                "vector_store_ids": [VECTOR_STORE_ID],
            }]
        )

        # Helper pratique du SDK : texte de sortie directement :contentReference[oaicite:5]{index=5}
        answer_text = response.output_text

        return jsonify({
            "question": question,
            "answer": answer_text
        })

    except Exception as e:
        # Pour le cours : montrer une gestion d'erreurs simple
        return jsonify({
            "error": "Erreur lors de l'appel à l'API OpenAI.",
            "details": str(e)
        }), 500

if __name__ == "__main__":
    # En prod : utiliser gunicorn/uwsgi, mais pour le cours, debug=True est pratique.
    app.run(debug=True)
