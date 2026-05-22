# ingestion/loaders.py
import json
from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document
from langchain_text_splitters import (
    MarkdownHeaderTextSplitter,
    RecursiveCharacterTextSplitter,
)
from langchain_experimental.text_splitter import SemanticChunker
from langchain_huggingface import HuggingFaceEmbeddings

from pipeline.models import RBACMetadata, DataSourceType

# Fallback for any oversized single-entry document (DB row or JSON entry > 1000 chars)
_fallback_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)

# Semantic splitter for PDFs — uses embedding similarity to detect topic shifts
_semantic_splitter = SemanticChunker(
    HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2"),
    breakpoint_threshold_type="percentile",  # "standard_deviation" is another good option
    breakpoint_threshold_amount=90,  # only split at the top 10% sharpest breaks
)

# Markdown splitter for reports — splits on headings, adds header context to metadata
_md_splitter = MarkdownHeaderTextSplitter(
    headers_to_split_on=[
        ("#", "h1"),
        ("##", "h2"),
        ("###", "h3"),
    ],
    strip_headers=False,  # keep the heading text in the chunk content
)


# --- PDF loader: semantic chunking ---
def load_pdf(path: str, rbac: RBACMetadata) -> list[Document]:
    raw = PyPDFLoader(path).load()
    chunks = _semantic_splitter.split_documents(raw)
    for doc in chunks:
        doc.metadata.update({**rbac.__dict__, "source_file": path})
    return chunks


# --- Database dump loader: one doc per row, no splitting ---
def load_db_dump(path: str, rbac: RBACMetadata) -> list[Document]:
    import pandas as pd

    df = pd.read_csv(path)
    docs = []
    for idx, row in df.iterrows():
        text = " | ".join(f"{k}: {v}" for k, v in row.items())
        doc = Document(
            page_content=text,
            metadata={**rbac.__dict__, "row_index": idx},
        )
        # Only split if a single row is abnormally large (e.g. a long text column)
        if len(text) > 1000:
            docs.extend(_fallback_splitter.split_documents([doc]))
        else:
            docs.append(doc)
    return docs


# --- JSON log loader: one doc per entry, no splitting ---
def load_json_logs(path: str, rbac: RBACMetadata) -> list[Document]:
    with open(path) as f:
        logs = json.load(f) if path.endswith(".json") else [json.loads(l) for l in f]

    docs = []
    for i, entry in enumerate(logs):
        text = json.dumps(entry, indent=2)
        doc = Document(
            page_content=text,
            metadata={**rbac.__dict__, "log_index": i},
        )
        # Only split if a single entry is abnormally large
        if len(text) > 1000:
            docs.extend(_fallback_splitter.split_documents([doc]))
        else:
            docs.append(doc)
    return docs


# --- Report loader: heading-aware markdown splitting ---
def load_report(path: str, rbac: RBACMetadata) -> list[Document]:
    text = Path(path).read_text()
    chunks = _md_splitter.split_text(
        text
    )  # returns List[Document] with header metadata
    for doc in chunks:
        doc.metadata.update(rbac.__dict__)
    return chunks


# --- Dispatcher (unchanged interface) ---
LOADERS = {
    DataSourceType.PDF: load_pdf,
    DataSourceType.DATABASE: load_db_dump,
    DataSourceType.JSON_LOG: load_json_logs,
    DataSourceType.REPORT: load_report,
}


def ingest(path: str, rbac: RBACMetadata) -> list[Document]:
    loader = LOADERS[rbac.source_type]
    return loader(path, rbac)
