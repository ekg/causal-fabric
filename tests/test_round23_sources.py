from experiments.round23_sources import core, sections

def test_sources_and_hashes():
    r = sections.build_results()
    assert r["summary"]["failed_checks"] == []
    assert r["checks"]["fetched_file_hashes_and_urls"]["passed"]
    assert r["checks"]["source_schema_quotes_and_caveats"]["passed"]
    assert r["checks"]["sun_jafar_instance_provenance_alignment"]["passed"]
    for k, m in core.FETCHED_FILES.items():
        assert len(m["sha256"]) == 64
    assert any(s["id"] == "SUN_JAFAR_2015" for s in core.SOURCES)
