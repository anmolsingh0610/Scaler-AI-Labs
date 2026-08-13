import os
import io
from pdf2docx import Converter
from docx import Document
from PIL import Image
from redact_logic import redact_text

# Conditionally import ImageRedactorEngine
try:
    from presidio_image_redactor import ImageRedactorEngine
except ImportError:
    ImageRedactorEngine = None

def process_pdf_to_docx_v3(input_pdf_path: str, output_docx_path: str):
    """
    Converts PDF to DOCX preserving layout, then redacts text AND images inside the DOCX.
    """
    temp_docx = "temp_conversion.docx"
    
    print("Converting PDF to DOCX while preserving layout...")
    # Convert PDF to DOCX
    cv = Converter(input_pdf_path)
    cv.convert(temp_docx, start=0, end=None)
    cv.close()
    
    print("Redacting text and images inside the DOCX...")
    # Open the converted DOCX
    doc = Document(temp_docx)
    
    # 1. Redact text in paragraphs
    for para in doc.paragraphs:
        if para.text.strip():
            try:
                redacted = redact_text(para.text)
                if redacted != para.text:
                    para.text = redacted
            except Exception as e:
                print(f"Error redacting paragraph: {e}")
                pass
                
    # 2. Redact text in tables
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
                            
    # 3. Redact images
    if ImageRedactorEngine:
        print("Initializing Image Redactor Engine...")
        engine = ImageRedactorEngine()
        
        for rel in doc.part.rels.values():
            if "image" in rel.target_ref:
                img_part = rel.target_part
                img_bytes = img_part.blob
                
                try:
                    pil_img = Image.open(io.BytesIO(img_bytes))
                    if pil_img.mode != 'RGB':
                        pil_img = pil_img.convert('RGB')
                    
                    # Redact the image using OCR
                    print(f"Redacting image {rel.target_ref}...")
                    redacted_img = engine.redact(pil_img)
                    
                    # Save back to bytes
                    out_bytes = io.BytesIO()
                    redacted_img.save(out_bytes, format='PNG')
                    img_part._blob = out_bytes.getvalue()
                except Exception as e:
                    print(f"Skipping or failed to redact image: {e}")
    else:
        print("presidio-image-redactor not installed. Skipping image redaction.")
                            
    doc.save(output_docx_path)
    print(f"Processed document saved to {output_docx_path}")
    
    # Clean up temp file
    if os.path.exists(temp_docx):
        os.remove(temp_docx)

if __name__ == "__main__":
    input_pdf = "Red_Herring_Prospectus.pdf"
    output_docx = "Redacted_Output.docx"
    
    if os.path.exists(input_pdf):
        process_pdf_to_docx_v3(input_pdf, output_docx)
    else:
        print(f"Input file {input_pdf} not found.")
