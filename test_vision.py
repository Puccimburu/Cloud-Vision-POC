import os
from pathlib import Path
from google.cloud import vision

# --- SETUP ---
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "credentials.json"
MIME_TYPE = "application/pdf"

def ocr_pdf_with_vision_paginated(file_path: str, mime_type: str):
    """
    Performs OCR on a local PDF file and handles the output page by page.
    """
    print(f"=========================================")
    print(f"--- Processing File: {file_path} ---")
    print(f"=========================================")
    
    try:
        client = vision.ImageAnnotatorClient()

        with open(file_path, "rb") as f:
            content = f.read()

        input_config = vision.InputConfig(content=content, mime_type=mime_type)
        features = [vision.Feature(type_=vision.Feature.Type.DOCUMENT_TEXT_DETECTION)]
        request = vision.AnnotateFileRequest(input_config=input_config, features=features)
        response = client.batch_annotate_files(requests=[request])

        # Get the response for the first (and only) file in the batch
        file_response = response.responses[0]
        
        # ** THIS IS THE NEW LOGIC **
        # The AnnotateFileResponse contains a list of AnnotateImageResponse objects,
        # one for each page in the PDF.
        for i, image_response in enumerate(file_response.responses):
            page_number = i + 1
            page_text = image_response.full_text_annotation.text
            
            print(f"\n\n---------- Page {page_number} ----------\n")
            print(page_text)
            
            # --- Save the page's text to a separate file ---
            # Create a filename based on the original PDF's name
            output_filename = f"{Path(file_path).stem}-page-{page_number}.txt"
            
            with open(output_filename, "w", encoding="utf-8") as text_file:
                text_file.write(page_text)
                
            print(f"\n   [✅ Saved text for Page {page_number} to {output_filename}]")

        print(f"\n--- Finished processing all pages for {file_path} ---\n")

    except Exception as e:
        print(f"\n❌ ERROR processing {file_path}.")
        print(f"   Details: {e}\n")

def process_all_pdfs_in_folder():
    """
    Finds all PDF files in the current directory and processes them.
    """
    current_directory = Path('.')
    pdf_files = list(current_directory.glob("*.pdf"))

    if not pdf_files:
        print("No PDF files found in the current folder.")
        return

    print(f"Found {len(pdf_files)} PDF(s) to process.\n")
    
    for pdf_path in pdf_files:
        ocr_pdf_with_vision_paginated(str(pdf_path), MIME_TYPE)

    print("\n\n##################################")
    print("All PDF files have been processed.")
    print("##################################")


if __name__ == "__main__":
    process_all_pdfs_in_folder()