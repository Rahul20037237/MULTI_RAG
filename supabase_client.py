"""Supabase client for RAG system - handles document uploads and metadata storage."""
from supabase import create_client, Client
from Settings import settings
import os
import logging
from datetime import datetime
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)


class SupabaseHandler:
    """Handles all Supabase operations for document management."""
    
    def __init__(self):
        """Initialize Supabase client from environment variables."""
        # Use service role key to bypass RLS policies
        if settings.SUPABASE_URL and settings.SUPABASE_service_role:
            self.url = settings.SUPABASE_URL
            self.key = settings.SUPABASE_service_role
            logger.info("✅ Using service role key (bypasses RLS)")
        elif settings.SUPABASE_URL and settings.SUPABASE_KEY:
            self.url = settings.SUPABASE_URL
            self.key = settings.SUPABASE_KEY
            logger.warning("⚠️ Using publishable key - may encounter RLS issues. Use service role key for backend operations.")
        else:
            # Fall back to parsing PostgreSQL connection string
            self.url = settings.Supabase_url
            self.key = settings.Supabase_api
            logger.warning("⚠️ Using legacy PostgreSQL credentials. Recommend setting SUPABASE_URL and SUPABASE_service_role.")
            
            if "postgresql://" in self.url:
                # Parse PostgreSQL connection string to get Supabase REST API URL
                try:
                    host_part = self.url.split("@")[1].split(":")[0]
                    if host_part.startswith("db."):
                        host_part = host_part[3:]
                    self.url = f"https://{host_part}"
                    logger.info(f"Extracted REST API URL: {self.url}")
                except Exception as e:
                    raise ValueError(f"Failed to parse Supabase URL: {e}")
        
        self.client: Client = create_client(self.url, self.key)
    
    def upload_document(
        self,
        file_path: str,
        file_name: str,
        classification: str = "internal",
        owner_dept: str = "unknown",
        source_type: str = "document",
        allowed_roles: Optional[list[str]] = None,
    ) -> Dict[str, Any]:
        """
        Upload a document to Supabase storage and record metadata.
        
        Args:
            file_path: Local path to the file
            file_name: Name to store as in Supabase
            classification: Classification level (public, internal, confidential, restricted)
            owner_dept: Department that owns the document
            source_type: Type of document (pdf, csv, json, md)
            allowed_roles: List of roles that can access this document
            
        Returns:
            Dictionary with upload status and metadata
        """
        try:
            # Upload file to Supabase storage
            bucket_name = settings.SUPABASE_BUCKET or "documents"
            logger.info(f"Using Supabase bucket: {bucket_name}")
            
            with open(file_path, "rb") as f:
                file_content = f.read()
            
            response = self.client.storage.from_(bucket_name).upload(
                f"{owner_dept}/{file_name}",
                file_content
            )
            
            # Handle upload error responses from Supabase
            if hasattr(response, "error") and response.error:
                raise ValueError(response.error)
            if isinstance(response, dict) and response.get("error"):
                raise ValueError(response["error"])
            
            # Store metadata in database
            if allowed_roles is None:
                allowed_roles = []
            
            metadata_record = {
                "file_name": file_name,
                "file_path": f"{owner_dept}/{file_name}",
                "classification": classification,
                "owner_dept": owner_dept,
                "source_type": source_type,
                "allowed_roles": ",".join(allowed_roles) if allowed_roles else "",
                "uploaded_at": datetime.now().isoformat(),
                "file_size": len(file_content),
                "storage_path": f"{owner_dept}/{file_name}",
            }
            
            db_response = self.client.table("documents_metadata").insert(metadata_record).execute()
            if hasattr(db_response, "error") and db_response.error:
                raise ValueError(db_response.error)
            if isinstance(db_response, dict) and db_response.get("error"):
                raise ValueError(db_response["error"])
            
            return {
                "success": True,
                "message": f"Document {file_name} uploaded successfully",
                "file_path": f"{owner_dept}/{file_name}",
                "metadata_id": db_response.data[0]["id"] if db_response.data else None,
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"Upload failed: {str(e)}",
                "error": str(e),
            }
    
    def get_document_metadata(self, document_id: str) -> Optional[Dict[str, Any]]:
        """Get metadata for a specific document."""
        try:
            response = self.client.table("documents_metadata").select("*").eq("id", document_id).execute()
            if hasattr(response, "error") and response.error:
                logger.warning(f"Supabase metadata query failed: {response.error}")
                return None
            if isinstance(response, dict) and response.get("error"):
                logger.warning(f"Supabase metadata query failed: {response['error']}")
                return None
            return response.data[0] if response.data else None
        except Exception as e:
            logger.warning(f"Error retrieving metadata: {e}")
            return None
    
    def list_user_documents(
        self,
        user_roles: list[str],
        user_dept: str,
    ) -> list[Dict[str, Any]]:
        """List documents accessible to a user based on roles and department."""
        try:
            response = self.client.table("documents_metadata").select("*").execute()
            if hasattr(response, "error") and response.error:
                logger.warning(f"Supabase list query failed: {response.error}")
                return []
            if isinstance(response, dict) and response.get("error"):
                logger.warning(f"Supabase list query failed: {response['error']}")
                return []
            
            accessible_docs = []
            for doc in response.data or []:
                allowed_roles = doc.get("allowed_roles", "").split(",") if doc.get("allowed_roles") else []
                
                if any(role in allowed_roles for role in user_roles):
                    accessible_docs.append(doc)
            
            return accessible_docs
        except Exception as e:
            logger.warning(f"Error listing documents: {e}")
            return []
    
    def delete_document(self, file_path: str, owner_dept: str) -> Dict[str, Any]:
        """Delete a document from storage and database."""
        try:
            bucket_name = settings.SUPABASE_BUCKET or "documents"
            
            # Delete from storage
            self.client.storage.from_(bucket_name).remove([file_path])
            
            # Delete from database
            self.client.table("documents_metadata").delete().eq("file_path", file_path).execute()
            
            return {
                "success": True,
                "message": f"Document deleted successfully",
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"Delete failed: {str(e)}",
                "error": str(e),
            }


# Initialize global instance
supabase_handler = SupabaseHandler()
