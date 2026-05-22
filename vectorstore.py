"""Vector store management for RAG system."""
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.documents import Document
from typing import List, Optional
import os

# Initialize embeddings
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

# Vector store path
VECTORSTORE_PATH = "./chroma_db"


def _sanitize_metadata(doc: Document) -> Document:
    """
    Remove empty lists from document metadata.
    Chroma doesn't allow empty list values in metadata.
    """
    cleaned = {}
    for key, value in doc.metadata.items():
        # Skip empty lists, convert None to empty string
        if isinstance(value, list) and len(value) == 0:
            continue
        cleaned[key] = value
    doc.metadata = cleaned
    return doc


def build_vectorstore(documents: List[Document]) -> Chroma:
    """
    Build or update a vector store from documents.
    
    Args:
        documents: List of Document objects to store
        
    Returns:
        Chroma vector store instance
    """
    if not documents:
        return Chroma(
            collection_name="default",
            embedding_function=embeddings,
            persist_directory=VECTORSTORE_PATH,
        )
    
    # Sanitize metadata before adding to Chroma
    documents = [_sanitize_metadata(doc) for doc in documents]
    
    vectorstore = Chroma.from_documents(
        documents=documents,
        embedding=embeddings,
        collection_name="documents",
        persist_directory=VECTORSTORE_PATH,
    )
    
    return vectorstore


def load_vectorstore() -> Chroma:
    """
    Load an existing vector store from disk.
    
    Returns:
        Chroma vector store instance
    """
    # Always use "documents" collection name for consistency
    vectorstore = Chroma(
        collection_name="documents",
        embedding_function=embeddings,
        persist_directory=VECTORSTORE_PATH,
    )
    
    return vectorstore


def add_documents_to_vectorstore(
    vectorstore: Chroma,
    documents: List[Document],
) -> Chroma:
    """
    Add new documents to an existing vector store.
    
    Args:
        vectorstore: Existing Chroma vector store
        documents: List of new documents to add
        
    Returns:
        Updated Chroma vector store instance
    """
    if documents:
        # Sanitize metadata before adding to Chroma
        documents = [_sanitize_metadata(doc) for doc in documents]
        vectorstore.add_documents(documents)
    
    return vectorstore
