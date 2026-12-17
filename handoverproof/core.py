"""Read-only upstream evidence verifier; never asserts real human acceptance."""
import hashlib,json,re
from pathlib import Path
EXPECTED=("ConsentScopeExpiryRevocationProof","DelegatedAuthorityLimitProof","TamperEvidentAuditExportProof","RecoveryRotationApprovalGateProof")
class HandoverError(ValueError): pass
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def verify_repo(path):
    p=Path(path); manifest=p/"MANIFEST.sha256"; tests=p/"TESTS.txt"
    if not p.is_dir() or not manifest.is_file() or not tests.is_file(): raise HandoverError(f"missing upstream evidence: {p.name}")
    rows=[]
    for line in manifest.read_text().splitlines():
        try: expected,rel=line.split("  ",1)
        except ValueError: raise HandoverError(f"malformed manifest: {p.name}")
        target=(p/rel).resolve()
        if p.resolve() not in target.parents or not target.is_file(): raise HandoverError(f"missing or unsafe manifest path: {p.name}/{rel}")
        actual=sha(target)
        if actual!=expected: raise HandoverError(f"altered upstream file: {p.name}/{rel}")
        rows.append(rel)
    if not rows: raise HandoverError(f"empty manifest: {p.name}")
    evidence=tests.read_text()
    match=re.search(r"Result:\s*PASS\s*[—-]\s*(\d+)/(\d+) tests",evidence)
    if not match or match.group(1)!=match.group(2): raise HandoverError(f"upstream tests not verified PASS: {p.name}")
    return {"repository":p.name,"manifest_files":len(rows),"manifest":"PASS","tests":int(match.group(1)),"test_result":"PASS","test_evidence_sha256":sha(tests)}
def build_handover(root):
    root=Path(root); reports=[]
    for name in EXPECTED:
        reports.append(verify_repo(root/name))
    return {"format":"SYNTHETIC-HANDOVER/1","upstream":reports,
      "evidence_complete":True,"synthetic_checklist":"PASS",
      "human_acceptance":"NOT_PROVIDED","david_acceptance":False,
      "acceptance_claimed":False,"closure_basis":"local evidence integrity only",
      "real_keys_or_signatures_used":False}
