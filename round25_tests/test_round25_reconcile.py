import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; LANE=ROOT/'experiments/round25_reconcile'
def test_reconcile_results_manifest():
 res=json.loads((LANE/'data/results.json').read_text()); man=json.loads((LANE/'manifest.json').read_text())
 assert res['summary']['failed_checks']==[] and res['summary']['check_count']==3
 data=(LANE/'data/results.json').read_bytes(); assert hashlib.sha256(data).hexdigest()==man['results_sha256']
 for rel,want in man['source_sha256'].items(): assert hashlib.sha256((ROOT/rel).read_bytes()).hexdigest()==want
 assert res['checks']['d1_memory_errata']['ok']
