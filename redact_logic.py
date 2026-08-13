import os
import json
import hashlib
import pandas as pd
from presidio_analyzer import AnalyzerEngine, PatternRecognizer, Pattern
from presidio_anonymizer import AnonymizerEngine
from presidio_anonymizer.entities import OperatorConfig

# Load the identities
try:
    with open('identities.json', 'r') as f:
        identities = json.load(f)
except FileNotFoundError:
    identities = [{"name": "John Doe", "email": "john.doe@example.com", "dob": "01/01/1980"}]

def get_identity(text):
    text_str = str(text) if text else "unknown"
    hash_val = int(hashlib.md5(text_str.encode('utf-8')).hexdigest(), 16)
    idx = hash_val % len(identities)
    return identities[idx]

# Define fake generators for different entity types
def fake_name(x):
    return get_identity(x)["name"]

def fake_email(x):
    return get_identity(x)["email"]

def fake_phone(x):
    return "+91 1234567645"

def fake_address(x):
    return "123 Main St, Anytown, AN 12345"

def fake_company(x):
    return "Acme Corp"

def fake_ssn(x):
    return "000-00-0000"

def fake_credit_card(x):
    return "0000-0000-0000-0000"

def fake_dob(x):
    return get_identity(x)["dob"]

def fake_ip(x):
    return "192.168.1.1"

def fake_aadhar(x):
    return "1234 5678 9012"

# Initialize Analyzer and Anonymizer
try:
    analyzer = AnalyzerEngine()
except Exception:
    # If model is not loaded, we will handle it outside
    pass
anonymizer = AnonymizerEngine()

# Custom Recognizers
aadhar_pattern = Pattern(name="aadhar_pattern", regex=r"\b\d{4}\s\d{4}\s\d{4}\b", score=0.85)
aadhar_recognizer = PatternRecognizer(supported_entity="IN_AADHAR", patterns=[aadhar_pattern])
analyzer.registry.add_recognizer(aadhar_recognizer)

dob_pattern = Pattern(name="dob_pattern", regex=r"\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b", score=0.8)
dob_recognizer = PatternRecognizer(supported_entity="DATE_OF_BIRTH", patterns=[dob_pattern])
analyzer.registry.add_recognizer(dob_recognizer)

# Add CSV names deny list recognizer
try:
    if os.path.exists('indian_names.csv'):
        df = pd.read_csv('indian_names.csv', usecols=['name'], on_bad_lines='skip')
        names = df['name'].dropna().astype(str).str.strip().tolist()
        # Filter very short names and keep only alphabetic to avoid false positives on short words
        names = list(set([n for n in names if len(n) > 2 and n.replace(' ', '').isalpha()]))
        if names:
            csv_recognizer = PatternRecognizer(supported_entity="PERSON", deny_list=names)
            analyzer.registry.add_recognizer(csv_recognizer)
            print(f"Loaded {len(names)} Indian names into Presidio Analyzer.")
except Exception as e:
    print(f"Failed to load indian_names.csv: {e}")

# Configuration for Faker operators
operators = {
    "PERSON": OperatorConfig("custom", {"lambda": lambda x: fake_name(x)}),
    "EMAIL_ADDRESS": OperatorConfig("custom", {"lambda": lambda x: fake_email(x)}),
    "PHONE_NUMBER": OperatorConfig("custom", {"lambda": lambda x: fake_phone(x)}),
    "ORG": OperatorConfig("custom", {"lambda": lambda x: fake_company(x)}),
    "LOCATION": OperatorConfig("custom", {"lambda": lambda x: fake_address(x)}),
    "US_SSN": OperatorConfig("custom", {"lambda": lambda x: fake_ssn(x)}),
    "IN_AADHAR": OperatorConfig("custom", {"lambda": lambda x: fake_aadhar(x)}),
    "CREDIT_CARD": OperatorConfig("custom", {"lambda": lambda x: fake_credit_card(x)}),
    "DATE_OF_BIRTH": OperatorConfig("custom", {"lambda": lambda x: fake_dob(x)}),
    "DATE_TIME": OperatorConfig("custom", {"lambda": lambda x: fake_dob(x)}),
    "IP_ADDRESS": OperatorConfig("custom", {"lambda": lambda x: fake_ip(x)}),
}

def redact_text(text: str) -> str:
    """
    Redacts PII from the given text.
    """
    if not text.strip():
        return text
    
    # Run analyzer
    results = analyzer.analyze(text=text, entities=[
        "PERSON", "EMAIL_ADDRESS", "PHONE_NUMBER", "ORG", "LOCATION", 
        "US_SSN", "IN_AADHAR", "CREDIT_CARD", "DATE_OF_BIRTH", "DATE_TIME", "IP_ADDRESS"
    ], language='en')
    
    # Run anonymizer
    anonymized_result = anonymizer.anonymize(
        text=text,
        analyzer_results=results,
        operators=operators
    )
    
    return anonymized_result.text
