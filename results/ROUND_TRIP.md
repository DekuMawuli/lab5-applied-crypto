# Lab 5 — Verification Record

Checked on 10 December 2026 during the documentation rewrite. The application and exchange artifacts already existed; this pass did not upload files to Drive or contact the course server. It did fix three gaps found in the inherited received-key handling (`crypto_client/elgamal.py`, `crypto_client/ui.py` -- strict key-file validation, clearing a stale recovered key on a failed retry, and no longer printing the recovered key in the status bar), plus a warning when regenerating an AES key that was already exported; see [requirements v2](../requirements_v2.md#implementation-gaps-found-and-fixed).

## Received Instructor Image

Using the local private El Gamal key and course parameters, the received encrypted-key file was checked for 11 CRLF-terminated lines. Each line contained 12 standard base64 characters decoding to an 8-byte pair.

Recovering the key produced valid base64 decoding to 32 bytes. AES-GCM authenticated decryption of the received encrypted image succeeded. The resulting bytes matched [the submitted JPEG](../from_perk/mdeku_mperkin2_image.jpg) exactly.

SHA-256 of the decrypted image:

```text
9fd7e7d69dc7b49881c112aa6ce56cc2e56d937a8927829b388648735cbfb360
```

This verifies the receiving direction against the actual local exchange files. It does not replace the instructor's or Ramsey's independent comparison. No key values were printed or added to the documentation.

## Outgoing Image

The [outgoing encrypted image](../to_perk/mperkin2_mdeku_image.png.enc) is 28 bytes longer than [the original PNG](../to_perk/image.png), consistent with the 12-byte nonce and 16-byte GCM tag overhead.

SHA-256 of the outgoing ciphertext:

```text
3764bf6e4376c56b3757254e5e824161d374a3796471c916a779ecf53439bf75
```

The previous README recorded an outgoing local round trip and a Drive upload. Those actions were not repeated or independently confirmed during this update. The size check alone does not prove that the outgoing encrypted key matches the image or that the instructor can decrypt them. Instructor confirmation remains separate evidence.

## Automated Tests

The suite excluding the two GUI test files completed with **48 passed** (42 before this review's fixes, plus 6 new `parse_key_file` tests):

```sh
.venv/bin/python -m pytest crypto_client/ --ignore=crypto_client/tests/test_ui.py --ignore=crypto_client/tests/test_ui_common.py -q
```

The first sandboxed run had 37 passes and 5 failures because the fake server could not bind a loopback socket (`PermissionError: Operation not permitted`). Rerunning the same suite with local socket access allowed all tests to pass.

Coverage includes the published framing, AES-GCM and custom HMAC vectors; certificate verification and rejection cases; synthetic El Gamal round trips, including the new malformed-key-file, out-of-field-range and short-line rejections; configuration and private-key parsing; and fake-server protocol exchanges.

GUI tests (`test_ui.py`, `test_ui_common.py`, including the new tests for the stale-key, status-leak and already-exported-key fixes) were written but could not be run in this sandboxed environment: plain `tk.Tk()` hangs here with no display attached, the same limitation Lab 4's `results/ROUND_TRIP.md` records. They need a session with a real display before being relied on. This result does not establish GUI behaviour; it covers the library-level fixes directly (`parse_key_file`), not the UI handlers that call them.

## Submission Files

- Received plaintext image: `from_perk/mdeku_mperkin2_image.jpg`.
- Outgoing original image: `to_perk/image.png`.
- Outgoing encrypted image: `to_perk/mperkin2_mdeku_image.png.enc`.
- Received and outgoing exchange key files: local and gitignored; transferred through the shared Drive separately.
