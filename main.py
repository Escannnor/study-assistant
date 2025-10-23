import os
import time
from datetime import datetime
from modules.file_processor import FileProcessor
from modules.content_analyzer import ContentAnalyzer
from modules.diagram_detector import DiagramDetector
from modules.supabase_handler import store_content
from modules.utils import setup_logging, get_input_files, select_files_to_process, save_results, clean_temp_directory

def main():
    """Main application function with file selection"""
    logger = setup_logging()
    logger.info("Starting Study Assistant Tool")
    
    # Get all input files
    all_files = get_input_files()
    
    if not all_files:
        logger.warning("No supported files found in input_files directory")
        print("Please add PDF or image files to the input_files folder and try again.")
        return
    
    # Let user select which files to process
    selected_files = select_files_to_process(all_files)
    
    if not selected_files:
        print("No files selected. Exiting.")
        return
    
    print(f"\nSelected {len(selected_files)} files for processing:")
    for file in selected_files:
        print(f"  - {os.path.basename(file)}")
    
    # Initialize processors
    file_processor = FileProcessor()
    content_analyzer = ContentAnalyzer()
    diagram_detector = DiagramDetector()
    
    results = []
    
    for file_path in selected_files:
        try:
            logger.info(f"Processing: {os.path.basename(file_path)}")
            print(f"\nProcessing: {os.path.basename(file_path)}")
            
            start_time = time.time()
            
            # Extract content from file
            content = file_processor.extract_content_from_file(file_path)
            
            if not content or len(content.strip()) < 10:
                logger.warning(f"Insufficient content extracted from {file_path}")
                print("Insufficient content extracted. Skipping...")
                continue
            
            # Classify content
            subject, content_type = content_analyzer.classify_content(content)
            logger.info(f"Classified as: {subject} ({content_type})")
            
            # Detect equations
            equations = file_processor.detect_equations(content)
            logger.info(f"Found {len(equations)} equations")
            
            # Detect diagrams (for images)
            diagrams = None
            if file_path.lower().endswith(('.png', '.jpg', '.jpeg', '.tiff', '.bmp')):
                diagrams = diagram_detector.detect_diagrams(file_path)
                logger.info(f"Diagrams detected: {diagrams.get('has_diagrams', False)}")
            
            # Generate MCQs - now with more questions and better options
            mcqs = content_analyzer.generate_mcqs(content, subject, num_questions=5)
            logger.info(f"Generated {len(mcqs)} MCQs")
            
            # Store in Supabase
            storage_success = store_content(file_path, content, subject, content_type, mcqs, diagrams)
            
            processing_time = time.time() - start_time
            
            # Collect results
            result = {
                "file": os.path.basename(file_path),
                "subject": subject,
                "content_type": content_type,
                "content_length": len(content),
                "equations_found": len(equations),
                "diagrams_detected": diagrams.get('has_diagrams', False) if diagrams else False,
                "mcqs_generated": len(mcqs),
                "mcqs_preview": mcqs[:2],  # Show first 2 MCQs in summary
                "processing_time_seconds": round(processing_time, 2),
                "storage_success": storage_success,
                "timestamp": datetime.now().isoformat()
            }
            
            results.append(result)
            
            print(f"✓ Completed: {os.path.basename(file_path)}")
            print(f"  Subject: {subject}, MCQs: {len(mcqs)}, Time: {processing_time:.2f}s")
            
            # Show sample MCQ
            if mcqs:
                print(f"  Sample Question: {mcqs[0]['question']}")
            
        except Exception as e:
            logger.error(f"Error processing {file_path}: {e}")
            print(f"✗ Error processing {os.path.basename(file_path)}: {e}")
            continue
    
    # Save results and clean up
    if results:
        output_path = save_results(results)
        logger.info(f"Results saved to: {output_path}")
        print(f"\n✓ Processing complete! Results saved to: {output_path}")
        
        # Print detailed summary
        print("\n" + "="*50)
        print("PROCESSING SUMMARY")
        print("="*50)
        
        for result in results:
            print(f"\n📄 File: {result['file']}")
            print(f"   Subject: {result['subject']}")
            print(f"   Equations: {result['equations_found']}, Diagrams: {result['diagrams_detected']}")
            print(f"   MCQs: {result['mcqs_generated']}, Time: {result['processing_time_seconds']}s")
            
            # Show sample MCQs
            if result['mcqs_preview']:
                print(f"\n   Sample Questions:")
                for i, mcq in enumerate(result['mcqs_preview'], 1):
                    print(f"   {i}. {mcq['question']}")
                    print(f"      Options: {', '.join(map(str, mcq['options']))}")
                    print(f"      Answer: {mcq['correct_answer']}")
    
    else:
        logger.warning("No files were successfully processed")
        print("\nNo files were successfully processed. Please check the input files and try again.")
    
    clean_temp_directory()
    logger.info("Study Assistant Tool finished")

if __name__ == "__main__":
    main()