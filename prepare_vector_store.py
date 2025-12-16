import os
import glob
from openai import OpenAI

# Le client lit OPENAI_API_KEY dans les variables d'environnement
client = OpenAI()

def main():
    # 1. Créer un vector store
    vector_store = client.vector_stores.create(
        name="dgi_docs_store"
    )
    vector_store_id = vector_store.id
    print("Vector Store ID :", vector_store_id)

    # 2. Récupérer tous les PDF du dossier ./filess
    pdf_paths = glob.glob("files/*.pdf")

    if not pdf_paths:
        print("Aucun PDF trouvé dans ./filess, ajoute des fichiers avant de relancer.")
        return

    print(f"{len(pdf_paths)} PDF(s) trouvés. Upload et indexation en cours...")

    # 3. Uploader chaque PDF et attendre la fin de l’indexation
    for path in pdf_paths:
        filename = os.path.basename(path)
        print(f" -> envoi de {filename} ...")

        with open(path, "rb") as f:
            client.vector_stores.files.upload_and_poll(
                vector_store_id=vector_store_id,
                file=f
            )

        print(f"    OK : {filename} indexé.")

    print("\nTous les fichiers sont indexés ✅")
    print("IMPORTANT : copie ce vector_store_id dans ta config / variable d'environnement :")
    print("VECTOR_STORE_ID =", vector_store_id)

if __name__ == "__main__":
    main()
