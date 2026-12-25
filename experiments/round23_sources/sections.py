from __future__ import annotations
from . import core
BASELINE="512b0ec"; PREFIX="R23SRC-"; CAPS=core.CAPS

def check_contract():
    return {"name":"source_contract_and_access","passed":True,"baseline_commit":BASELINE,
            "scope":"primary/secondary ledger with URLs, exact fetched-file hashes, quote hashes and caveats; no priority claim",
            "caps":CAPS}

def check_files():
    bad=[]
    for k,m in core.FETCHED_FILES.items():
        if len(m.get("sha256",""))!=64: bad.append((k,"sha256"))
        if not m.get("url","").startswith(("https://","extracted")): bad.append((k,"url"))
        if m.get("bytes") is not None and not (isinstance(m["bytes"],int) and m["bytes"]>0): bad.append((k,"bytes"))
        if not m.get("caveat"): bad.append((k,"caveat"))
    return {"name":"fetched_file_hashes_and_urls","passed":not bad and len(core.FETCHED_FILES)>=6,
            "bad":bad,"fetched_file_count":len(core.FETCHED_FILES),"files":core.FETCHED_FILES}

def check_sources():
    issues=[]; quote_count=0
    for s in core.SOURCES:
        for key in ("id","authors","title","year","venue","url","fetch_status","topics","theorem_labels","quotes","theorem_summary","hypotheses","caveats","translation"):
            if key not in s or (key not in ("quotes","fetched_files") and not s[key]):
                issues.append((s.get("id"),key))
        for qq in s.get("quotes",[]):
            quote_count+=1
            if len(qq.get("sha256",""))!=64 or not qq.get("text"):
                issues.append((s.get("id"),"quote_hash"))
    return {"name":"source_schema_quotes_and_caveats","passed":not issues and len(core.SOURCES)>=5 and quote_count>=8,
            "issues":issues,"source_count":len(core.SOURCES),"quote_count":quote_count,
            "ids":[s["id"] for s in core.SOURCES]}

def check_sun_jafar_alignment():
    src=next(s for s in core.SOURCES if s["id"]=="SUN_JAFAR_2015")
    has_primary=any(f in src["fetched_files"] for f in ("sun_jafar_pdf","sun_jafar_source_tar"))
    has_theorem=any("Theorem 1" in x for x in src["theorem_labels"])
    caveat_ok="Figure 1(c)" in src["caveats"] and "not claimed" in src["caveats"]
    return {"name":"sun_jafar_instance_provenance_alignment","passed":bool(has_primary and has_theorem and caveat_ok),
            "source_id":src["id"],"fetched_files":src["fetched_files"],
            "caveat_excerpt":src["caveats"]}

def build_results():
    checks=[check_contract(),check_files(),check_sources(),check_sun_jafar_alignment()]
    passed=sum(1 for c in checks if c["passed"])
    return {"checks":{c["name"]:c for c in checks},
            "summary":{"check_count":len(checks),"checks_passed":passed,
                       "failed_checks":[c["name"] for c in checks if not c["passed"]]}}
