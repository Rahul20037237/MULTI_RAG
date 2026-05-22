# RAG System with RBAC and Supabase Integration
 Retrieval-Augmented Generation (RAG) system with Role-Based Access Control (RBAC) and Supabase backend integration.

## Features

- 🔐 **Role-Based Access Control (RBAC)** - Secure document access based on user roles and departments
- 📚 **Document Management** - Upload, store, and retrieve documents via Supabase
- 🧠 **Vector Search** - ChromaDB for efficient semantic search
- 🤖 **LLM Integration** - Groq API with Llama 3.3 70B model
- 🚀 **FastAPI Backend** - High-performance REST API
- 🎨 **Gradio Frontend** - User-friendly web interface
- 🐳 **Docker Support** - Easy deployment with Docker

## Architecture

```
├── app.py              # FastAPI application
├── frontend.py         # Gradio UI
├── Settings.py         # Configuration management
├── supabase_client.py  # Supabase integration
├── vectorstore.py      # ChromaDB vector store
├── ingestion/          # Document loading and processing
├── pipeline/           # RAG pipeline components
└── Rbac/              # RBAC enforcement
```

## Prerequisites

- Python 3.11+
- Supabase account with:
  - Storage bucket configured
  - `documents_metadata` table created
  - Service role key (for bypassing RLS)
- Groq API key

## Environment Setup

Create a `.env` file with the following variables:

```env
# LLM Configuration
MODEL_NAME=llama-3.3-70b-versatile
API=your_groq_api_key
TOken_size=512

# Supabase Configuration
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your_publishable_key
SUPABASE_service_role=your_service_role_key
SUPABASE_BUCKET=Beaker

# Legacy (optional)
Supabase_api=your_secret_key
Supabase_url=postgresql://postgres:password@db.project.supabase.co:5432/postgres
```

**Important:** Use `SUPABASE_service_role` for backend operations to bypass Row-Level Security (RLS) policies.

## Installation

### Local Development

1. Clone the repository:
```bash
git clone <repository-url>
cd RAG
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
# FastAPI backend
uvicorn app:app --reload --port 8000

# Gradio frontend
python frontend.py
```

### Docker Deployment

1. Build the Docker image:
```bash
docker build -t rag-system .
```

2. Run the container:
```bash
docker run -d \
  --name rag-system \
  -p 8000:8000 \
  --env-file .env \
  -v $(pwd)/chroma_db:/app/chroma_db \
  rag-system
```

3. Access the API at `http://localhost:8000`

## Supabase Setup

### 1. Create Storage Bucket

```sql
-- Create a storage bucket for documents
INSERT INTO storage.buckets (id, name, public)
VALUES ('Beaker', 'Beaker', false);
```

### 2. Create Documents Metadata Table

```sql
CREATE TABLE documents_metadata (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    file_name TEXT NOT NULL,
    file_path TEXT NOT NULL UNIQUE,
    classification TEXT NOT NULL,
    owner_dept TEXT NOT NULL,
    source_type TEXT NOT NULL,
    allowed_roles TEXT,
    uploaded_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    file_size BIGINT,
    storage_path TEXT NOT NULL
);

-- Create index for faster queries
CREATE INDEX idx_documents_classification ON documents_metadata(classification);
CREATE INDEX idx_documents_owner_dept ON documents_metadata(owner_dept);
```

### 3. Configure RLS Policies (Optional)

If you want to use RLS with the publishable key:

```sql
-- Enable RLS
ALTER TABLE documents_metadata ENABLE ROW LEVEL SECURITY;

-- Policy for service role (bypass RLS)
CREATE POLICY "Service role has full access"
ON documents_metadata
FOR ALL
TO service_role
USING (true)
WITH CHECK (true);

-- Policy for authenticated users
CREATE POLICY "Users can read their accessible documents"
ON documents_metadata
FOR SELECT
TO authenticated
USING (
    classification = 'public' OR
    owner_dept = current_setting('request.jwt.claims', true)::json->>'dept'
);
```

## API Endpoints

### Document Upload
```bash
POST /upload
Content-Type: multipart/form-data

{
  "file": <file>,
  "classification": "internal",
  "owner_dept": "engineering",
  "allowed_roles": ["developer", "admin"]
}
```

### Query Documents
```bash
POST /query
Content-Type: application/json

{
  "query": "What is the deployment process?",
  "user_roles": ["developer"],
  "user_dept": "engineering"
}
```

### Health Check
```bash
GET /health
```

## Troubleshooting

### RLS Policy Error (403 Unauthorized)

**Problem:** `new row violates row-level security policy`

**Solution:** Ensure you're using the service role key in your `.env`:
```env
SUPABASE_service_role=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

The service role key bypasses RLS policies and is required for backend operations.

### ChromaDB Persistence

ChromaDB data is stored in `./chroma_db/`. Ensure this directory is:
- Writable by the application
- Mounted as a volume in Docker deployments
- Backed up regularly

### Connection Issues

If you encounter connection issues:
1. Verify Supabase URL and keys are correct
2. Check network connectivity to Supabase
3. Ensure storage bucket exists and is accessible
4. Verify the `documents_metadata` table exists

## Development

### Project Structure

- **ingestion/**: Document loading and chunking
  - `loader.py`: Document loaders for various formats
  - `Vector_db.py`: Vector database operations

- **pipeline/**: RAG pipeline components
  - `Query.py`: Query processing
  - `pre_reterival.py`: Query preprocessing
  - `post_reterival.py`: Result post-processing
  - `pipeline.py`: Main RAG pipeline

- **Rbac/**: Access control
  - `enforcer.py`: RBAC enforcement logic
  - `policy_client.py`: Policy management
  - `api.py`: RBAC API endpoints

### Running Tests

```bash
pytest tests/
```

## Security Considerations

1. **Never commit `.env` files** - Use environment variables or secrets management
2. **Use service role key only in backend** - Never expose it to frontend
3. **Implement proper authentication** - Add user authentication before production
4. **Enable RLS policies** - For additional security layer
5. **Rotate keys regularly** - Update API keys and tokens periodically

## License

[Your License Here]

## Contributing

Contributions are welcome! Please open an issue or submit a pull request.

## Support

For issues and questions, please open a GitHub issue.