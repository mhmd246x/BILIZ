from biliz.analysis import similarity, keyword_summary, source_quality, detect_contradictions

def test_similarity_identical():
    assert similarity("The company announced a data breach", "The company announced a data breach") > 0.8

def test_keyword_summary():
    result = keyword_summary("data breach data security security")
    assert result[0][0] in {"data", "breach", "security"}

def test_source_quality_is_bounded():
    result = source_quality({"url":"https://example.org","publisher":"Example","published_at":"2026-01-01",
                             "content":"x"*600,"source_type":"Research paper"})
    assert result["score"] == 5
    assert result["out_of"] == 5

def test_contradiction_detector_returns_review_flag():
    src = {"id":1,"title":"Example","content":"The company did not report a data breach. The security incident was denied."}
    result = detect_contradictions("The company reported a data breach", [src])
    assert isinstance(result, list)
