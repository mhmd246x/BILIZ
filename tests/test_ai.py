
from biliz.ai import DEFAULT_MODEL

def test_default_model_is_configured():
    assert DEFAULT_MODEL == "qwen2.5:3b"
