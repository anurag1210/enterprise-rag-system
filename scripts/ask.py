from pathlib import Path
from dotenv import load_dotenv

from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.vectorstores import FAISS

load_dotenv()

INDEX_DIR = Path("data/index/napoleon_hill_faiss")


def main():
    if not INDEX_DIR.exists():
        raise FileNotFoundError(
            f"Index not found at {INDEX_DIR}. Run: python scripts/build_index.py"
        )

    embeddings = OpenAIEmbeddings()
    db = FAISS.load_local(
        str(INDEX_DIR),
        embeddings,
        allow_dangerous_deserialization=True
    )

    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    print("RAG is ready. Ask a question (type 'exit' to quit).")

    while True:
        q = input("\n> ").strip()
        if not q or q.lower() in {"exit", "quit"}:
            break

        # 1) Retrieve
        results = db.similarity_search(q, k=8)

        print("\n--- Retrieved chunks (top-k) ---")
        for i, r in enumerate(results, 1):
            meta = r.metadata or {}
            chunk_id = meta.get("chunk_id", "unknown_chunk")
            page = meta.get("page_number", "unknown_page")
            snippet = r.page_content.replace("\n", " ")[:240]
            print(f"{i}) {chunk_id} | page={page} | {snippet}...")

        # 2) Generate grounded answer (with citations + quote requirement)
        context_blocks = []
        for i, r in enumerate(results, 1):
            meta = r.metadata or {}
            chunk_id = meta.get("chunk_id", f"chunk_{i}")
            page = meta.get("page_number", "unknown")
            context_blocks.append(
                f"[SOURCE {i}] chunk_id={chunk_id} page={page}\n{r.page_content}"
            )

        context = "\n\n".join(context_blocks)

        prompt = (
            "You are answering questions about Napoleon Hill's book.\n"
            "Use ONLY the context provided.\n"
            "If the answer isn't in the context, say: 'I don't know based on the provided text.'\n"
            "If the answer IS in the context, you MUST answer and include:\n"
            "1) a 1–2 sentence explanation\n"
            "2) one short supporting quote (max 25 words)\n"
            "3) citations like (SOURCE 1)\n\n"
            f"CONTEXT:\n{context}\n\n"
            f"QUESTION:\n{q}\n\n"
            "ANSWER:"
        )

        # Debug: ensure context is actually present
        print(f"\n[DEBUG] Context chars: {len(context)}")

        resp = llm.invoke(prompt)
        print("\n--- Answer ---")
        print(resp.content)


if __name__ == "__main__":
    main()