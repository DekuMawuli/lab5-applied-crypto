"""Chunked El Gamal encryption of a base64-encoded AES key (Lab 4 handout +
Requirements_v1.md item 7): the 44-character base64 string is split into 11
groups of 4 ASCII characters, each group read as one big-endian 32-bit
unsigned integer and El Gamal-encrypted independently with a fresh ephemeral
value per group."""
import base64
import secrets

GROUP_LEN = 4
B64_KEY_LEN = 44
LINE_LEN = 12  # base64 chars encoding one 8-byte (sigma, y2) pair
NUM_LINES = 11


def encrypt_uint32(m: int, recipient_public_key: int, p: int, alpha: int) -> tuple[int, int]:
    b = secrets.randbelow(p - 2) + 1  # 1 <= b <= p-2
    sigma = pow(alpha, b, p)
    delta = pow(recipient_public_key, b, p)
    y2 = (delta * m) % p
    return sigma, y2


def decrypt_uint32(sigma: int, y2: int, private_key: int, p: int) -> int:
    delta = pow(sigma, private_key, p)
    return (pow(delta, p - 2, p) * y2) % p  # Fermat inverse, p prime


def encode_b64_string(b64_text: str, recipient_public_key: int, p: int, alpha: int) -> list[str]:
    assert len(b64_text) == B64_KEY_LEN
    lines = []
    for i in range(0, B64_KEY_LEN, GROUP_LEN):
        group = b64_text[i:i + GROUP_LEN].encode("ascii")
        m = int.from_bytes(group, "big")
        sigma, y2 = encrypt_uint32(m, recipient_public_key, p, alpha)
        packed = sigma.to_bytes(4, "big") + y2.to_bytes(4, "big")
        lines.append(base64.b64encode(packed).decode("ascii"))
    return lines


def parse_key_file(raw: bytes, p: int) -> list[str]:
    """Strictly validate a received El Gamal key file (Lab 5 requirements_v2
    item): exactly 11 CRLF-terminated 12-character base64 lines and nothing
    else, each decoding to an 8-byte (sigma, y2) pair within the field
    (1 <= sigma < p, 0 <= y2 < p). Raises ValueError describing the first
    violation found; returns the 11 base64 lines on success."""
    try:
        text = raw.decode("ascii")
    except UnicodeDecodeError as e:
        raise ValueError(f"file is not ASCII: {e}") from e
    if not text.endswith("\r\n"):
        raise ValueError("file must end with CRLF")
    lines = text[:-2].split("\r\n")
    if len(lines) != NUM_LINES:
        raise ValueError(f"expected {NUM_LINES} lines, got {len(lines)}")
    for i, line in enumerate(lines, start=1):
        if len(line) != LINE_LEN:
            raise ValueError(f"line {i}: expected {LINE_LEN} base64 characters, got {len(line)}")
        try:
            pair = base64.b64decode(line, validate=True)
        except Exception as e:
            raise ValueError(f"line {i}: invalid base64: {e}") from e
        if len(pair) != 8:
            raise ValueError(f"line {i}: expected 8 decoded bytes, got {len(pair)}")
        sigma, y2 = int.from_bytes(pair[:4], "big"), int.from_bytes(pair[4:], "big")
        if not (1 <= sigma < p):
            raise ValueError(f"line {i}: sigma out of range")
        if not (0 <= y2 < p):
            raise ValueError(f"line {i}: y2 out of range")
    return lines


def decode_b64_lines(lines: list[str], private_key: int, p: int) -> str:
    out = bytearray()
    for line in lines:
        raw = base64.b64decode(line)
        sigma, y2 = int.from_bytes(raw[:4], "big"), int.from_bytes(raw[4:], "big")
        m = decrypt_uint32(sigma, y2, private_key, p)
        out += m.to_bytes(4, "big")
    return out.decode("ascii")
