import os
from pathlib import Path
from google.cloud import vision

# --- SETUP ---
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "credentials.json"
MIME_TYPE = "application/pdf"

def ocr_pdf_with_vision(file_path: str, mime_type: str):
    """
    Performs OCR on a local PDF file using the Cloud Vision API.
    """
    print(f"--- Processing File: {file_path} ---")
    
    try:
        client = vision.ImageAnnotatorClient()

        with open(file_path, "rb") as f:
            content = f.read()

        input_config = vision.InputConfig(content=content, mime_type=mime_type)
        
        features = [vision.Feature(type_=vision.Feature.Type.DOCUMENT_TEXT_DETECTION)]

        request = vision.AnnotateFileRequest(
            input_config=input_config,
            features=features,
        )

        response = client.batch_annotate_files(requests=[request])

        # ** THE FIX IS HERE **
        # For each file, the API returns a list of responses, one for each page.
        # We need to loop through them and join the text.
        
        # Get the response for the first (and only) file in the batch
        file_response = response.responses[0]
        
        all_pages_text = []
        # The AnnotateFileResponse contains a list of AnnotateImageResponse objects
        for image_response in file_response.responses:
            all_pages_text.append(image_response.full_text_annotation.text)

        # Join the text from all pages with a newline character in between
        full_document_text = "\n".join(all_pages_text)

        print("\n>>> OCR Result:\n")
        print(full_document_text)
        print(f"\n✅ SUCCESS: Finished processing {file_path}.\n")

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
        ocr_pdf_with_vision(str(pdf_path), MIME_TYPE)

    print("==============================")
    print("All PDF files have been processed.")
    print("==============================")


if __name__ == "__main__":
    process_all_pdfs_in_folder()