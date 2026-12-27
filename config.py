"""Central configuration for CampusAI (on-device RAG assistant).

All paths are resolved relative to the repository root so the project runs
portably on any Windows/macOS/Linux machine without editing hardcoded paths.
"""

from pathlib import Path
import os

# Project root (CampusAI/)
BASE_DIR = Path(__file__).resolve().parent

# Data & document paths
DATA_DIR = BASE_DIR / "data"
PDF_PATH = DATA_DIR / "AICTE_CS_AIDS_Model_Curriculum.pdf"
SOURCE_URL_FILE = DATA_DIR / "source_url.txt"
EXTRACTED_PAGES_PATH = DATA_DIR / "extracted_pages.jsonl"

DOCUMENT_TITLE = (
    "AICTE Model Curriculum for UG Degree Course in Computer Science and "
    "Engineering (Artificial Intelligence & Data Science - AI&DS), 2021"
)
DOCUMENT_SOURCE_URL = "https://www.aicte.gov.in/sites/default/files/CS%20(AIDS).pdf"

# Retrieval & chunking defaults (Baseline: 500 / 100; Experiment: 800 / 100)
CHUNK_SIZE = int(os.getenv("CAMPUSAI_CHUNK_SIZE", "500"))
CHUNK_OVERLAP = int(os.getenv("CAMPUSAI_CHUNK_OVERLAP", "100"))
TOP_K = int(os.getenv("CAMPUSAI_TOP_K", "5"))
MIN_RELEVANCE_SCORE = float(os.getenv("CAMPUSAI_MIN_RELEVANCE", "0.22"))

# Embedding model (local CPU, lightweight ~90 MB, 256-token max sequence length)
EMBEDDING_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

# Index directory (auto-selected by chunk_size/overlap unless overridden)
def get_index_dir(chunk_size: int = CHUNK_SIZE, chunk_overlap: int = CHUNK_OVERLAP) -> Path:
    return DATA_DIR / f"index_c{chunk_size}_o{chunk_overlap}"

INDEX_DIR = get_index_dir(CHUNK_SIZE, CHUNK_OVERLAP)

# Local LLM via Ollama (strictly local, zero cloud calls)
OLLAMA_BASE_URL = os.getenv("CAMPUSAI_OLLAMA_URL", "http://localhost:11434")
MODEL_NAME = os.getenv("CAMPUSAI_MODEL", "qwen2.5:1.5b")
TEMPERATURE = 0.0
SEED = 42
NUM_CTX = 4096
NUM_PREDICT = 256
REQUEST_TIMEOUT_S = 120

# Exact required refusal message for unanswerable questions
NOT_FOUND_RESPONSE = "I could not find this information in the provided document."

# Output folders
RESULTS_DIR = BASE_DIR / "results"
EVALUATION_DIR = BASE_DIR / "evaluation"
