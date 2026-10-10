
import chromadb
import ollama
from sentence_transformers import SentenceTransformer

MODEL_NAME = "llama3.2:3b"

print("Loading embedding model...")
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

client = chromadb.PersistentClient(
    path="data/vector_store"
)

collection = client.get_collection(
    name="government_schemes"
)


def answer_question(question):
    # 1. Convert the question into an embedding
    query_embedding = embedding_model.encode(
        [question],
        normalize_embeddings=True
    ).tolist()[0]

    # 2. Retrieve relevant document chunks
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=8,
        include=["documents", "metadatas"]
    )

    passages = results["documents"][0] or []
    metadata = results["metadatas"][0] or []

    if not passages:
        return {
            "answer": (
                "I could not find relevant information in "
                "the available scheme documents. Please check "
                "the official government guidelines."
            ),
            "sources": []
        }

    # 3. Prepare context and unique source references
    context_parts = []
    sources = []
    seen = set()

    for text, meta in zip(passages, metadata):
        context_parts.append(
            f"[Source: {meta['source']}, "
            f"page {meta['page']}]\n{text}"
        )

        source_key = (
            meta.get("source", "Unknown"),
            meta.get("page", "Unknown")
        )

        if source_key not in seen:
            seen.add(source_key)
            sources.append({
                "source": source_key[0],
                "page": source_key[1]
            })

    context = "\n\n".join(context_parts)

    # 4. Build the RAG prompt
    prompt = f"""
You are a reliable Government Scheme Information Assistant.

Answer using only the retrieved official document passages.

RULES:
1. Read all retrieved passages carefully.
2. Include all relevant conditions when a complete list is requested.
3. Never invent benefits, eligibility rules, or deadlines.
4. If information is incomplete, clearly state the limitation.
5. Follow the language and script of the user's question:
   - Hinglish in Roman script -> reply in Hinglish.
   - Hindi in Devanagari -> reply in Hindi.
   - English -> reply in English.
6. Explain difficult government terms in simple language.
7. Use headings and bullet points when helpful.
8. Mention the relevant source pages in the answer.
9. If the evidence is insufficient, recommend checking
   the official guidelines.

USER QUESTION:
{question}

RETRIEVED OFFICIAL DOCUMENT PASSAGES:
{context}

Provide a clear, sufficiently detailed answer grounded
in the retrieved evidence.
"""

    # 5. Generate the answer using Ollama
    print("Sending question to Ollama...")

    response = ollama.chat(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        options={
            "temperature": 0,
            "num_predict": 350
        }
    )

    print("Response received!")

    answer = response["message"]["content"]

    # 6. Return data for terminal or Streamlit
    return {
        "answer": answer,
        "sources": sources
    }


# 7. Terminal interface
if __name__ == "__main__":
    while True:
        question = input(
            "\nScheme question (or type 'exit'): "
        ).strip()

        if question.lower() == "exit":
            break

        if not question:
            continue

        try:
            result = answer_question(question)

            print("\nAI Answer:\n")
            print(result["answer"])

            print("\nRetrieved sources:")
            for source in result["sources"]:
                print(
                    f"- {source['source']}, "
                    f"page {source['page']}"
                )

        except Exception as error:
            print(f"\nError while generating answer: {error}")
