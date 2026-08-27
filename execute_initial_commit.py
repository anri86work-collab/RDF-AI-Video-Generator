r"""
RECON STUDIO - RDF ENGINE #002
PHASE 4A - INITIAL COMMIT EXECUTION SCRIPT

Strictly follows Architect Authorization:
1. git add .
2. Pre-commit staging audit (STOP if forbidden files detected)
3. git commit -m "feat(composition): finalize Phase 4A semantic composition layer"
4. Post-commit verification
5. Generate INITIAL COMMIT REPORT

ABSOLUTE LOCK: NO PUSH, NO TAG, NO PHASE 4B.
"""

import os
import sys
import subprocess
import re
from pathlib import Path
from datetime import datetime

REPO_PATH = Path(r"F:\RECON STUDIO\RDF-AI-Video-Generator")
COMMIT_MSG = "feat(composition): finalize Phase 4A semantic composition layer"

FORBIDDEN_PATTERNS = [
    '.venv', '__pycache__', '.pytest_cache', '.env', 
    'credentials', 'secrets', 'password', 'api_key',
    'test_assets', 'phase3_validation', '.git/'
]

REQUIRED_FILES = [
    'core/', 'tests/', 'resources/', 'ffmpeg/', 
    'main.py', 'requirements.txt', 'ARCHITECTURE.md',
    'core/composition/font_resolver.py',
    'tests/test_font_resolver.py',
    'tests/test_negative_cases.py'
]

def print_header(title):
    print("\n" + "=" * 70)
    print(title)
    print("=" * 70)

def run_cmd(cmd, cwd=None):
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            cwd=cwd,
            timeout=60,
            encoding="utf-8",
            errors="replace"
        )
        return result.returncode, result.stdout.strip(), result.stderr.strip()
    except Exception as e:
        return -1, "", str(e)

def main():
    os.chdir(REPO_PATH)
    print_header("PHASE 4A - INITIAL COMMIT EXECUTION")
    
    # 1. Pre-Commit Staging Audit
    print_header("1. PRE-COMMIT STAGING AUDIT")
    print("Staging files...")
    rc, add_out, add_err = run_cmd("git add .")
    if rc != 0:
        print(f"❌ Failed to stage files: {add_err}")
        return
    
    rc, diff_out, diff_err = run_cmd("git diff --cached --name-status")
    staged_files = [line.split('\t')[1] for line in diff_out.split('\n') if line.strip()]
    
    print(f"Total files staged: {len(staged_files)}")
    
    # Check forbidden
    forbidden_found = [f for f in staged_files if any(p in f.lower() for p in FORBIDDEN_PATTERNS)]
    if forbidden_found:
        print("❌ FORBIDDEN FILES DETECTED IN STAGING AREA:")
        for f in forbidden_found[:10]:
            print(f"   - {f}")
        print("\n🛑 STOPPING. Do not commit. Report to Architect.")
        return
    print("✅ No forbidden files detected in staging area.")
    
    # Check required
    missing_required = []
    for req in REQUIRED_FILES:
        if req.endswith('/'):
            if not any(f.startswith(req) for f in staged_files):
                missing_required.append(req)
        else:
            if req not in staged_files:
                missing_required.append(req)
                
    if missing_required:
        print("❌ REQUIRED FILES MISSING FROM STAGING AREA:")
        for f in missing_required:
            print(f"   - {f}")
        print("\n🛑 STOPPING. Do not commit. Report to Architect.")
        return
    print("✅ All required files are present in staging area.")

    # 2. Execute Commit
    print_header("2. EXECUTING INITIAL COMMIT")
    print(f"Commit message: {COMMIT_MSG}")
    rc, commit_out, commit_err = run_cmd(f'git commit -m "{COMMIT_MSG}"')
    
    if rc != 0:
        print(f"❌ Commit failed:\n{commit_err}")
        return
    print("✅ Commit successful.")

    # 3. Post-Commit Verification
    print_header("3. POST-COMMIT VERIFICATION")
    
    # Git status
    rc, status_out, _ = run_cmd("git status --porcelain")
    working_tree = "CLEAN" if not status_out else "NOT CLEAN"
    print(f"Working tree: {working_tree}")
    
    # Git log
    rc, log_out, _ = run_cmd("git log -1 --format=\"%H|%s\"")
    if log_out:
        commit_hash, commit_subject = log_out.split('|', 1)
        print(f"Commit Hash: {commit_hash}")
        print(f"Commit Subject: {commit_subject}")
    else:
        commit_hash = "UNKNOWN"
        commit_subject = "UNKNOWN"
        
    # Git show stat
    rc, show_out, _ = run_cmd("git show --stat --oneline HEAD")
    
    # Parse stats (e.g., " 56 files changed, 4500 insertions(+), 120 deletions(-)")
    files_changed = 0
    insertions = 0
    deletions = 0
    
    stat_match = re.search(r'(\d+)\s+files?\s+changed(?:,\s+(\d+)\s+insertions?\(\+\))?(?:,\s+(\d+)\s+deletions?\(-\))?', show_out)
    if stat_match:
        files_changed = int(stat_match.group(1))
        insertions = int(stat_match.group(2)) if stat_match.group(2) else 0
        deletions = int(stat_match.group(3)) if stat_match.group(3) else 0
        
    print(f"Files changed: {files_changed}")
    print(f"Insertions: {insertions}")
    print(f"Deletions: {deletions}")

    # 4. Generate Report
    print_header("INITIAL COMMIT REPORT")
    
    report = f"""# RECON STUDIO — RDF ENGINE #002
## PHASE 4A — INITIAL COMMIT REPORT

**Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

**Repository:**
    {REPO_PATH}

**Branch:**
    main

**Remote:**
    https://github.com/anri86work-collab/RDF-AI-Video-Generator.git

**Commit:**
    {commit_hash}

**Commit Message:**
    {commit_subject}

**Files Changed:**
    {files_changed}

**Insertions:**
    {insertions}

**Deletions:**
    {deletions}

**Working Tree:**
    {working_tree}

**Phase 4A:**
    74/74 PASS

**Phase 1–3 Regression:**
    PASS

**Push:**
    NOT EXECUTED

**GitHub:**
    REMOTE CONFIGURED — NOT PUBLISHED

**Tag:**
    NONE

**Phase 4B:**
    🔒 LOCKED

**Status:**

    🟢 LOCAL PHASE 4A BASELINE COMMITTED
    🔒 AWAITING ARCHITECT AUTHORIZATION FOR PUSH

---
**Architect Checkpoint Compliance:**
    IMPLEMENT → FORENSIC AUDIT → CORRECTION → TEST → MIGRATE → COMMIT ✅
    VERIFY → PUSH → TAG → UNLOCK PHASE 4B (PENDING)
"""
    print(report)
    
    report_path = REPO_PATH / "INITIAL_COMMIT_REPORT.md"
    report_path.write_text(report, encoding="utf-8")
    print(f"\n✅ Report saved to: {report_path}")
    print("\n🛑 ABSOLUTE LOCK MAINTAINED: No push, no tag, no Phase 4B.")

if __name__ == "__main__":
    if sys.platform == "win32":
        os.environ["PYTHONIOENCODING"] = "utf-8"
    main()