
from pathlib import Path
import fitz
import chromadb
from sentence_transformers import SentenceTransformer

PDF_PATH = Path("data/raw_documents/PM-KISAN.pdf")
DB_PATH = "data/vector_store"
COLLECTION_NAME = "government_schemes"

if not PDF_PATH.exists():
    raise FileNotFoundError(f"PDF not found: {PDF_PATH}")

print("Loading embedding model...")
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

client = chromadb.PersistentClient(path=DB_PATH)

# Rebuild this collection when ingestion is rerun.
try:
    client.delete_collection(COLLECTION_NAME)
except Exception:
    pass

collection = client.create_collection(
    name=COLLECTION_NAME,
    metadata={"hnsw:space": "cosine"}
)

def split_text(text, chunk_size=1800, overlap=250):
    text = " ".join(text.split())
    chunks = []
    start = 0

    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end == len(text):
            break

        start = end - overlap

    return chunks

documents = []
metadatas = []
ids = []

with fitz.open(PDF_PATH) as pdf:
    for page_number, page in enumerate(pdf, start=1):
        page_text = page.get_text("text")

        for chunk_number, chunk in enumerate(split_text(page_text)):
            documents.append(chunk)
            metadatas.append({
                "scheme": "PM-KISAN",
                "source": PDF_PATH.name,
                "page": page_number
            })
            ids.append(f"pmkisan-p{page_number}-c{chunk_number}")

if not documents:
    raise ValueError(
        "No text extracted. Check whether the PDF is scanned."
    )

print(f"Extracted {len(documents)} chunks.")
print("Generating embeddings...")

embeddings = embedding_model.encode(
    documents,
    normalize_embeddings=True,
    show_progress_bar=True
).tolist()

collection.add(
    ids=ids,
    documents=documents,
    metadatas=metadatas,
    embeddings=embeddings
)

print(f"Successfully indexed {collection.count()} chunks.")
print(f"Database saved at: {DB_PATH}")
