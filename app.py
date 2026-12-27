"""CampusAI — Private On-Device University Document Assistant (Streamlit UI)."""

from __future__ import annotations

import streamlit as st

import config
from src.llm_client import OllamaConnectionError, OllamaModelMissingError
from src.pdf_loader import get_pdf_info
from src.rag_pipeline import CampusAIRAG


st.set_page_config(
    page_title="CampusAI — On-Device Document Assistant",
    page_icon="🎓",
    layout="wide",
)

# Subtle clean styling
st.markdown(
    """
    <style>
    .main-header {
        background: linear-gradient(135deg, #0f172a 0%, #1e3a5f 100%);
        color: white;
        padding: 1.4rem 1.8rem;
        border-radius: 12px;
        margin-bottom: 1.2rem;
    }
    .main-header h1 {
        margin: 0;
        font-size: 1.9rem;
        color: #ffffff;
    }
    .main-header p {
        margin: 0.35rem 0 0 0;
        color: #cbd5e1;
        font-size: 0.98rem;
    }
    .privacy-badge {
        display: inline-block;
        background: #dcfce7;
        color: #166534;
        padding: 0.25rem 0.65rem;
        border-radius: 999px;
        font-size: 0.82rem;
        font-weight: 600;
        margin-top: 0.5rem;
    }
    .answer-box {
        background: #f8fafc;
        border-left: 4px solid #2563eb;
        padding: 1rem 1.2rem;
        border-radius: 8px;
        margin-top: 0.6rem;
        font-size: 1.02rem;
        line-height: 1.55;
        color: #0f172a;
    }
    .notfound-box {
        background: #fff7ed;
        border-left: 4px solid #ea580c;
        padding: 1rem 1.2rem;
        border-radius: 8px;
        margin-top: 0.6rem;
        color: #7c2d12;
        font-size: 1.0rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource(show_spinner="Loading local RAG index and embedding model...")
def get_rag_engine(chunk_size: int, chunk_overlap: int) -> tuple[CampusAIRAG, dict]:
    engine = CampusAIRAG(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    manifest = engine.ensure_ready()
    return engine, manifest


# Header
st.markdown(
    """
    <div class="main-header">
        <h1>🎓 CampusAI — On-Device Document Assistant</h1>
        <p>Ask questions about the official AICTE B.Tech AI &amp; Data Science Model Curriculum.
        Every answer runs 100% locally on this laptop and shows its exact source page and passage.</p>
        <span class="privacy-badge">🔒 100% On-Device • Zero Cloud APIs • Works Offline After Setup</span>
    </div>
    """,
    unsafe_allow_html=True,
)

# Sidebar — Document info & System status
pdf_info = get_pdf_info(config.PDF_PATH)

with st.sidebar:
    st.header("📄 Document Information")
    if pdf_info["exists"]:
        st.markdown(f"**Document:** {config.DOCUMENT_TITLE}")
        st.markdown(f"**File:** `{config.PDF_PATH.name}` ({pdf_info['size_mb']} MB)")
        st.markdown(f"**Total PDF Pages:** `{pdf_info['page_count']}`")
        st.markdown(f"**Source:** [Official AICTE PDF]({config.DOCUMENT_SOURCE_URL})")
    else:
        st.error(f"PDF missing at `{config.PDF_PATH}`")

    st.divider()
    st.header("⚙️ Local AI Settings")
    chunk_choice = st.selectbox(
        "Chunking Configuration",
        options=[(500, 100), (800, 100)],
        format_func=lambda x: f"Chunk {x[0]} / Overlap {x[1]}" + (" (Baseline)" if x[0] == 500 else " (Experiment)"),
        index=0,
    )
    chunk_size, chunk_overlap = chunk_choice

    st.markdown(f"**LLM Model:** `{config.MODEL_NAME}` (Ollama)")
    st.markdown(f"**Embeddings:** `{config.EMBEDDING_MODEL_NAME}` (CPU)")
    st.markdown(f"**Temperature:** `{config.TEMPERATURE}` | **Top-K:** `{config.TOP_K}`")

    st.divider()
    st.header("🩺 System Status")

    # Initialize RAG engine (auto-builds index if missing)
    rag_engine = None
    manifest = None
    if pdf_info["exists"]:
        try:
            rag_engine, manifest = get_rag_engine(chunk_size, chunk_overlap)
            st.success(
                f"FAISS Index Ready: **{manifest['num_chunks']}** chunks "
                f"(max {manifest['max_token_len']}/{manifest['max_seq_length']} tokens)"
            )
        except Exception as exc:
            st.error(f"Index Error: {exc}")

    # Check Ollama health
    if rag_engine is not None:
        running, has_model, status_msg = rag_engine.llm.check_health()
        if running and has_model:
            st.success(f"Ollama: {status_msg}")
        elif running and not has_model:
            st.warning(status_msg)
        else:
            st.error(status_msg)


# Main Q&A area
if not pdf_info["exists"]:
    st.error(
        f"The document `{config.PDF_PATH}` was not found. "
        "Please download the AICTE PDF into the `data/` folder and restart."
    )
    st.stop()

st.subheader("Ask a Question")

example_questions = [
    "How many total credits are proposed for the four-year B.Tech AI & DS program?",
    "What is the credit value for 1 hour of Practical (P) per week?",
    "How many credits are assigned to Program Core Courses?",
    "What is the annual tuition fee for B.Tech AI & DS students?",
]

cols = st.columns(len(example_questions))
for i, eq in enumerate(example_questions):
    if cols[i].button(eq[:42] + ("..." if len(eq) > 42 else ""), key=f"ex_{i}", help=eq, use_container_width=True):
        st.session_state["question_input"] = eq

question = st.text_input(
    "Type your question about the AICTE AI & DS Model Curriculum:",
    key="question_input",
    placeholder="e.g., How many credits are allocated to Humanities & Social Science Courses?",
)

ask_clicked = st.button("Ask CampusAI", type="primary")

if ask_clicked:
    if not question or not question.strip():
        st.warning("Please enter a question before clicking **Ask CampusAI**.")
    elif rag_engine is None:
        st.error("The retrieval index is not ready. Check the error message in the sidebar.")
    else:
        with st.spinner("Searching local FAISS index and generating answer with Ollama..."):
            try:
                result = rag_engine.answer_question(question)
            except OllamaConnectionError as exc:
                st.error(f"**Ollama Not Running:** {exc}")
                st.info("Tip: Launch the Ollama app or run `ollama serve` in a terminal, then try again.")
            except OllamaModelMissingError as exc:
                st.error(f"**Model Missing:** {exc}")
                st.info(f"Tip: Run `ollama pull {config.MODEL_NAME}` once while online.")
            except ValueError as exc:
                st.warning(str(exc))
            except Exception as exc:
                st.error(f"Unexpected error: {exc}")
            else:
                st.divider()
                if result.is_not_found:
                    st.subheader("Result")
                    st.markdown(
                        f'<div class="notfound-box">⚠️ <strong>{result.answer}</strong></div>',
                        unsafe_allow_html=True,
                    )
                    m1, m2, m3 = st.columns(3)
                    m1.metric("Total Response Time", f"{result.total_time_s:.2f} s")
                    m2.metric("Top Similarity", f"{result.top_similarity:.3f}")
                    m3.metric("Retrieval / Generation", f"{result.retrieval_time_s:.2f}s / {result.generation_time_s:.2f}s")
                else:
                    st.subheader("Answer")
                    st.markdown(
                        f'<div class="answer-box">{result.answer}</div>',
                        unsafe_allow_html=True,
                    )

                    st.write("")
                    m1, m2, m3, m4 = st.columns(4)
                    m1.metric("PDF Page", f"Page {result.source_pdf_page}")
                    m2.metric(
                        "Printed Page",
                        f"Page {result.source_printed_page}" if result.source_printed_page is not None else "N/A",
                    )
                    m3.metric("Response Time", f"{result.total_time_s:.2f} s")
                    m4.metric("Top Similarity", f"{result.top_similarity:.3f}")

                    st.caption(
                        f"Timing breakdown — Retrieval: {result.retrieval_time_s:.3f}s | "
                        f"Generation: {result.generation_time_s:.3f}s | "
                        f"Tokens in/out: {result.prompt_eval_count}/{result.eval_count}"
                    )

                    st.subheader("Source Passage Used")
                    page_label = f"PDF Page {result.source_pdf_page}"
                    if result.source_printed_page is not None:
                        page_label += f" (Printed Page {result.source_printed_page})"
                    st.info(f"**{page_label}**\n\n{result.source_passage}")

                with st.expander(f"View All Top-{len(result.retrieved_chunks)} Retrieved Passages"):
                    for c in result.retrieved_chunks:
                        p_lbl = f"PDF Page {c['pdf_page']}"
                        if c.get("printed_page") is not None:
                            p_lbl += f" | Printed Page {c['printed_page']}"
                        st.markdown(
                            f"**Rank #{c['rank']}** — {p_lbl} | Cosine Similarity: `{c['score']:.4f}` "
                            f"| Length: `{c['char_len']} chars / {c['token_len']} tokens`"
                        )
                        st.code(c["text"], language=None)
