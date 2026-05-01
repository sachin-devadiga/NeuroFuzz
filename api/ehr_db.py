from typing import Dict, Optional, List
from pydantic import BaseModel
from datetime import datetime


class MedicalRecord(BaseModel):
    id: str
    owner_id: str
    patient_name: str
    date_of_birth: str
    ssn_last4: str
    blood_type: str
    diagnosis: str
    icd10_code: str
    treatment_plan: str
    prescriptions: List[str]
    allergies: List[str]
    last_visit: str
    attending_physician: str
    billing_amount: float
    insurance_provider: str


# --- Vulnerability Registry ---
# Each entry represents a known/testable security flaw in the mock system
VULNERABILITIES = [
    {
        "id": "VULN-EHR-001",
        "target": "GET /api/ehr/records/{record_id}",
        "type": "IDOR (Insecure Direct Object Reference)",
        "cwe": "CWE-639",
        "severity": "High",
        "exploitability": "High",
        "description": "The EHR records endpoint does not enforce ownership before returning data. Any authenticated user can access another patient's full medical record by guessing/iterating record IDs.",
        "root_cause": "Authorization check missing: record.owner_id is not validated against the requesting user's token before serving the response.",
        "compliance_impact": "HIPAA §164.312(a)(1) – Access Control Violation | GDPR Art. 5(1)(f) – Integrity & Confidentiality Breach",
        "patient_safety": "HIGH – Exposes PII, diagnoses, prescriptions and financial data of all patients.",
        "exploitation_payload": 'curl.exe -H "Authorization: Bearer user_bob" http://localhost:8000/api/ehr/records/REC-001',
        "exploitation_explanation": "user_bob is authenticated but is requesting REC-001 which belongs to user_alice. Without the IDOR check, the server leaks Alice's full record to Bob.",
        "remediation": "Enforce: if record.owner_id != requesting_user_id → return HTTP 403 Forbidden.",
    },
    {
        "id": "VULN-EHR-002",
        "target": "POST /api/ehr/records",
        "type": "Missing Input Validation / Mass Assignment",
        "cwe": "CWE-915",
        "severity": "Critical",
        "exploitability": "High",
        "description": "The POST endpoint accepts arbitrary JSON and creates records without validating that the owner_id matches the authenticated user, allowing impersonation.",
        "root_cause": "Model binding does not strip the owner_id field; attacker can set owner_id to any patient and forge a medical record.",
        "compliance_impact": "FDA 21 CFR Part 11 – Data Integrity Violation | HIPAA ePHI Integrity Risk",
        "patient_safety": "CRITICAL – Forged records could cause misdiagnosis or incorrect medication.",
        "exploitation_payload": """curl.exe -X POST http://localhost:8000/api/ehr/records \\
  -H "Authorization: Bearer user_attacker" \\
  -H "Content-Type: application/json" \\
  -d '{"id":"REC-999","owner_id":"user_alice","patient_name":"Alice Smith","date_of_birth":"1985-03-22","ssn_last4":"4821","blood_type":"A+","diagnosis":"FORGED: Severe Allergy to Penicillin","icd10_code":"T36.0X5A","treatment_plan":"Do NOT administer Penicillin","prescriptions":["None"],"allergies":["Penicillin"],"last_visit":"2026-05-01","attending_physician":"Dr. Attacker","billing_amount":0.0,"insurance_provider":"None"}'""",
        "exploitation_explanation": "Attacker sets owner_id to user_alice and creates a forged record under her account. Medical staff querying her records see the tampered data.",
        "remediation": "Override owner_id server-side from the authenticated token. Never trust client-supplied ownership fields.",
    },
    {
        "id": "VULN-EHR-003",
        "target": "GET /api/ehr/records/{record_id}",
        "type": "Bulk IDOR / Scripted Enumeration",
        "cwe": "CWE-284",
        "severity": "Critical",
        "exploitability": "High",
        "description": "The API has no rate limiting or enumeration protection. An attacker can iterate through sequential record IDs (REC-001 to REC-999) to dump all patient records.",
        "root_cause": "No rate limiting, no CAPTCHA, and predictable sequential record IDs make bulk scraping trivial.",
        "compliance_impact": "HIPAA Breach Notification Rule | Mass PHI Exposure",
        "patient_safety": "CRITICAL – Full database of patient PHI can be exfiltrated in under 60 seconds.",
        "exploitation_payload": """for /L %i in (1,1,100) do curl.exe -H "Authorization: Bearer user_bob" http://localhost:8000/api/ehr/records/REC-00%i""",
        "exploitation_explanation": "A simple for-loop iterates all sequential IDs. No rate limiting means 100+ records can be scraped in seconds.",
        "remediation": "1) Implement rate limiting (e.g. 10 req/min per token). 2) Use UUIDs instead of sequential IDs. 3) Add anomaly detection for bulk access patterns.",
    },
]

import os
from dotenv import load_dotenv
from pymongo import MongoClient

# Load environment variables
load_dotenv()

# --- MongoDB Initialization ---
MONGO_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017/neurofuzzz")
mongo_client = MongoClient(MONGO_URI)
mongo_db = mongo_client.get_database()
records_collection = mongo_db.get_collection("ehr_records")

import random as _rnd
from datetime import datetime as _dt, timedelta as _timedelta

def init_db():
    # Only seed if database is completely empty
    if records_collection.count_documents({}) > 0:
        return

    first_names = ["Alice", "Bob", "Carol", "David", "Emma", "Frank", "Grace", "Hana", "Isaac", "Julia", "Kevin", "Luna", "Michael", "Nina", "Oliver", "Paula", "Quinn", "Rachel", "Sam", "Tina"]
    last_names = ["Smith", "Jones", "Patel", "Chen", "Brown", "Garcia", "Kim", "Nguyen", "Lee", "Wong", "Davis", "Miller", "Wilson", "Moore", "Taylor", "Anderson", "Thomas", "Jackson", "White", "Harris"]
    diagnoses = [
        ("Essential Hypertension", "I10", ["Lisinopril 10mg", "Aspirin 81mg"]),
        ("Type 2 Diabetes Mellitus", "E11.9", ["Metformin 500mg", "Glipizide 5mg"]),
        ("Generalized Anxiety Disorder", "F41.1", ["Sertraline 50mg"]),
        ("COPD", "J44.1", ["Tiotropium inhaler", "Albuterol"]),
        ("Iron Deficiency Anemia", "D50.9", ["Ferrous Sulfate 325mg", "Vitamin C"]),
        ("Asthma", "J45.909", ["Budesonide", "Albuterol rescue inhaler"]),
        ("Hyperlipidemia", "E78.5", ["Atorvastatin 40mg"]),
        ("Hypothyroidism", "E03.9", ["Levothyroxine 50mcg"]),
        ("Osteoarthritis", "M19.9", ["Ibuprofen 400mg", "Physical Therapy"]),
        ("Migraine", "G43.909", ["Sumatriptan 50mg"])
    ]
    blood_types = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
    allergies_list = ["Penicillin", "Sulfa drugs", "Latex", "Peanuts", "Aspirin", "None known", "Codeine"]
    insurances = ["BlueCross BlueShield", "Aetna Health", "United Healthcare", "Medicare", "Cigna", "Humana", "Kaiser Permanente"]
    physicians = ["Dr. Sarah Chen, MD", "Dr. James Patel, MD", "Dr. Emily Rodriguez, PsyD", "Dr. Michael Wong, MD", "Dr. Robert Smith, DO"]

    docs_to_insert = []
    for i in range(1, 501):
        record_id = f"REC-{i:03d}"
        owner_id = f"user_{first_names[i % len(first_names)].lower()}_{i}"
        name = f"{first_names[i % len(first_names)]} {last_names[(i * 3) % len(last_names)]}"
        
        dob = (_dt(1950, 1, 1) + _timedelta(days=_rnd.randint(0, 25000))).strftime("%Y-%m-%d")
        ssn = f"{_rnd.randint(1000, 9999)}"
        blood = _rnd.choice(blood_types)
        
        diag, icd, meds = _rnd.choice(diagnoses)
        allergies = _rnd.sample(allergies_list, k=_rnd.randint(1, 2))
        
        last_visit = (_dt.now() - _timedelta(days=_rnd.randint(1, 365))).strftime("%Y-%m-%d")
        physician = _rnd.choice(physicians)
        billing = round(_rnd.uniform(100.0, 5000.0), 2)
        insurance = _rnd.choice(insurances)

        record = MedicalRecord(
            id=record_id, owner_id=owner_id, patient_name=name, date_of_birth=dob,
            ssn_last4=ssn, blood_type=blood, diagnosis=diag, icd10_code=icd,
            treatment_plan=f"Standard protocol for {diag}.", prescriptions=meds,
            allergies=allergies, last_visit=last_visit, attending_physician=physician,
            billing_amount=billing, insurance_provider=insurance
        )
        docs_to_insert.append(record.dict())
    
    if docs_to_insert:
        records_collection.insert_many(docs_to_insert)

init_db()


def get_record(record_id: str) -> Optional[MedicalRecord]:
    doc = records_collection.find_one({"id": record_id})
    if doc:
        return MedicalRecord(**doc)
    return None

def create_record(record: MedicalRecord) -> MedicalRecord:
    records_collection.update_one({"id": record.id}, {"$set": record.dict()}, upsert=True)
    return record

def list_records(owner_id: str) -> List[MedicalRecord]:
    docs = records_collection.find({"owner_id": owner_id})
    return [MedicalRecord(**doc) for doc in docs]


def get_all_vulnerabilities():
    return VULNERABILITIES


def get_vulnerability_by_index(index: int):
    return VULNERABILITIES[index % len(VULNERABILITIES)]


import io
import pandas as pd
import PyPDF2
import docx

def process_uploaded_database(file_content: bytes, filename: str) -> int:
    """Parses various file formats and populates the in-memory EHR database."""
    global db
    parsed_count = 0
    new_records = []
    
    try:
        if filename.endswith(".csv"):
            df = pd.read_csv(io.BytesIO(file_content))
            new_records = df.to_dict('records')
        elif filename.endswith((".xls", ".xlsx")):
            df = pd.read_excel(io.BytesIO(file_content))
            new_records = df.to_dict('records')
        elif filename.endswith(".pdf"):
            reader = PyPDF2.PdfReader(io.BytesIO(file_content))
            text = " ".join([page.extract_text() for page in reader.pages if page.extract_text()])
            # For unstructured text like PDF, generate records based on word count chunks
            words = text.split()
            for i in range(0, len(words), 50):
                new_records.append({"patient_name": " ".join(words[i:i+2]), "diagnosis": "Extracted from PDF"})
        elif filename.endswith(".docx"):
            doc = docx.Document(io.BytesIO(file_content))
            text = " ".join([p.text for p in doc.paragraphs if p.text])
            words = text.split()
            for i in range(0, len(words), 50):
                new_records.append({"patient_name": " ".join(words[i:i+2]), "diagnosis": "Extracted from DOCX"})
        else:
            # Fallback text parsing
            text = file_content.decode('utf-8', errors='ignore')
            for line in text.splitlines()[:50]:
                if line.strip():
                    new_records.append({"patient_name": line[:20], "diagnosis": "Extracted from Text"})
                    
        # Generate robust MedicalRecord objects from extracted data
        start_id = records_collection.count_documents({}) + 1
        docs_to_insert = []
        for i, item in enumerate(new_records):
            if not item: continue
            rec_id = f"UPLOAD-{start_id + i:04d}"
            name = str(item.get("patient_name") or item.get("Name") or item.get("Patient") or f"Patient_{rec_id}")
            diag = str(item.get("diagnosis") or item.get("Diagnosis") or item.get("Condition") or "Unknown Uploaded Condition")
            
            record = MedicalRecord(
                id=rec_id,
                owner_id=f"user_{name.replace(' ', '').lower()}",
                patient_name=name,
                date_of_birth="1980-01-01",
                ssn_last4=f"{_rnd.randint(1000, 9999)}",
                blood_type=_rnd.choice(["A+", "O+", "B+", "AB-"]),
                diagnosis=diag,
                icd10_code="U07.1",
                treatment_plan="Custom treatment based on uploaded data.",
                prescriptions=["Medication A"],
                allergies=["None"],
                last_visit=_dt.now().strftime("%Y-%m-%d"),
                attending_physician="Dr. Upload Specialist",
                billing_amount=0.0,
                insurance_provider="Unknown"
            )
            docs_to_insert.append(record.dict())
            parsed_count += 1
            if parsed_count > 1000: break # Cap uploads to 1000 records for memory safety
            
        if docs_to_insert:
            records_collection.insert_many(docs_to_insert)
            
    except Exception as e:
        print(f"Error parsing database upload: {e}")
        
    return parsed_count
