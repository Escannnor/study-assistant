from supabase import create_client
from config import SUPABASE_URL, SUPABASE_KEY

def get_mcqs():
    # Initialize Supabase client
    supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
    
    try:
        # Fetch all documents with their MCQs
        response = supabase.table('documents').select('*, mcqs(*)').execute()
        
        if not response.data:
            print("No documents found in the database.")
            return
            
        for doc in response.data:
            print(f"\n📄 Document: {doc['file_name']}")
            print(f"📚 Subject: {doc['subject']}")
            print("-" * 60)
            
            if not doc.get('mcqs'):
                print("No MCQs found for this document.")
                continue
                
            for i, mcq in enumerate(doc['mcqs'], 1):
                print(f"\nQ{i}. {mcq.get('question', 'No question')}")
                
                # Display options
                for j, option in enumerate(mcq.get('options', []), 1):
                    print(f"   {j}. {option}")
                    
                # Show correct answer
                correct_answer = mcq.get('correct_answer', 'Not available')
                print(f"\n   ✅ Correct answer: {correct_answer}")
                print(f"   📌 Type: {mcq.get('question_type', 'general')}")
                
    except Exception as e:
        print(f"Error fetching MCQs: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    get_mcqs()
