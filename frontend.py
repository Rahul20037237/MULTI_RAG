"""Enhanced Gradio frontend for RAG system with chatbot interface."""
import sys
import os
from pathlib import Path

# Add RAG directory to Python path
RAG_DIR = Path(__file__).parent
sys.path.insert(0, str(RAG_DIR))

import gradio as gr
import tempfile
import logging
from datetime import datetime

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import RAG components
from ingestion.loader import ingest
from vectorstore import load_vectorstore, add_documents_to_vectorstore
from pipeline.pipeline import EnterpriseRAGPipeline
from pipeline.models import DataSourceType, Classification, RBACMetadata, UserContext

# Try to initialize Supabase, but don't fail if it's not available
supabase_handler = None
try:
    from supabase_client import supabase_handler
    logger.info("✅ Supabase initialized")
except Exception as e:
    logger.warning(f"⚠️ Supabase initialization failed: {e}. System will work without cloud storage.")
    supabase_handler = None


# Global variables
current_pipeline = None
current_vectorstore = None
chat_history = []


def initialize_system():
    """Initialize the RAG system."""
    global current_pipeline, current_vectorstore
    try:
        current_vectorstore = load_vectorstore()
        current_pipeline = EnterpriseRAGPipeline(current_vectorstore)
        logger.info("✅ System initialized successfully")
        return True
    except Exception as e:
        logger.error(f"❌ System initialization failed: {e}")
        return False


def upload_document(file_obj, doc_classification, owner_dept, allowed_roles_str, source_id):
    """Upload a document to the system."""
    try:
        if file_obj is None:
            return "❌ Please select a file to upload", None
        
        # Get file info
        file_path = file_obj.name if hasattr(file_obj, 'name') else str(file_obj)
        file_name = Path(file_path).name
        
        # Determine file type
        ext = Path(file_name).suffix.lower()
        file_type_map = {
            '.pdf': 'PDF',
            '.csv': 'DATABASE',
            '.json': 'JSON_LOG',
            '.md': 'REPORT',
            '.txt': 'TEXT',
        }
        file_type = file_type_map.get(ext, 'TEXT')
        
        # Parse allowed roles
        allowed_roles = [r.strip() for r in allowed_roles_str.split(',') if r.strip()]
        if not allowed_roles:
            allowed_roles = ["admin"]
        
        # Create RBAC metadata
        rbac_metadata = RBACMetadata(
            source_id=source_id or file_name.replace(" ", "-").split(".")[0],
            source_type=DataSourceType[file_type],
            owner_dept=owner_dept,
            classification=Classification[doc_classification.upper()],
            allowed_roles=allowed_roles,
            data_domain=owner_dept,
        )
        
        # Save file temporarily and ingest
        temp_dir = tempfile.gettempdir()
        temp_path = os.path.join(temp_dir, file_name)
        
        with open(temp_path, "wb") as f:
            with open(file_path, "rb") as src:
                f.write(src.read())
        
        # Ingest to vectorstore
        docs = ingest(temp_path, rbac_metadata)
        if current_vectorstore:
            add_documents_to_vectorstore(current_vectorstore, docs)
        
        # Upload to Supabase (optional)
        supabase_msg = ""
        if supabase_handler:
            try:
                supabase_result = supabase_handler.upload_document(
                    file_path=temp_path,
                    file_name=file_name,
                    classification=doc_classification,
                    owner_dept=owner_dept,
                    source_type=file_type,
                    allowed_roles=allowed_roles,
                )
                if supabase_result["success"]:
                    supabase_msg = "\n✅ Uploaded to Supabase cloud storage"
                else:
                    supabase_msg = f"\n⚠️ Supabase: {supabase_result['message']}"
            except Exception as e:
                supabase_msg = f"\n⚠️ Supabase upload failed: {str(e)}"
        
        # Clean up
        if os.path.exists(temp_path):
            os.remove(temp_path)
        
        msg = f"✅ **Document uploaded successfully!**\n\n"
        msg += f"📄 **File:** {file_name}\n"
        msg += f"📊 **Chunks added:** {len(docs)}\n"
        msg += f"🔐 **Classification:** {doc_classification}\n"
        msg += f"🏢 **Department:** {owner_dept}"
        msg += supabase_msg
        
        return msg, gr.update(value=None)
    
    except Exception as e:
        logger.error(f"Upload error: {e}")
        return f"❌ **Error:** {str(e)}", None


def chat_with_rag(message, history, user_role, user_dept, user_clearance):
    """Chat interface for querying the RAG system."""
    try:
        if not message:
            return history, ""
        
        if not current_pipeline:
            error_msg = "❌ System not initialized. Please restart the application."
            history.append({"role": "user", "content": message})
            history.append({"role": "assistant", "content": error_msg})
            return history, ""
        
        # Create user context
        user_context = UserContext(
            user_id="user_001",
            roles=[user_role],
            dept=user_dept,
            clearance=Classification[user_clearance.upper()]
        )
        
        # Query the system
        result = current_pipeline.query(message, user_context)
        
        # Format response with metadata
        response = result['answer']
        
        # Add sources if available
        if result.get('sources') and len(result['sources']) > 0:
            response += f"\n\n---\n**📚 Sources:** {', '.join(result['sources'])}"
        
        # Add metadata
        response += f"\n**📊 Documents used:** {result.get('chunks_used', 0)}"
        response += f"\n**🎯 Route:** {result.get('route', 'general')}"
        
        # Update history with message format
        history.append({"role": "user", "content": message})
        history.append({"role": "assistant", "content": response})
        
        return history, ""
    
    except Exception as e:
        logger.error(f"Query error: {e}")
        error_msg = f"❌ **Error:** {str(e)}\n\nPlease make sure you have uploaded documents first."
        history.append({"role": "user", "content": message})
        history.append({"role": "assistant", "content": error_msg})
        return history, ""


def get_accessible_documents(user_role, user_dept):
    """Get documents accessible to the user."""
    try:
        if not supabase_handler:
            return "⚠️ Supabase not configured. Cannot retrieve document list."
        
        docs = supabase_handler.list_user_documents([user_role], user_dept)
        
        if not docs:
            return "📭 **No accessible documents found**\n\nUpload documents to get started!"
        
        result = f"📚 **Accessible Documents ({len(docs)})**\n\n"
        for i, doc in enumerate(docs, 1):
            result += f"**{i}. {doc['file_name']}**\n"
            result += f"   🔐 Classification: `{doc['classification']}`\n"
            result += f"   📁 Type: `{doc['source_type']}`\n"
            result += f"   🏢 Department: `{doc['owner_dept']}`\n"
            result += f"   📅 Uploaded: `{doc['uploaded_at'][:10]}`\n"
            result += f"   💾 Size: `{doc['file_size']:,} bytes`\n\n"
        
        return result
    
    except Exception as e:
        logger.error(f"Document list error: {e}")
        return f"❌ **Error:** {str(e)}"


def clear_chat():
    """Clear chat history."""
    return [], ""


# Initialize system on startup
initialize_system()

# Custom CSS matching React frontend theme with Font Awesome icons
custom_css = """
@import url('https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css');
@import url('https://fonts.googleapis.com/css2?family=Tektur:wght@400;500;600;700&display=swap');

:root {
    /* Dark theme color palette */
    --bg-primary: #0B0F19;      /* Rich Black - Background */
    --bg-sidebar: #111827;      /* Dark Navy - Sidebar */
    --bg-card: #1F2937;         /* Slate - Card */
    --color-primary: #06B6D4;   /* Cyan - Primary */
    --color-secondary: #8B5CF6; /* Violet - Secondary */
    --bg-user-bubble: #164E63;  /* Cyan Dark - User Bubble */
    --bg-ai-bubble: #374151;    /* Slate Dark - AI Bubble */
    --text-primary: #F9FAFB;    /* Soft White - Text */
    --text-muted: #9CA3AF;      /* Gray - Muted Text */
    --color-success: #10B981;   /* Emerald - Success */
    
    /* Legacy aliases for compatibility */
    --color-70: #0B0F19;
    --color-20: #1F2937;
    --color-10: #06B6D4;
    --color-5: #8B5CF6;
    --accent: #06B6D4;
}

.gradio-container {
    font-family: 'Tektur', sans-serif;
    background: var(--bg-primary);
    min-height: 100vh;
    color: var(--text-primary);
}

.chat-message {
    padding: 1rem;
    border-radius: 0.5rem;
    margin-bottom: 0.5rem;
}

.user-message {
    background: var(--bg-user-bubble);
    color: var(--text-primary);
    border-left: 4px solid var(--color-primary);
}

.bot-message {
    background: var(--bg-ai-bubble);
    color: var(--text-primary);
    border-left: 4px solid var(--color-secondary);
}

.upload-box {
    border: 2px dashed var(--color-primary);
    border-radius: 1rem;
    padding: 2rem;
    text-align: center;
    background: var(--bg-card);
}

.metric-card {
    background: linear-gradient(135deg, var(--color-primary) 0%, var(--color-secondary) 100%);
    color: var(--text-primary);
    padding: 1rem;
    border-radius: 0.5rem;
    text-align: center;
    box-shadow: 0 4px 6px rgba(6, 182, 212, 0.2);
}

.tab-nav button {
    font-weight: 600;
    color: var(--text-primary);
    background: var(--bg-sidebar);
}

.tab-nav button.selected {
    background: var(--color-primary) !important;
    color: var(--text-primary) !important;
    border-bottom: 3px solid var(--color-secondary) !important;
}

.primary-btn {
    background: linear-gradient(135deg, var(--color-primary) 0%, var(--color-secondary) 100%) !important;
    border: none !important;
    color: var(--text-primary) !important;
    font-weight: 600 !important;
    transition: all 0.3s ease !important;
}

.primary-btn:hover {
    background: linear-gradient(135deg, var(--color-secondary) 0%, var(--color-primary) 100%) !important;
    box-shadow: 0 6px 12px rgba(6, 182, 212, 0.4) !important;
    transform: translateY(-2px);
}

.secondary-btn {
    background: var(--bg-card) !important;
    border: 1px solid var(--color-primary) !important;
    color: var(--text-primary) !important;
    transition: all 0.3s ease !important;
}

.secondary-btn:hover {
    background: var(--bg-sidebar) !important;
    box-shadow: 0 6px 12px rgba(139, 92, 246, 0.4) !important;
    transform: translateY(-2px);
}

/* Icon styling */
.icon {
    margin-right: 8px;
    color: var(--color-primary);
}

/* Tab icons */
.tabs button::before {
    font-family: 'Font Awesome 6 Free';
    font-weight: 900;
    margin-right: 8px;
}

/* Header styling */
h1, h2, h3, h4, h5, h6 {
    font-weight: 700;
    color: var(--text-primary);
}

h1 {
    text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.5);
}

/* Button hover effects */
button:hover {
    transform: translateY(-2px);
    transition: all 0.3s ease;
}

/* Card styling */
.card {
    background: var(--bg-card);
    border-radius: 12px;
    padding: 1.5rem;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.3);
    margin-bottom: 1rem;
    border: 1px solid var(--color-primary);
    color: var(--text-primary);
}

/* Ensure all text elements have proper contrast */
.gradio-container {
    color: var(--text-primary);
}

/* Override for elements that should use primary text color */
.primary-btn, .secondary-btn, .metric-card, .user-message, .bot-message {
    color: var(--text-primary) !important;
}

/* Labels and info text */
label {
    color: var(--text-primary) !important;
    font-weight: 500;
}

.info {
    color: var(--text-muted) !important;
}

/* Markdown content */
.markdown-body, .prose, .gr-prose {
    color: var(--text-primary) !important;
}

.markdown-body h1, .markdown-body h2, .markdown-body h3 {
    color: var(--text-primary) !important;
}

/* Chatbot styling */
.chatbot {
    background: var(--bg-card);
    border-radius: 12px;
    border: 2px solid var(--color-primary);
}

/* Input fields */
input, textarea, select {
    border: 2px solid var(--bg-card) !important;
    border-radius: 8px !important;
    transition: all 0.3s ease !important;
    background: var(--bg-sidebar) !important;
    color: var(--text-primary) !important;
}

input:focus, textarea:focus, select:focus {
    border-color: var(--color-primary) !important;
    box-shadow: 0 0 0 3px rgba(6, 182, 212, 0.2) !important;
}

/* Scrollbar styling */
::-webkit-scrollbar {
    width: 10px;
}

::-webkit-scrollbar-track {
    background: var(--bg-sidebar);
}

::-webkit-scrollbar-thumb {
    background: var(--color-primary);
    border-radius: 5px;
}

::-webkit-scrollbar-thumb:hover {
    background: var(--color-secondary);
}

/* Dropdown and select styling */
.dropdown, select option {
    background: var(--bg-sidebar) !important;
    color: var(--text-primary) !important;
}

/* Text color for all paragraphs and spans */
p, span, div:not(.primary-btn):not(.secondary-btn):not(.metric-card):not(.user-message) {
    color: var(--text-primary);
}
"""

# Create Gradio interface
with gr.Blocks(title="🤖 RAG Chatbot", css=custom_css) as demo:
    
    # Header with icons matching React theme
    gr.HTML("""
    <div style="text-align: center; padding: 2rem 0; background: linear-gradient(135deg, #111827 0%, #1F2937 100%); border-radius: 12px; margin-bottom: 1rem; border: 2px solid #06B6D4;">
        <h1 style="font-size: 2.5rem; margin-bottom: 0.5rem; color: #F9FAFB; text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.5);">
            <i class="fas fa-robot" style="color: #06B6D4;"></i>
            Enterprise RAG Chatbot
        </h1>
        <p style="font-size: 1.2rem; color: #9CA3AF; font-weight: 500;">
            <i class="fas fa-shield-alt" style="color: #8B5CF6;"></i> Intelligent Document Q&A with Role-Based Access Control
        </p>
    </div>
    """)
    
    with gr.Tabs() as tabs:
        
        # Chat Tab
        with gr.Tab("💬 Chat", id=0):
            gr.HTML("""
            <h3 style="margin-bottom: 1rem; color: #F9FAFB;">
                <i class="fas fa-comments" style="color: #06B6D4;"></i> Ask questions about your documents
            </h3>
            """)
            
            with gr.Row():
                with gr.Column(scale=3):
                    chatbot = gr.Chatbot(
                        value=[],
                        height=500,
                        show_label=False,
                    )
                    
                    with gr.Row():
                        msg = gr.Textbox(
                            placeholder="💭 Ask me anything about your documents...",
                            show_label=False,
                            scale=4,
                            container=False
                        )
                        submit_btn = gr.Button("🚀 Send", variant="primary", scale=1)
                    
                    with gr.Row():
                        clear_btn = gr.Button("🗑️ Clear Chat", variant="secondary", size="sm")
                
                with gr.Column(scale=1):
                    gr.HTML("""
                    <div class="card" style="background: #1F2937; border: 1px solid #06B6D4;">
                        <h3 style="color: #F9FAFB;"><i class="fas fa-user-circle" style="color: #06B6D4;"></i> User Profile</h3>
                    </div>
                    """)
                    chat_role = gr.Dropdown(
                        ["admin", "finance_analyst", "cfo", "hr_manager", "employee", "security_engineer", "executive"],
                        value="employee",
                        label="🎭 Role",
                        info="Your role determines document access"
                    )
                    chat_dept = gr.Dropdown(
                        ["executive", "finance", "hr", "engineering", "security"],
                        value="engineering",
                        label="🏢 Department"
                    )
                    chat_clearance = gr.Dropdown(
                        ["public", "internal", "confidential", "restricted"],
                        value="internal",
                        label="🔐 Clearance Level"
                    )
                    
                    gr.HTML("<hr style='margin: 1.5rem 0;'>")
                    gr.HTML("""
                    <div class="card" style="background: #1F2937; border: 1px solid #8B5CF6;">
                        <h4 style="color: #F9FAFB;"><i class="fas fa-lightbulb" style="color: #8B5CF6;"></i> Tips</h4>
                        <ul style="text-align: left; padding-left: 1.5rem; color: #9CA3AF;">
                            <li><i class="fas fa-check-circle" style="color: #10B981;"></i> Be specific in your questions</li>
                            <li><i class="fas fa-upload" style="color: #06B6D4;"></i> Upload documents first</li>
                            <li><i class="fas fa-lock" style="color: #8B5CF6;"></i> Check your access level</li>
                            <li><i class="fas fa-comment-dots" style="color: #06B6D4;"></i> Use natural language</li>
                        </ul>
                    </div>
                    """)
            
            # Chat interactions
            submit_btn.click(
                chat_with_rag,
                inputs=[msg, chatbot, chat_role, chat_dept, chat_clearance],
                outputs=[chatbot, msg]
            )
            msg.submit(
                chat_with_rag,
                inputs=[msg, chatbot, chat_role, chat_dept, chat_clearance],
                outputs=[chatbot, msg]
            )
            clear_btn.click(clear_chat, outputs=[chatbot, msg])
        
        # Upload Tab
        with gr.Tab("📤 Upload", id=1):
            gr.HTML("""
            <h3 style="margin-bottom: 1rem; color: #F9FAFB;">
                <i class="fas fa-cloud-upload-alt" style="color: #06B6D4;"></i> Upload documents to the knowledge base
            </h3>
            """)
            
            with gr.Row():
                with gr.Column(scale=2):
                    file_input = gr.File(
                        label="📁 Select File",
                        file_types=[".pdf", ".csv", ".json", ".md", ".txt"],
                        file_count="single"
                    )
                    
                    with gr.Row():
                        classification = gr.Dropdown(
                            ["public", "internal", "confidential", "restricted"],
                            value="internal",
                            label="🔐 Classification",
                            info="Security level of the document"
                        )
                        dept = gr.Dropdown(
                            ["executive", "finance", "hr", "engineering", "security"],
                            value="finance",
                            label="🏢 Department",
                            info="Owning department"
                        )
                    
                    roles = gr.Textbox(
                        "admin, finance_analyst",
                        label="👥 Allowed Roles (comma-separated)",
                        info="Roles that can access this document"
                    )
                    source_id_input = gr.Textbox(
                        label="🆔 Source ID (optional)",
                        placeholder="Auto-generated if empty"
                    )
                    
                    upload_btn = gr.Button("🚀 Upload Document", variant="primary", size="lg")
                
                with gr.Column(scale=1):
                    gr.Markdown("""
                    ### 📋 Supported Formats
                    - 📄 PDF Documents
                    - 📊 CSV Files
                    - 🔧 JSON Logs
                    - 📝 Markdown
                    - 📃 Text Files
                    
                    ### 🔐 Classifications
                    - **Public**: Everyone
                    - **Internal**: Employees
                    - **Confidential**: Specific roles
                    - **Restricted**: Admin/Security
                    """)
            
            upload_output = gr.Markdown(label="📊 Status")
            
            upload_btn.click(
                upload_document,
                inputs=[file_input, classification, dept, roles, source_id_input],
                outputs=[upload_output, file_input]
            )
        
        # Documents Tab
        with gr.Tab("📚 Documents", id=2):
            gr.Markdown("### View your accessible documents")
            
            with gr.Row():
                view_role = gr.Dropdown(
                    ["admin", "finance_analyst", "cfo", "hr_manager", "employee", "security_engineer", "executive"],
                    value="employee",
                    label="🎭 Your Role"
                )
                view_dept = gr.Dropdown(
                    ["executive", "finance", "hr", "engineering", "security"],
                    value="engineering",
                    label="🏢 Your Department"
                )
                view_btn = gr.Button("🔄 Refresh List", variant="primary")
            
            docs_output = gr.Markdown(label="📋 Document List")
            
            view_btn.click(
                get_accessible_documents,
                inputs=[view_role, view_dept],
                outputs=docs_output
            )
        
        # Info Tab
        with gr.Tab("ℹ️ Info", id=3):
            gr.Markdown("""
            ## 🚀 Enterprise RAG System
            
            ### ✨ Features
            
            | Feature | Description |
            |---------|-------------|
            | 🤖 **AI-Powered** | Groq Llama 3.3 70B for intelligent responses |
            | 🔐 **Secure** | Role-based access control (RBAC) |
            | 📚 **Multi-Format** | PDF, CSV, JSON, Markdown, Text |
            | 🎯 **Smart Search** | Semantic search with embeddings |
            | ☁️ **Cloud Storage** | Supabase integration |
            | 💬 **Chat Interface** | Natural conversation flow |
            
            ### 🔐 Security Levels
            
            - **🌍 Public**: Available to everyone
            - **🏢 Internal**: Available to all employees
            - **🔒 Confidential**: Restricted to specific roles
            - **🚨 Restricted**: Admin and security only
            
            ### 👥 Predefined Roles
            
            - `admin` - Full system access
            - `finance_analyst` - Finance documents
            - `cfo` - Executive financial access
            - `hr_manager` - HR documents
            - `employee` - Basic internal access
            - `security_engineer` - Security and audit logs
            - `executive` - Executive reports
            
            ### 🛠️ Technology Stack
            
            - **LLM**: Groq API (Llama 3.3 70B)
            - **Embeddings**: HuggingFace all-MiniLM-L6-v2
            - **Vector DB**: ChromaDB
            - **Storage**: Supabase
            - **Framework**: LangChain + Gradio
            
            ### 📖 How to Use
            
            1. **Upload Documents**: Go to Upload tab and add your files
            2. **Set Permissions**: Configure classification and allowed roles
            3. **Start Chatting**: Ask questions in the Chat tab
            4. **View Documents**: Check accessible documents in Documents tab
            
            ### 🔧 Configuration
            
            Make sure your `.env` file contains:
            ```
            MODEL_NAME=llama-3.3-70b-versatile
            API=your_groq_api_key
            SUPABASE_URL=your_supabase_url
            SUPABASE_service_role=your_service_role_key
            SUPABASE_BUCKET=Beaker
            ```
            
            ---
            
            **Built with ❤️ using LangChain, Groq, and Gradio**
            """)


if __name__ == "__main__":
    demo.launch(
        share=False,
        server_name="0.0.0.0",
        server_port=7862,  # Changed to 7862 to avoid port conflict
        show_error=True
    )

# Made with Bob
