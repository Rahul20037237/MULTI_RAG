"""Test script to verify RAG system functionality."""
import logging
import sys
from pathlib import Path
from vectorstore import load_vectorstore
from pipeline.pipeline import EnterpriseRAGPipeline
from pipeline.models import UserContext, Classification

# Fix Windows console encoding
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_system():
    """Test the RAG system."""
    print("=" * 60)
    print("Testing RAG System")
    print("=" * 60)
    
    # 1. Load vectorstore
    print("\n[1] Loading vectorstore...")
    try:
        vectorstore = load_vectorstore()
        print(f"[OK] Vectorstore loaded: {vectorstore._collection.name}")
        
        # Check if vectorstore has documents
        try:
            count = vectorstore._collection.count()
            print(f"[INFO] Documents in vectorstore: {count}")
            
            if count == 0:
                print("[WARNING] Vectorstore is empty! Upload documents first.")
                print("   Use the frontend to upload documents or run:")
                print("   python -c \"from ingestion.loader import ingest; from vectorstore import add_documents_to_vectorstore, load_vectorstore; from pipeline.models import *; docs = ingest('your_file.pdf', RBACMetadata(source_id='test', source_type=DataSourceType.PDF, owner_dept='engineering', classification=Classification.INTERNAL, allowed_roles=['employee'], data_domain='engineering')); add_documents_to_vectorstore(load_vectorstore(), docs)\"")
                return False
        except Exception as e:
            print(f"[WARNING] Could not count documents: {e}")
    except Exception as e:
        print(f"[ERROR] Failed to load vectorstore: {e}")
        return False
    
    # 2. Initialize pipeline
    print("\n[2] Initializing RAG pipeline...")
    try:
        pipeline = EnterpriseRAGPipeline(vectorstore)
        print("[OK] Pipeline initialized")
    except Exception as e:
        print(f"[ERROR] Failed to initialize pipeline: {e}")
        return False
    
    # 3. Test query
    print("\n[3] Testing query...")
    try:
        user_context = UserContext(
            user_id="test_user",
            roles=["employee", "admin"],
            dept="engineering",
            clearance=Classification.INTERNAL
        )
        
        test_query = "What is this document about?"
        print(f"Query: '{test_query}'")
        print(f"User: {user_context.user_id} | Roles: {user_context.roles} | Dept: {user_context.dept}")
        
        result = pipeline.query(test_query, user_context)
        
        print("\n[RESULT]")
        print(f"Answer: {result['answer'][:200]}...")
        print(f"Sources: {result.get('sources', [])}")
        print(f"Chunks used: {result.get('chunks_used', 0)}")
        print(f"Route: {result.get('route', 'unknown')}")
        
        if result.get('chunks_used', 0) == 0:
            print("\n[WARNING] No documents found! This could mean:")
            print("   1. Vectorstore is empty (upload documents)")
            print("   2. User doesn't have access to documents")
            print("   3. Query doesn't match any documents")
            return False
        
        print("\n[OK] Query successful!")
        return True
        
    except Exception as e:
        print(f"[ERROR] Query failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    print("\n" + "=" * 60)
    print("[SUCCESS] All tests passed!")
    print("=" * 60)
    return True


if __name__ == "__main__":
    success = test_system()
    exit(0 if success else 1)

# Made with Bob
