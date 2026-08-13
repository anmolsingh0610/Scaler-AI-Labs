import fitz  # PyMuPDF
from docx import Document
from redact_logic import redact_text
import os

def process_pdf_to_docx(input_pdf_path: str, output_docx_path: str):
    """
    Reads a PDF, extracts text page by page, redacts PII, and saves as a DOCX.
    """
    doc = fitz.open(input_pdf_path)
    output_doc = Document()
    
    for page_num in range(len(doc)):
        page = doc.load_page(page_num)
        text = page.get_text("text")
        
        # Redact the text
        redacted_text = redact_text(text)
        
        # Add to DOCX
        output_doc.add_paragraph(f"--- Page {page_num + 1} ---")
        for line in redacted_text.split('\n'):
            if line.strip():
                output_doc.add_paragraph(line)
                
        # Add a page break if it's not the last page
        if page_num < len(doc) - 1:
            output_doc.add_page_break()
            
    output_doc.save(output_docx_path)
    print(f"Processed document saved to {output_docx_path}")

if __name__ == "__main__":
    input_pdf = "Red_Herring_Prospectus.pdf"
    output_docx = "Redacted_Output.docx"
    
    if os.path.exists(input_pdf):
        print(f"Processing {input_pdf}...")
        process_pdf_to_docx(input_pdf, output_docx)
    else:
        print(f"Input file {input_pdf} not found.")
