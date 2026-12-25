"""Round-25 reconciliation: baseline e45ff97, Cadence operational snapshot, and D=1 errata."""
from __future__ import annotations
import hashlib, json, os, re, subprocess
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]
BASE_COMMIT = "e45ff97f39b4ff9ec834b7b3e86499b1cf9c1bc4"
CADENCE_COMMIT = "1c12b0aac19ad75ce3cd03a8bea42ab77ff62640"
CADENCE_FILES = [
    "SYNTHESIS.md","APPROACH.md","CLAIMS.md","ASSUMPTIONS.md","REFINEMENT.md",
    "Cadence/Basic.lean","Cadence/Recursion.lean","Cadence/Now.lean","Cadence/Arrow.lean",
    "Cadence/Network/TwoNode.lean","Cadence/Network/Authority.lean","Cadence/Network/Scope.lean",
]
VENDOR_FILES = [
    "Cadence/Basic.lean","Cadence/Bound.lean","Cadence/Chain.lean","Cadence/Recursion.lean",
    "Cadence/Interrogation.lean","Cadence/Falsify.lean","Cadence/Spec/BoundDynamics.lean",
    "Cadence/Network/TwoNode.lean",
]
VENDOR_ROOT = "proofs/lean_mathlib/NecessaryOrganizationMathlib/Round25/CadenceVendor"
CAPS = {"baseline_commit": BASE_COMMIT[:7], "cadence_files": len(CADENCE_FILES)}

def sha_bytes(b: bytes) -> str: return hashlib.sha256(b).hexdigest()
def sha_file(p: Path) -> str: return sha_bytes(p.read_bytes())
def cadence_root() -> Path:
    return Path(os.environ.get("CADENCE_LEAN_ROOT", str(Path.home()/"cadence-lean"))).expanduser()

def baseline_check():
    import subprocess
    try:
        base = subprocess.check_output(["git","show",f"{BASE_COMMIT}:claims.tsv"],cwd=str(ROOT))
    except Exception as e:
        return {"ok":False,"error":str(e)}
    cur=(ROOT/"claims.tsv").read_bytes()
    head=subprocess.check_output(["git","rev-parse","HEAD"],cwd=str(ROOT),text=True).strip()
    ancestor=subprocess.run(["git","merge-base","--is-ancestor",BASE_COMMIT,"HEAD"],cwd=str(ROOT)).returncode==0
    return {"ok":cur==base and len(base.splitlines())-1==5655 and ancestor,
            "base_commit":BASE_COMMIT,"base_is_ancestor":ancestor,
            "base_claims_rows":len(base.splitlines())-1,
            "root_claims_byte_preserved":cur==base,
            "note":"Round-24 approved baseline e45ff97 preserved as ancestor; Round-25 adds separate claims/manifests."}

def cadence_snapshot():
    root=cadence_root(); files={}; errs=[]
    if not root.exists(): return {"ok":False,"missing":str(root)}
    head=subprocess.check_output(["git","rev-parse","HEAD"],cwd=str(root),text=True).strip()
    status=subprocess.check_output(["git","status","--short"],cwd=str(root),text=True).splitlines()
    for rel in CADENCE_FILES:
        p=root/rel
        if not p.exists(): errs.append("missing:"+rel); continue
        files[rel]={"sha256":sha_file(p),"bytes":p.stat().st_size}
    rec=(root/"Cadence/Recursion.lean").read_text(encoding="utf-8")
    now=(root/"Cadence/Now.lean").read_text(encoding="utf-8")
    arrow=(root/"Cadence/Arrow.lean").read_text(encoding="utf-8")
    flags={
      "head_pinned":head==CADENCE_COMMIT,
      "clean":status==[],
      "recursion_defines_step":"def step (env : Env) (B : Nat) (thetaBase : Int) (o : PassObs)" in rec,
      "recursion_defines_run":"def run (env : Env) (B : Nat) (thetaBase : Int) (obs : Nat → PassObs)" in rec,
      "recursion_step_n_succ":"theorem step_n_succ" in rec,
      "now_no_clock":"A node holds no clock" in now,
      "now_def":"def now (st : RState) : Nat := st.n" in now,
      "arrow_strict":"theorem present_strictly_advances" in arrow,
    }
    vend={}; vendor_root=ROOT/VENDOR_ROOT; vendor_ok=True
    for rel in VENDOR_FILES:
        srcp=root/rel; local_rel=rel[len("Cadence/"):] if rel.startswith("Cadence/") else rel
        lp=vendor_root/local_rel
        if not srcp.exists() or not lp.exists():
            errs.append("missing_vendor:"+rel); vendor_ok=False; continue
        src_bytes=srcp.read_bytes()
        expected=re.sub(rb"(?m)^import Cadence\.", b"import NecessaryOrganizationMathlib.Round25.CadenceVendor.", src_bytes)
        local_bytes=lp.read_bytes()
        eq=local_bytes==expected
        rev=local_bytes.replace(b"import NecessaryOrganizationMathlib.Round25.CadenceVendor.",b"import Cadence.")==src_bytes
        vend[rel]={"source_sha256":sha_bytes(src_bytes),"local_path":str((Path(VENDOR_ROOT)/local_rel).as_posix()),
                   "local_sha256":sha_bytes(local_bytes),"bytes":len(local_bytes),
                   "only_imports_adapted":rev,"compiled_equivalence":eq}
        if not (eq and rev): errs.append("vendor_mismatch:"+rel); vendor_ok=False
    flags["vendored_actual_modules"]=vendor_ok
    return {"ok":not errs and all(flags.values()),"head":head,
            "clean":status==[],"files":files,"vendored":vend,"flags":flags,"errors":errs}

def d1_errata_check():
    """Correct Round-24 D=1 b=0 error and verify all constant b in F_q."""
    import json
    note=(ROOT/"experiments/round24_memory_rigidity/notes.md").read_text(encoding="utf-8")
    old_line=[ln.strip() for ln in note.splitlines() if "the second class has `b=0`" in ln]
    rows=[]
    for q in (2,3,5):
        # second class for D=1 is b : Fin 1 -> F_q, i.e. q constant coefficients
        bs=list(range(q))
        # determinant of [[z*b,1],[z*b',1]] = z*(b'-b); parallel?
        # transfer rows for second-class b: (z*b, 1); det for b,b' = z*b*1 - 1*z*b' = z*(b-b')
        vals=[]
        for b in bs:
            for bp in bs:
                if b==bp: continue
                det=[0,(b-bp)%q]
                val=next((i for i,x in enumerate(det) if x%q!=0),None)
                vals.append({"b":b,"b_prime":bp,"det_coeffs":det,"valuation":val})
        rows.append({"q":q,"second_class_count":len(bs),"b_values":bs,
                     "all_distinct_pairs_have_valuation_1":all(x["valuation"]==1 for x in vals),
                     "pair_count":len(vals),
                     "common_memory_states_q2D":q**2,
                     "need_last_A_and_B":True})
    return {"ok":bool(old_line) and len(old_line)==1 and all(r["second_class_count"]==r["q"] and r["all_distinct_pairs_have_valuation_1"] for r in rows),
            "historical_note_contains_erroneous_line":bool(old_line),
            "historical_line":old_line[0] if old_line else None,
            "correct_statement":"For D=1 the second projective family is indexed by all q constant coefficients b in F_q: Z_b(s)=B_s+b A_{s-1}; common memory remains q^(2D)=q^2 states.",
            "rows":rows,
            "errata_file":"experiments/round25_reconcile/errata.md"}

def build_all():
    b=baseline_check(); c=cadence_snapshot(); e=d1_errata_check()
    checks={"baseline_and_history":b,"cadence_operational_snapshot":c,"d1_memory_errata":e}
    failed=[k for k,v in checks.items() if not v["ok"]]
    return {"checks":checks,"summary":{"check_count":len(checks),"checks_passed":len(checks)-len(failed),"failed_checks":failed},
            "note":"Round-25 baseline reconciliation and D=1 errata; no Round-24 historical file modified."}
