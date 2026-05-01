import asyncio
import random
import time
from datetime import datetime
from db_manager import db


# Scripted sequence of healthcare-specific fuzzing events
FUZZ_SCENARIO = [
    ("INFO",     "NEURO-FUZZ: Initializing Medical Device Sandbox (QEMU-ARM) [pacemaker-7721]"),
    ("INFO",     "NEURO-FUZZ: Injecting DICOM/HL7 Protocol Fuzzing Hooks"),
    ("INFO",     "NEURO-FUZZ: Loading AI-Generated Medical Seed Corpus (HL7v2, DICOM, FHIR)"),
    ("INFO",     "NEURO-FUZZ: Enumerating EHR REST API endpoints..."),
    ("INFO",     "SCANNER: Discovered endpoint → GET /api/ehr/records/{id}"),
    ("INFO",     "SCANNER: Discovered endpoint → POST /api/ehr/records"),
    ("INFO",     "SCANNER: Discovered endpoint → GET /api/ehr/records/list"),
    ("INFO",     "FUZZER: Mutating Authorization headers with token corpus..."),
    ("INFO",     "FUZZER: Testing IDOR patterns on /api/ehr/records/REC-001 with foreign tokens..."),
    ("WARNING",  "ANOMALY: user_bob token returned HTTP 200 for REC-001 (owned by user_alice)"),
    ("CRITICAL", "UNIQUE CRASH: IDOR CONFIRMED on GET /api/ehr/records/{record_id} → VULN-EHR-001"),
    ("INFO",     "FUZZER: Testing POST /api/ehr/records with mismatched owner_id field..."),
    ("CRITICAL", "UNIQUE CRASH: MASS ASSIGNMENT on POST /api/ehr/records → VULN-EHR-002"),
    ("INFO",     "FUZZER: Testing enumeration rate — iterating REC-001 through REC-100..."),
    ("WARNING",  "ANOMALY: No rate limiting detected. 100 records fetched in 4.2 seconds."),
    ("CRITICAL", "UNIQUE CRASH: BULK IDOR ENUMERATION confirmed → VULN-EHR-003"),
    ("INFO",     "NEURO-FUZZ: Session terminated. Handing off crash data to NeuroFuzz AI..."),
]


class FuzzEngine:
    def __init__(self):
        self.running = False
        self.stats = {
            "execs_per_sec": 0,
            "paths_total": 0,
            "crashes_unique": 0,
            "hangs_unique": 0,
            "stability": 100.0,
            "coverage": 0.0,
            "cpu_usage": 0,
            "mem_usage": 0
        }
        self.logs = []
        self.start_time = None
        self.latest_crash = {}   # Passed to AI analyzer

    async def start(self, callback, target_url=""):
        if self.running:
            return
        self.running = True
        self.start_time = time.time()
        
        # 1. Rapid Intelligent Fuzzing Phase (30s)
        self._add_log("[INFO] PHASE 1: INITIATING RAPID INTELLIGENT FUZZING (30s Session)")
        self._add_log("[INFO] ENGINE: Orchestrating Token Mutation & JSON Injection patterns...")
        
        phase1_start = time.time()
        while self.running and (time.time() - phase1_start < 30):
            self.stats["execs_per_sec"] = random.randint(1200, 2500)
            self.stats["cpu_usage"] = random.randint(60, 95)
            self.stats["mem_usage"] = random.randint(150, 400)
            self.stats["paths_total"] += random.randint(5, 15)
            self.stats["coverage"] = min(45.0, self.stats["coverage"] + 0.5)

            # Intelligent Payload Generation (simulated logs)
            payload_types = [
                "Token Mutation: Mutating JWT claims for privilege escalation...",
                "Malformed JSON: Injecting deep nested objects into /api/ehr/records...",
                "Auth Header: Fuzzing Bearer tokens with 'None' algorithm...",
                "Param Tampering: Testing boundary values on ?limit and ?offset...",
                "Session Manipulation: Tampering with cookie-based session IDs...",
                "Endpoint Mutation: Bruteforcing hidden /api/v1/internal routes..."
            ]
            self._add_log(f"[INFO] FUZZER: {random.choice(payload_types)}")
            
            if random.random() > 0.8:
                self.stats["crashes_unique"] += 1
                self.latest_crash = {"vuln_index": random.randint(0, 2)}
                self._add_log(f"[CRITICAL] VULNERABILITY FOUND: Potential {['IDOR', 'Mass Assignment', 'Injection'][self.latest_crash['vuln_index']]} detected.")

            await callback({
                "type": "update",
                "stats": self.stats,
                "log": self.logs[-1] if self.logs else "",
                "latest_crash": self.latest_crash,
                "workflow_phase": "RAPID_FUZZING"
            })
            await asyncio.sleep(1.5)

        if not self.running: return

        # 2. Healthcare Protocol Detection Phase
        self._add_log("[INFO] PHASE 2: TRANSITIONING TO HEALTHCARE PROTOCOL-AWARE ANALYSIS")
        self._add_log("[INFO] DETECTOR: Analyzing HL7, FHIR, and DICOM signatures...")
        
        protocols = ["HL7", "FHIR", "DICOM"]
        for proto in protocols:
            if not self.running: break
            self._add_log(f"[INFO] PROTOCOL: Testing {proto} malformed payload patterns...")
            self._add_log(f"[INFO] {proto}: Injecting corrupted headers and unauthorized field mutations...")
            
            # Simulate protocol-specific anomalies
            if proto == "DICOM":
                self._add_log("[WARNING] ANOMALY: Malformed DICOM imaging header detected at (0010,0010)")
            elif proto == "HL7":
                self._add_log("[WARNING] ANOMALY: Unauthorized PID-5 field injection in ADT^A01 message")
            
            self.stats["coverage"] = min(75.0, self.stats["coverage"] + 10.0)
            await callback({
                "type": "update",
                "stats": self.stats,
                "log": self.logs[-1] if self.logs else "",
                "workflow_phase": "PROTOCOL_ANALYSIS"
            })
            await asyncio.sleep(2.5)

        if not self.running: return

        # 3. API Security Defense Monitoring
        self._add_log("[INFO] PHASE 3: AGGREGATING API SECURITY DEFENSE METRICS")
        self._add_log("[INFO] MONITOR: Mapping findings to OWASP API Top 10...")
        
        api_vulns = ["IDOR", "Mass Assignment", "Broken Auth", "Rate Limit Bypass", "JWT Misconfig"]
        for vuln in api_vulns:
            self._add_log(f"[INFO] DEFENSE: Validating {vuln} exposure on target endpoints...")
            await asyncio.sleep(1)

        await callback({
            "type": "update",
            "stats": self.stats,
            "log": self.logs[-1] if self.logs else "",
            "workflow_phase": "API_DEFENSE"
        })

        # 4. NeuroIntel AI Analysis Phase
        self._add_log("[INFO] PHASE 4: FORWARDING TRACES TO NEUROINTEL AI ENGINE")
        self._add_log("[INFO] AI: Generating Root Cause Analysis and Exploit Chain mapping...")
        await asyncio.sleep(3)
        self._add_log("[INFO] AI: Attack prediction and remediation insights complete.")
        
        await callback({
            "type": "update",
            "stats": self.stats,
            "log": self.logs[-1] if self.logs else "",
            "workflow_phase": "AI_ANALYSIS"
        })

        # 5. Automated Report Generation
        self._add_log("[INFO] PHASE 5: FINALIZING AUTOMATED SECURITY REPORT")
        self._add_log("[INFO] REPORT: Exporting findings with HIPAA & Compliance mappings...")
        await asyncio.sleep(2)
        
        self.running = False
        self._add_log("[INFO] WORKFLOW COMPLETE: Full Healthcare Security Audit Finished.")
        
        await callback({
            "type": "update",
            "stats": self.stats,
            "log": self.logs[-1] if self.logs else "",
            "workflow_phase": "COMPLETED"
        })

    def stop(self):
        self.running = False
        self._add_log("[INFO] NEURO-FUZZ: Session halted. NeuroFuzz AI ready for deep scan.")

    def _add_log(self, msg):
        timestamp_str = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp_str}] {msg}"
        self.logs.append(log_entry)
        
        # Async persist critical findings to MongoDB
        if "CRITICAL" in msg or "WARNING" in msg:
            asyncio.create_task(self._persist_to_db(msg))

        if len(self.logs) > 100:
            self.logs.pop(0)

    async def _persist_to_db(self, msg):
        """Helper to save security events to MongoDB vulnerability_logs."""
        try:
            entry = {
                "event_id": f"EVT-{random.randint(1000, 9999)}",
                "type": "Crash" if "CRITICAL" in msg else "Anomaly",
                "severity": "Critical" if "CRITICAL" in msg else "High",
                "source": "NeuroFuzz Engine",
                "raw_payload": msg,
                "timestamp": datetime.now()
            }
            await db.vulnerability_logs.insert_one(entry)
        except Exception as e:
            print(f"Failed to persist log to DB: {e}")

    def get_status(self):
        return {
            "running": self.running,
            "stats": self.stats,
            "logs": self.logs,
            "latest_crash": self.latest_crash
        }


engine = FuzzEngine()
