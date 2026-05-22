# main.py - Enterprise RAG System Entry Point
import sys
from pathlib import Path

# Add RAG directory to Python path
RAG_DIR = Path(__file__).parent
sys.path.insert(0, str(RAG_DIR))

from vectorstore import build_vectorstore, load_vectorstore
from ingestion.loader import ingest
from pipeline.models import RBACMetadata, DataSourceType, Classification, UserContext
from pipeline.pipeline import EnterpriseRAGPipeline
import os

# Ensure data directory exists
os.makedirs("data", exist_ok=True)

# ── One-time ingestion ───────────────────────────────────────────────────────
print("Loading documents for ingestion...")
all_docs = []

# Try to load sample documents if they exist
data_files = [
    ("data/hr_policy.pdf", "hr-policy-2024", DataSourceType.PDF, "hr", Classification.INTERNAL, ["hr_manager", "admin", "employee"]),
    ("data/finance_dump.csv", "finance-q3-dump", DataSourceType.DATABASE, "finance", Classification.CONFIDENTIAL, ["finance_analyst", "cfo", "admin"]),
    ("data/audit_logs.json", "audit-logs-oct", DataSourceType.JSON_LOG, "security", Classification.RESTRICTED, ["security_engineer", "admin"]),
    ("data/q3_report.md", "q3-exec-report", DataSourceType.REPORT, "executive", Classification.CONFIDENTIAL, ["executive", "cfo", "admin"]),
]

for file_path, source_id, source_type, dept, classification, roles in data_files:
    if Path(file_path).exists():
        print(f"Loading {file_path}...")
        try:
            rbac = RBACMetadata(
                source_id=source_id,
                source_type=source_type,
                owner_dept=dept,
                classification=classification,
                allowed_roles=roles,
            )
            docs = ingest(file_path, rbac)
            all_docs.extend(docs)
            print(f"✓ Loaded {len(docs)} chunks from {file_path}")
        except Exception as e:
            print(f"✗ Error loading {file_path}: {e}")
    else:
        print(f"⚠ File not found: {file_path}")

if all_docs:
    print(f"\nBuilding vector store with {len(all_docs)} documents...")
    vs = build_vectorstore(all_docs)
    print("✓ Vector store built successfully")
else:
    print("⚠ No documents loaded. Loading existing vector store...")
    vs = load_vectorstore()

# ── Runtime queries ──────────────────────────────────────────────────────────
print("\nInitializing RAG Pipeline...")
pipeline = EnterpriseRAGPipeline(vs)

# Finance analyst — can see confidential finance docs
print("\n" + "="*70)
print("Test Query 1: Finance Analyst")
print("="*70)
analyst = UserContext(
    user_id="u001",
    roles=["finance_analyst"],
    dept="finance",
    clearance=Classification.CONFIDENTIAL,
)
try:
    result = pipeline.query("What were our Q3 revenue figures?", analyst)
    print(f"Question: What were our Q3 revenue figures?")
    print(f"Answer: {result['answer']}")
    print(f"Sources: {result.get('sources', [])}")
    print(f"Documents used: {result.get('chunks_used', 0)}")
except Exception as e:
    print(f"Error in query: {e}")

# Junior employee — only internal access
print("\n" + "="*70)
print("Test Query 2: Junior Employee")
print("="*70)
employee = UserContext(
    user_id="u002",
    roles=["employee"],
    dept="engineering",
    clearance=Classification.INTERNAL,
)
try:
    result = pipeline.query("What is the maternity leave policy?", employee)
    print(f"Question: What is the maternity leave policy?")
    print(f"Answer: {result['answer']}")
    print(f"Sources: {result.get('sources', [])}")
    print(f"Documents used: {result.get('chunks_used', 0)}")
except Exception as e:
    print(f"Error in query: {e}")

print("\n" + "="*70)
print("✅ RAG System Ready!")
print("="*70)
print("\nTo start the Streamlit app, run:")
print("  streamlit run app.py")

