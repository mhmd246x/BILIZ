
import pytest
from biliz.research import validate_public_url

def test_rejects_http():
    with pytest.raises(ValueError):
        validate_public_url("http://example.com")

def test_rejects_localhost():
    with pytest.raises(ValueError):
        validate_public_url("https://localhost/admin")
