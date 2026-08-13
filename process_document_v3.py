import os
import io
from pdf2docx import Converter
from docx import Document
from PIL import Image, ImageDraw, ImageFont
from redact_logic import analyzer, operators, redact_text

try:
    from presidio_image_redactor import ImageAnalyzerEngine
except ImportError:
    ImageAnalyzerEngine = None

def process_pdf_to_docx_v3(input_pdf_path: str, output_docx_path: str):
    """
    Converts PDF to DOCX preserving layout, then redacts text AND images inside the DOCX.
    For images, it uses OCR to find PII and draws fake data over the bounding boxes.
    """
    temp_docx = "temp_conversion.docx"
    
    print("Converting PDF to DOCX while preserving layout...")
    cv = Converter(input_pdf_path)
    cv.convert(temp_docx, start=0, end=None)
    cv.close()
    
    print("Redacting text and images inside the DOCX...")
    doc = Document(temp_docx)
    
    # 1. Redact text in paragraphs
    for para in doc.paragraphs:
        if para.text.strip():
            try:
                redacted = redact_text(para.text)
                if redacted != para.text:
                    para.text = redacted
            except Exception as e:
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
                            
    # 3. Redact images with custom fake text drawing
    if ImageAnalyzerEngine:
        print("Initializing Custom Image Analyzer Engine...")
        engine = ImageAnalyzerEngine(analyzer_engine=analyzer)
        
        # Load a default font or just rely on default PIL font
        try:
            # Try to load a generic truetype font if available, fallback to default
            # PIL default font doesn't scale well, but it works
            font = ImageFont.load_default()
        except:
            font = None

        for rel in doc.part.rels.values():
            if "image" in rel.target_ref:
                img_part = rel.target_part
                img_bytes = img_part.blob
                
                try:
                    pil_img = Image.open(io.BytesIO(img_bytes))
                    if pil_img.mode != 'RGB':
                        pil_img = pil_img.convert('RGB')
                    
                    print(f"Analyzing image {rel.target_ref} for PII...")
                    results = engine.analyze(pil_img)
                    
                    if results:
                        d = ImageDraw.Draw(pil_img)
                        for r in results:
                            # generate fake text
                            fake_text = ""
                            if r.entity_type in operators:
                                # Use coordinates as a unique seed for hashing
                                unique_str = f"{r.entity_type}_{r.left}_{r.top}"
                                fake_text = operators[r.entity_type].custom_value["lambda"](unique_str)
                            else:
                                fake_text = f"<{r.entity_type}>"
                                
                            # Draw a black box over the PII
                            d.rectangle([r.left, r.top, r.left+r.width, r.top+r.height], fill=(0, 0, 0))
                            
                            # Draw the fake text in white
                            if font:
                                d.text((r.left, r.top), fake_text, fill=(255, 255, 255), font=font)
                            else:
                                d.text((r.left, r.top), fake_text, fill=(255, 255, 255))
                                
                        # Save modified image back to bytes
                        out_bytes = io.BytesIO()
                        pil_img.save(out_bytes, format='PNG')
                        img_part._blob = out_bytes.getvalue()
                        print(f"Redacted {len(results)} items in {rel.target_ref}")
                except Exception as e:
                    print(f"Skipping or failed to redact image: {e}")
    else:
        print("presidio-image-redactor not installed. Skipping image redaction.")
                            
    doc.save(output_docx_path)
    print(f"Processed document saved to {output_docx_path}")
    
    if os.path.exists(temp_docx):
        os.remove(temp_docx)

if __name__ == "__main__":
    input_pdf = "Red_Herring_Prospectus.pdf"
    output_docx = "Redacted_Output.docx"
    
    if os.path.exists(input_pdf):
        process_pdf_to_docx_v3(input_pdf, output_docx)
    else:
        print(f"Input file {input_pdf} not found.")
