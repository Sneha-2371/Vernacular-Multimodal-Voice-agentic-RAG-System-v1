# Vernacular RAG

A local Streamlit prototype for asking questions about the PM-KISAN scheme and viewing the PDF pages retrieved for each answer.

## Features

- Indexes text and page numbers from a local PM-KISAN PDF.
- Retrieves relevant passages from ChromaDB and uses Ollama to generate an answer.
- Lets users request responses in Hindi, Hinglish, or English.
- Shows the retrieved document name and page numbers alongside each answer.

The current interface accepts typed questions. The language selector guides the model’s response, and retrieval quality may vary by language. Scanned PDFs require OCR before the ingestion script can index their text.

## Tech stack

Python, Streamlit, PyMuPDF, Sentence Transformers (`all-MiniLM-L6-v2`), ChromaDB, and Ollama (`llama3.2:3b`).

## Screenshot

*Placeholder for the Streamlit chat screen with the source panel expanded.*

## Installation

1. Clone the repo and install the Python dependencies. Use Python 3.11 or 3.12.

   ```sh
   git clone https://github.com/Sneha-2371/Vernacular-Multimodal-Voice-agentic-RAG-System-v1.git
   cd Vernacular-Multimodal-Voice-agentic-RAG-System-v1
   python -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements.txt
   ```

   In PowerShell, activate the environment with `.venv\Scripts\Activate.ps1`.

2. Install and start [Ollama](https://ollama.com/download), then run `ollama pull llama3.2:3b`.
3. Save a text-selectable PM-KISAN PDF from the [official PM-KISAN portal](https://pmkisan.gov.in/) at `data/raw_documents/PM-KISAN.pdf`. The source PDF and generated index stay local.

## Usage

Run these commands from the repository root:

```sh
python ingest.py
python -m streamlit run app.py
```

The first ingestion run downloads the embedding model. It writes the index to `data/vector_store/`. Rerun ingestion to rebuild the index after replacing the PDF.

Choose a response language and ask a question such as “Who is eligible for PM-KISAN?” Expand **View source documents** to check the retrieved pages against the PDF. Verify scheme guidance against the official document.

## Project structure

- `ingest.py` — extracts PDF text, embeds passages, and builds the local index
- `rag.py` — retrieves passages and requests an answer from Ollama
- `app.py` — Streamlit chat interface
- `test_ollama.py` — standalone check for the local Ollama model

## License

The repository code is licensed under [MIT](LICENSE). The source PDF and model downloads are governed by their own terms.
