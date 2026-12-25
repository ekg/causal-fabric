"""Round-25 verification contract bridge for the quick pytest suite."""
import hashlib,importlib,json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
LANES=['round25_reconcile','round25_memory','round25_networks','round25_cadence_refinement','round25_crossdomain','round25_sources','round25_adversarial_audit']
def _run(args):
 r=subprocess.run([sys.executable,*args],cwd=str(ROOT),capture_output=True,text=True)
 assert r.returncode==0,(args,r.stdout[-1500:],r.stderr[-1500:])
def test_round25_all_checkers():
 _run(['tools/check_round25_all.py']); _run(['tools/verify_round25_manifests.py']); _run(['tools/check_round25_lean.py'])
def test_round25_lane_builders_reproduce():
 for lane in LANES:
  mod=importlib.import_module(f'experiments.{lane}.sections')
  blob=(json.dumps(mod.build_results(),sort_keys=True,indent=2,default=str)+'\n').encode()
  stored=(ROOT/'experiments'/lane/'data/results.json').read_bytes()
  assert blob==stored,lane
  man=json.loads((ROOT/'experiments'/lane/'manifest.json').read_text())
  assert hashlib.sha256(blob).hexdigest()==man['results_sha256'],lane
