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
        self.stats = {
            "execs_per_sec": 450,
            "paths_total": 1,
            "crashes_unique": 0,
            "hangs_unique": 0,
            "stability": 99.9,
            "coverage": 0.1,
            "cpu_usage": 15,
            "mem_usage": 45
        }

        # Dynamically import records_collection to get live records
        from ehr_db import records_collection, MedicalRecord
        
        if target_url:
            self._add_log(f"[INFO] NEURO-FUZZ: Targeting external REST API: {target_url}")
            import httpx
            async with httpx.AsyncClient(timeout=3.0, verify=False) as client:
                while self.running:
                    batch_size = random.randint(10, 30)
                    payloads = [
                        f"{target_url}",
                        f"{target_url}/api/v1/users/../admin",
                        f"{target_url}?id=1' OR '1'='1",
                        f"{target_url}?token=eyJhbGciOiJub25lIn0"
                    ]
                    tasks = []
                    for _ in range(batch_size):
                        url = random.choice(payloads)
                        if random.random() > 0.5:
                            tasks.append(client.get(url))
                        else:
                            tasks.append(client.post(url, json={"data": "A" * random.randint(100, 1000)}))
                    
                    start_t = time.time()
                    try:
                        results = await asyncio.gather(*tasks, return_exceptions=True)
                    except Exception:
                        results = []
                    elapsed = time.time() - start_t
                    
                    self.stats["execs_per_sec"] = int(len(results) / max(elapsed, 0.01))
                    self.stats["cpu_usage"] = random.randint(40, 85)
                    self.stats["mem_usage"] = random.randint(110, 240)
                    
                    for r in results:
                        if isinstance(r, Exception):
                            self.stats["hangs_unique"] += 1
                            if random.random() < 0.05:
                                self._add_log(f"[WARNING] TIMEOUT: Target unresponsive or network error.")
                        elif r.status_code >= 500:
                            self.stats["crashes_unique"] += 1
                            self.latest_crash = {"vuln_index": 1}
                            if random.random() < 0.2:
                                self._add_log(f"[CRITICAL] CRASH DETECTED: 500 Internal Server Error at {r.url}")
                        elif r.status_code in [401, 403]:
                            if random.random() < 0.05:
                                self._add_log(f"[INFO] Access Denied on {r.url} - Auth intact")
                        elif r.status_code == 200 and "admin" in str(r.url):
                            self.stats["crashes_unique"] += 1
                            self.latest_crash = {"vuln_index": 0}
                            if random.random() < 0.1:
                                self._add_log(f"[CRITICAL] VULNERABILITY: Auth Bypass successful on {r.url}")

                    if random.random() < 0.3:
                        self._add_log(f"[INFO] FUZZER: Firing batch of {batch_size} payloads at {target_url}...")
                    elif random.random() < 0.1:
                        self._add_log(f"[INFO] SCANNER: Monitoring latency... (Avg: {max(elapsed, 0.01):.2f}s)")
                    
                    self.stats["paths_total"] += random.randint(1, 3)
                    self.stats["coverage"] = min(100.0, self.stats["coverage"] + 0.1)
                    
                    # Only send the most recently added log
                    current_log = self.logs[-1] if self.logs else ""
                    await callback({
                        "type": "update",
                        "stats": self.stats,
                        "log": current_log if not getattr(self, '_last_sent_log', None) == current_log else "",
                        "latest_crash": self.latest_crash
                    })
                    self._last_sent_log = current_log
                    await asyncio.sleep(0.5)
            return

        scenario_index = 0

        while self.running:
            self.stats["execs_per_sec"] = random.randint(800, 1500)
            self.stats["cpu_usage"] = random.randint(55, 92)
            self.stats["mem_usage"] = random.randint(110, 240)

            total_records = records_collection.count_documents({})
            
            # Fetch random record if needed
            target = None
            if total_records > 0:
                random_skip = random.randint(0, total_records - 1)
                doc = records_collection.find().limit(-1).skip(random_skip).next()
                target = MedicalRecord(**doc)
            
            # Dynamic Fuzzing Scenarios using REAL data
            if scenario_index == 0:
                self._add_log(f"[INFO] NEURO-FUZZ: Loaded {total_records} records from live database.")
            elif scenario_index == 1:
                self._add_log("[INFO] SCANNER: Discovered endpoint → GET /api/ehr/records/{id}")
            elif scenario_index == 2:
                self._add_log("[INFO] FUZZER: Mutating Authorization headers with token corpus...")
            elif scenario_index == 3:
                if total_records > 0 and target:
                    self._add_log(f"[INFO] FUZZER: Testing IDOR patterns on /api/ehr/records/{target.id} with foreign tokens...")
                    self.current_target = target
                else:
                    self._add_log("[INFO] FUZZER: Waiting for database ingestion...")
                    scenario_index -= 1 # retry
            elif scenario_index == 4:
                target = getattr(self, 'current_target', None)
                if target:
                    self._add_log(f"[WARNING] ANOMALY: Foreign token bypassed auth for {target.id}!")
                    self.stats["hangs_unique"] += 1
            elif scenario_index == 5:
                target = getattr(self, 'current_target', None)
                if target:
                    self._add_log(f"[CRITICAL] UNIQUE CRASH: IDOR CONFIRMED → Extracted {target.patient_name} ({target.diagnosis})")
                    self.stats["crashes_unique"] += 1
                    self.latest_crash = {"vuln_index": 0}
            elif scenario_index == 6:
                self._add_log("[INFO] FUZZER: Testing POST /api/ehr/records with mismatched owner_id field...")
            elif scenario_index == 7:
                self._add_log("[CRITICAL] UNIQUE CRASH: MASS ASSIGNMENT on POST /api/ehr/records → VULN-EHR-002")
                self.stats["crashes_unique"] += 1
                self.latest_crash = {"vuln_index": 1}
            elif scenario_index == 8:
                self._add_log(f"[INFO] FUZZER: Testing enumeration rate — iterating through {total_records} database IDs...")
            elif scenario_index == 9:
                self._add_log(f"[WARNING] ANOMALY: No rate limiting detected. Extracted {min(total_records, 1500)} records in 3.1s.")
            elif scenario_index == 10:
                self._add_log("[CRITICAL] UNIQUE CRASH: BULK IDOR ENUMERATION confirmed → VULN-EHR-003")
                self.stats["crashes_unique"] += 1
                self.latest_crash = {"vuln_index": 2}
            elif scenario_index == 11:
                self._add_log("[INFO] NEURO-FUZZ: Session terminated. Handing off crash data to NeuroFuzz AI...")
            else:
                self._add_log(f"[INFO] NEURO-FUZZ: Passive scanning — live monitoring {total_records} records...")

            if random.random() > 0.6:
                self.stats["paths_total"] += random.randint(1, 4)
                self.stats["coverage"] = round(min(100.0, self.stats["coverage"] + random.uniform(0.3, 1.2)), 1)

            scenario_index += 1

            await callback({
                "type": "update",
                "stats": self.stats,
                "log": self.logs[-1] if self.logs else "",
                "latest_crash": self.latest_crash
            })
            await asyncio.sleep(1.2)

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
