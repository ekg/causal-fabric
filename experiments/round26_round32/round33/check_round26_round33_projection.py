#!/usr/bin/env python3
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT))
from experiments.round26_round32.round33 import verifier
cert_path=Path(__file__).resolve().parent/'data'/'projection_certificate.json'
cert=json.loads(cert_path.read_text())
ok,info=verifier.verify_package(cert)
print(json.dumps({'ok':ok,'detail':info},indent=2,sort_keys=True))
raise SystemExit(0 if ok else 1)
