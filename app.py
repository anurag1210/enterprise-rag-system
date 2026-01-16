from pathlib import Path
from dotenv import load_dotenv
import streamlit as st

from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.vectorstores import FAISS

load_dotenv()

INDEX_DIR = Path("data/index/napoleon_hill_faiss")

st.set_page_config(page_title="Napoleon Hill RAG", page_icon="📚", layout="wide")

st.title("📚 Napoleon Hill RAG (Local)")
st.caption("Ask questions grounded in the book chunks. Answers include citations to retrieved sources.")

# --- Helpers ---
@st.cache_resource(show_spinner=False)
def load_db():
    if not INDEX_DIR.exists():
        raise FileNotFoundError(
            f"Vector index not found at {INDEX_DIR}. Run: python scripts/build_index.py"
        )
    embeddings = OpenAIEmbeddings()
    db = FAISS.load_local(
        str(INDEX_DIR),
        embeddings,
        allow_dangerous_deserialization=True,
    )
    return db

@st.cache_resource(show_spinner=False)
def load_llm():
    return ChatOpenAI(model="gpt-4o-mini", temperature=0)

def build_prompt(question: str, results):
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
        f"QUESTION:\n{question}\n\n"
        "ANSWER:"
    )
    return prompt

# --- Sidebar controls ---
with st.sidebar:
    st.header("Settings")
    k = st.slider("Top-k retrieved chunks", min_value=3, max_value=12, value=8, step=1)
    show_chunks = st.checkbox("Show retrieved chunks", value=True)
    st.divider()
    st.markdown("**Index path**")
    st.code(str(INDEX_DIR))

# --- Main UI ---
question = st.text_input(
    "Your question",
    placeholder="e.g., What does Napoleon Hill mean by definiteness of purpose?",
)

col1, col2 = st.columns([1, 1], gap="large")

if st.button("Ask", type="primary", disabled=not question.strip()):
    try:
        with st.spinner("Loading index..."):
            db = load_db()
        llm = load_llm()

        with st.spinner("Retrieving relevant chunks..."):
            results = db.similarity_search(question.strip(), k=k)

        with st.spinner("Generating grounded answer..."):
            prompt = build_prompt(question.strip(), results)
            resp = llm.invoke(prompt)
            answer = resp.content

        with col1:
            st.subheader("Answer")
            st.write(answer)

        with col2:
            st.subheader("Retrieved sources")
            if show_chunks:
                for i, r in enumerate(results, 1):
                    meta = r.metadata or {}
                    chunk_id = meta.get("chunk_id", f"chunk_{i}")
                    page = meta.get("page_number", "unknown")
                    st.markdown(f"**SOURCE {i}** — `{chunk_id}` (page {page})")
                    st.write(r.page_content)
                    st.divider()
            else:
                st.info("Enable “Show retrieved chunks” in the sidebar to view sources.")
    except Exception as e:
        st.error(str(e))

st.divider()
st.caption("Tip: Try an out-of-scope question to confirm it refuses to hallucinate.")