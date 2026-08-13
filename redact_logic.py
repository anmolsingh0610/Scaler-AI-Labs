import os
from presidio_analyzer import AnalyzerEngine, PatternRecognizer, Pattern
from presidio_anonymizer import AnonymizerEngine
from presidio_anonymizer.entities import OperatorConfig
from faker import Faker
import spacy

# Initialize faker
fake = Faker()

# Define fake generators for different entity types
def fake_name(_):
    return "John Doe"

def fake_email(_):
    return "john.doe@example.com"

def fake_phone(_):
    return "+91 1234567645"

def fake_address(_):
    return "123 Main St, Anytown, AN 12345"

def fake_company(_):
    return "Acme Corp"

def fake_ssn(_):
    return "000-00-0000"

def fake_credit_card(_):
    return "0000-0000-0000-0000"

def fake_dob(_):
    return "01/01/1900"

def fake_ip(_):
    return "192.168.1.1"

def fake_aadhar(_):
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
analyzer.registry.add_recognizer(aadhar_recognizer)
analyzer.registry.add_recognizer(dob_recognizer)

# Configuration for Faker operators
operators = {
    "PERSON": OperatorConfig("custom", {"lambda": fake_name}),
    "EMAIL_ADDRESS": OperatorConfig("custom", {"lambda": fake_email}),
    "PHONE_NUMBER": OperatorConfig("custom", {"lambda": fake_phone}),
    "ORG": OperatorConfig("custom", {"lambda": fake_company}),
    "LOCATION": OperatorConfig("custom", {"lambda": fake_address}),
    "US_SSN": OperatorConfig("custom", {"lambda": fake_ssn}),
    "IN_AADHAR": OperatorConfig("custom", {"lambda": fake_aadhar}),
    "CREDIT_CARD": OperatorConfig("custom", {"lambda": fake_credit_card}),
    "DATE_OF_BIRTH": OperatorConfig("custom", {"lambda": fake_dob}),
    "DATE_TIME": OperatorConfig("custom", {"lambda": fake_dob}),
    "IP_ADDRESS": OperatorConfig("custom", {"lambda": fake_ip}),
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
