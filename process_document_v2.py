from pdf2docx import Converter
from docx import Document
from redact_logic import redact_text
import os
import shutil

def process_pdf_to_docx_v2(input_pdf_path: str, output_docx_path: str):
    """
    Converts PDF to DOCX preserving layout, then redacts text inside the DOCX.
    """
    temp_docx = "temp_conversion.docx"
    
    print("Converting PDF to DOCX while preserving layout...")
    # Convert PDF to DOCX
    cv = Converter(input_pdf_path)
    cv.convert(temp_docx, start=0, end=None)
    cv.close()
    
    print("Redacting text inside the DOCX...")
    # Open the converted DOCX
    doc = Document(temp_docx)
    
    # Redact paragraphs
    for para in doc.paragraphs:
        if para.text.strip():
            try:
                redacted = redact_text(para.text)
                if redacted != para.text:
                    # Keep styling by modifying runs if possible, or just replace paragraph text
                    # For simplicity, replacing paragraph text (might lose some inline styling but keeps paragraph level styling)
                    # A better way is to redact runs, but PII might span across runs.
                    # We'll just replace the text for the whole paragraph.
                    para.text = redacted
            except Exception as e:
                print(f"Error redacting paragraph: {e}")
                pass
                
    # Redact tables
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for para in cell.paragraphs:
                    if para.text.strip():
                        try:
                            redacted = redact_text(para.text)
                            if redacted != para.text:
                                para.text = redacted
                        except Exception:
                            pass
                            
    doc.save(output_docx_path)
    print(f"Processed document saved to {output_docx_path}")
    
    # Clean up temp file
    if os.path.exists(temp_docx):
        os.remove(temp_docx)

if __name__ == "__main__":
    input_pdf = "Red_Herring_Prospectus.pdf"
    output_docx = "Redacted_Output.docx"
    
    if os.path.exists(input_pdf):
        process_pdf_to_docx_v2(input_pdf, output_docx)
    else:
        print(f"Input file {input_pdf} not found.")
