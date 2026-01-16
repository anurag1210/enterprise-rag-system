import json
from pathlib import Path

from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from dotenv import load_dotenv
load_dotenv()

CHUNKS_PATH=Path("/Users/anuraggupta/projects/enterprise-rag-system/data/processed/napoleon-hill-think-and-grow-rich_chunks.jsonl")
INDEX_DIR = Path("data/index/napoleon_hill_faiss")


def load_chunks(path: Path) -> list[Document]:
    docs = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            obj = json.loads(line)
            docs.append(
                Document(
                    page_content=obj["text"],
                    metadata={
                        "document_id": obj["document_id"],
                        "page_number": obj["page_number"],
                        "chunk_id": obj["chunk_id"],
                        **obj.get("metadata", {})
                    }
                )
            )
    return docs

def main():
    print("[INFO] Loading chunks...")
    docs = load_chunks(CHUNKS_PATH)
    print(f"[OK] Loaded {len(docs)} chunks")

    print("[INFO] Creating embeddings + FAISS index...")
    embeddings = OpenAIEmbeddings()
    db = FAISS.from_documents(docs, embeddings)

    INDEX_DIR.mkdir(parents=True, exist_ok=True)
    db.save_local(str(INDEX_DIR))
    print(f"[OK] Index saved to {INDEX_DIR}")

if __name__ == "__main__":
    main()