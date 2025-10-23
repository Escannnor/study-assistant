import os
import json
from datetime import datetime
from supabase import create_client
from config import SUPABASE_URL, SUPABASE_KEY

# Initialize Supabase client
supabase_client = create_client(SUPABASE_URL, SUPABASE_KEY)

def store_content(file_path, content, subject, content_type, mcqs, diagrams=None):
    """Store extracted content and generated MCQs in Supabase"""
    try:
        # Store document information
        doc_data = {
            "file_name": os.path.basename(file_path),
            "content": content[:10000],  # Limit content length
            "subject": subject,
            "content_type": content_type,
            "has_diagrams": diagrams.get('has_diagrams', False) if diagrams else False,
            "processed_at": datetime.now().isoformat()
        }
        
        doc_response = supabase_client.table("documents").insert(doc_data).execute()
        
        if doc_response.data:
            document_id = doc_response.data[0]['id']
            
            # Store MCQs
            for mcq in mcqs:
                mcq_data = {
                    "document_id": document_id,
                    "question": mcq.get("question", ""),
                    "options": mcq.get("options", []),
                    "correct_answer": mcq.get("correct_answer", ""),
                    "question_type": mcq.get("type", "general"),
                    "subject": subject
                }
                supabase_client.table("mcqs").insert(mcq_data).execute()
            
            # Store diagram information if available
            if diagrams:
                diagram_data = {
                    "document_id": document_id,
                    "has_diagrams": diagrams.get('has_diagrams', False),
                    "edge_density": diagrams.get('edge_density', 0),
                    "contour_count": diagrams.get('contour_count', 0),
                    "shape_count": diagrams.get('shape_count', 0),
                    "line_count": diagrams.get('line_count', 0),
                    "shapes": json.dumps(diagrams.get('shapes', []))
                }
                supabase_client.table("diagrams").insert(diagram_data).execute()
        
        return True
        
    except Exception as e:
        print(f"Supabase storage error: {e}")
        return False