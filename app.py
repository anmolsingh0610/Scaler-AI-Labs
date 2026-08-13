import streamlit as st
import tempfile
import os
import time
from process_document_v3 import process_pdf_to_docx_v3

st.title("PII Redaction Tool")

st.markdown("""
This tool automatically redacts Personally Identifiable Information (PII) from your documents and replaces them with fake alternatives.
Supported PII types: Names, Email Addresses, Phone Numbers, Company Names, Physical Addresses, SSNs, Credit Cards, Dates of Birth, IP Addresses, and Aadhar Numbers.
""")

uploaded_file = st.file_uploader("Upload a PDF document to redact", type=["pdf"])

if uploaded_file is not None:
    st.info("Document uploaded successfully. Click 'Redact' to begin processing.")
    
    if st.button("Redact"):
        with st.spinner("Processing document... This may take a few minutes depending on the length of the document."):
            # Create a temporary directory
            with tempfile.TemporaryDirectory() as temp_dir:
                input_path = os.path.join(temp_dir, "input.pdf")
                output_path = os.path.join(temp_dir, "redacted_output.docx")
                
                # Save uploaded file
                with open(input_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())
                
                # Process the file
                try:
                    process_pdf_to_docx_v3(input_path, output_path)
                    
                    st.success("Redaction complete!")
                    
                    # Provide download link
                    with open(output_path, "rb") as f:
                        st.download_button(
                            label="Download Redacted DOCX",
                            data=f,
                            file_name="redacted_output.docx",
                            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                        )
                except Exception as e:
                    st.error(f"An error occurred during processing: {str(e)}")
