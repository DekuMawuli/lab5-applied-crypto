import base64
import os

import pytest

from crypto_client.elgamal import (
    decode_b64_lines,
    decrypt_uint32,
    encode_b64_string,
    encrypt_uint32,
    parse_key_file,
)

# A synthetic keypair for tests only -- NOT this project's real course keypair
# (which lives in the gitignored keypair.txt and must never appear in source).
_TEST_PRIV = 12345
P, ALPHA = 4294967291, 1000005
_TEST_PUB = pow(ALPHA, _TEST_PRIV, P)


def test_encrypt_decrypt_uint32_round_trip():
    m = 0x41424344
    sigma, y2 = encrypt_uint32(m, _TEST_PUB, P, ALPHA)
    assert decrypt_uint32(sigma, y2, _TEST_PRIV, P) == m


def test_encode_b64_string_produces_11_lines_of_12_chars():
    aes_key_b64 = "A" * 43 + "="  # 44-char placeholder, well-formed base64 shape
    lines = encode_b64_string(aes_key_b64, _TEST_PUB, P, ALPHA)
    assert len(lines) == 11
    assert all(len(line) == 12 for line in lines)


def test_encode_decode_b64_string_round_trip():
    original = base64.b64encode(os.urandom(32)).decode("ascii")
    lines = encode_b64_string(original, _TEST_PUB, P, ALPHA)
    recovered = decode_b64_lines(lines, _TEST_PRIV, P)
    assert recovered == original


def _well_formed_key_file(lines=None):
    if lines is None:
        original = base64.b64encode(os.urandom(32)).decode("ascii")
        lines = encode_b64_string(original, _TEST_PUB, P, ALPHA)
    return ("\r\n".join(lines) + "\r\n").encode("ascii")


def test_parse_key_file_accepts_well_formed_file():
    raw = _well_formed_key_file()
    lines = parse_key_file(raw, P)
    assert len(lines) == 11
    assert all(len(line) == 12 for line in lines)


def test_parse_key_file_rejects_missing_trailing_crlf():
    raw = _well_formed_key_file()[:-2]  # drop the final CRLF
    with pytest.raises(ValueError, match="CRLF"):
        parse_key_file(raw, P)


def test_parse_key_file_rejects_wrong_line_count():
    lines = encode_b64_string(base64.b64encode(os.urandom(32)).decode("ascii"), _TEST_PUB, P, ALPHA)
    raw = _well_formed_key_file(lines[:-1])  # only 10 lines
    with pytest.raises(ValueError, match="expected 11 lines"):
        parse_key_file(raw, P)


def test_parse_key_file_rejects_short_line():
    lines = encode_b64_string(base64.b64encode(os.urandom(32)).decode("ascii"), _TEST_PUB, P, ALPHA)
    lines[3] = lines[3][:-1]  # one character short
    raw = _well_formed_key_file(lines)
    with pytest.raises(ValueError, match="line 4"):
        parse_key_file(raw, P)


def test_parse_key_file_rejects_sigma_out_of_field_range():
    # sigma = p (one past the top of the valid range), y2 = 0
    packed = P.to_bytes(4, "big") + (0).to_bytes(4, "big")
    line = base64.b64encode(packed).decode("ascii")
    lines = [line] * 11
    raw = _well_formed_key_file(lines)
    with pytest.raises(ValueError, match="sigma out of range"):
        parse_key_file(raw, P)


def test_parse_key_file_rejects_non_ascii_bytes():
    raw = b"\xff" * 10 + b"\r\n"
    with pytest.raises(ValueError, match="not ASCII"):
        parse_key_file(raw, P)
