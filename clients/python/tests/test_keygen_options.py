from typing import Optional, get_type_hints

from aura_fhe import KeygenOptions


def test_keygen_options_delta_type_allows_fractional_values():
    hints = get_type_hints(KeygenOptions)
    assert hints["delta"] == Optional[float]


def test_keygen_options_preserve_fractional_delta():
    assert KeygenOptions(delta=0.001).to_dict()["delta"] == 0.001


def test_endpoint_policy():
    import pytest
    from aura_fhe import AfheClient
    from aura_fhe.client import _NoRedirect
    for url in ("http://example.invalid", "https://user@example.invalid"):
        with pytest.raises(ValueError):
            AfheClient(url)
    with pytest.raises(ValueError):
        AfheClient("https://example.invalid", insecure_tls=True)
    assert _NoRedirect().redirect_request(None, None, 307, "", {}, "") is None
