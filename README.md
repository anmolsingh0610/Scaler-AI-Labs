# PII Redaction Tool

This repository contains a robust PII Redaction Tool that automatically detects and redacts Personally Identifiable Information (PII) from text and PDF documents, replacing them with realistic fake data.

## Features

- Detects multiple forms of PII: Names, Email Addresses, Phone Numbers, Company Names, Physical Addresses, SSNs, Credit Cards, Dates of Birth, IP Addresses, and Aadhar Numbers.
- Uses Microsoft's **Presidio** (Analyzer and Anonymizer) under the hood.
- Leverages **spaCy**'s NLP models for advanced Named Entity Recognition (NER) (e.g. PERSON, ORG, GPE/LOCATION).
- Uses **Faker** to swap real PII with plausible fake data, maintaining document readability.
- **Streamlit** Web Interface for easy uploading and processing of documents.

## Approach & Tradeoffs

**Approach**:
We opted for a hybrid approach using `presidio-analyzer` (which wraps `spaCy` for NER) and custom Regex patterns.
1. **NER Model (spaCy)**: Used for unstructured PII like Names (PERSON), Companies (ORG), and Addresses (LOCATION/GPE).
2. **Regex Patterns**: Used for structured PII such as Emails, Phone Numbers, IPs, SSNs, and custom types like Aadhar numbers and Dates of Birth.
3. **Anonymizer**: Uses the `Faker` library to generate fake alternatives for each entity type, ensuring the redacted document reads naturally.

**Tradeoffs & False Positives/Negatives**:
- **High Recall vs Precision**: Presidio's NER models err on the side of caution. As a result, it may occasionally redact generic nouns that are capitalized (False Positives). However, it avoids redacting standard non-sensitive numbers (like ticket/order numbers) because we rely on specific regex patterns for IDs rather than blanketing all numbers.
- **Addresses**: Address detection in unstructured text can sometimes miss partial addresses (False Negatives), though full physical addresses are generally caught well.

## Setup and Installation

1. Clone the repository.
2. Install the requirements:
   ```bash
   pip install -r requirements.txt
   ```
3. Download the spaCy model:
   ```bash
   python -m spacy download en_core_web_lg
   ```

## Usage

### Run via Command Line

To process a document via the command line:
```bash
python process_document.py
```
This will read `Red_Herring_Prospectus.pdf` and output `Redacted_Output.docx`.

### Run via Web Interface

To run the Streamlit app:
```bash
streamlit run app.py
```
This will open a web interface where you can upload any PDF and download the redacted DOCX.

## Deployment

The application can be easily deployed to [Streamlit Community Cloud](https://streamlit.io/cloud) or [Render](https://render.com). Simply link this GitHub repository and specify `app.py` as the entry point. 
Ensure you include `python -m spacy download en_core_web_lg` in your build script or use a custom build command.
