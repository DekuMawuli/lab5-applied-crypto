# Lab 5 — Requirements v2

## Overview

This document refines [Requirements v1](Requirements_v1.md) for the two-way key and image exchange in [Lab 5.pdf](Lab%205.pdf). Lab 5 reuses the existing Lab 4 client. Certificate requests use the course server; image encryption and decryption happen locally.

These Lab 5 documents were rewritten with AI assistance on 10 December 2026, after the Lab 4 application and Lab 5 exchange artifacts already existed. They describe the current scope and remaining work, and this review's own fixes to the three gaps found below. They do not establish a new sequence in which v1 preceded the inherited implementation.

## Decisions from v1

1. Keep the two existing tabs, labelled `Lab 3` and `Lab 4`. The Lab 4 tab serves the Lab 5 exchange too, as the handout permits.
2. Keep the existing output naming: an outgoing image gains `.enc`; a received encrypted image gains `.dec` when decrypted. The instructor's named submission files can be copied or renamed separately.
3. Keep separate buttons so each step has a clear result. The same generated key must be used for the outgoing encrypted key and image. The current program does not automatically prevent generating a new key between these steps.
4. Keep separate in-memory values for outgoing and incoming AES keys. A new received-key attempt must invalidate the previously recovered incoming key before parsing starts.

## Detailed Requirements

### Receiving a key and image

- Read `keypair.txt` locally through `keypair.load_private_key`. Do not show or log the private key.
- Parse exactly 11 CRLF-terminated ASCII lines, with no extra lines or text. Each line must contain 12 standard base64 characters decoding to exactly 8 bytes. Reject values outside the El Gamal field: `1 <= sigma < p` and `0 <= y2 < p`.
- Recover each 4-byte group using `delta = sigma^a mod p` and `message = delta^(p-2) * y2 mod p`. Preserve group order.
- Require the recovered text to be 44 ASCII characters of standard base64 decoding to exactly 32 bytes. Accept the key into application state only after validation succeeds.
- Decrypt the selected image with the recovered raw key using AES-256-GCM. Save plaintext only after the authentication tag verifies. An error must leave an existing output file unchanged.

### Sending a key and image

- Fetch a certificate for the entered Andrew ID using `get_certificate`. Verify its signed bytes, identity, parameters and public-key range as specified in section 13 of `crypto_message_spec_v3.md`.
- Clear a previous verified certificate when beginning a new valid certificate request. Use the verified certificate's username for the encrypted-key output filename.
- Generate 32 random bytes locally, convert them to standard base64, and save the text in the gitignored `aes_key.b64.txt` file.
- Split the 44-character text into 11 groups. Draw a fresh random exponent independently for each group, calculate the Lab 4 El Gamal pair, and save 11 lines of 12 base64 characters, all ending CRLF.
- Encrypt the outgoing image with the same generated raw AES key. Use `nonce(12) || ciphertext || tag(16)`, a fresh random nonce, and no associated data.
- Retain the current local encryption size limit of 1,048,548 plaintext bytes. This is an inherited client limit; Lab 5's Drive exchange does not introduce a new network payload requirement.

### Interface and files

- Preserve the existing Lab 3 functions and shared connection settings.
- Run certificate network operations through the existing worker and queue. Each tab has its own status and progress area.
- Handle file access, decoding and authentication errors with a status message. Do not expose recovered AES key text in status messages.
- Keep `config.local.json`, `keypair.txt`, plaintext AES key files and exchange key files gitignored. The required image artifacts remain tracked.
- Uploads to Drive and repository submission are manual tasks, recorded separately in [SETUP.md](SETUP.md).

## Verification Criteria

1. The existing certificate, AES-GCM, HMAC and framing vectors pass.
2. A synthetic sender/recipient exchange recovers the original key and image bytes.
3. A changed image ciphertext or tag fails authentication and creates no plaintext output.
4. Malformed key files, invalid recovered base64 and recovered keys of the wrong length are rejected. A failed replacement key cannot leave the previous incoming key active.
5. GUI tests exercise the sending and receiving actions in a session with a working tkinter display.
6. Real exchange evidence and test limitations are recorded in [results/ROUND_TRIP.md](results/ROUND_TRIP.md). Local agreement alone does not prove that the instructor has decrypted our outgoing image.

## Implementation Gaps Found and Fixed

The requirements above state the intended behaviour. Reviewing the inherited code on 10 December 2026 identified gaps against that intent; unlike the rest of this documentation pass, closing them did change `crypto_client/elgamal.py` and `crypto_client/ui.py`:

- `_on_decrypt_received_key` removed empty lines before counting instead of strictly enforcing the file format. Fixed with `elgamal.parse_key_file`: exactly 11 CRLF-terminated 12-character lines, each decoding to 8 bytes with `1 <= sigma < p` and `0 <= y2 < p`, plus a check that the recovered text is valid base64 decoding to exactly 32 bytes before it's accepted.
- A failed received-key attempt could retain an earlier recovered key. Fixed: `_received_aes_key_b64` is cleared to `None` before each attempt, not only reassigned on success.
- The recovered AES key was displayed in the status line. Fixed: the status message no longer includes key material.
- The sending workflow could generate a new key after exporting an encrypted key without warning that the outgoing pair must be regenerated. Fixed: `_on_generate_aes_key` tracks whether the current key was already exported/used (`_aes_key_exported`) and warns (status kind `"failed"`, amber) when regenerating replaces one that was.
- New tests cover the malformed-input, out-of-range-field, stale-incoming-key, and already-exported-key cases (`test_elgamal.py`, `test_ui.py`).

Not addressed in this pass: some file reads/decoding/writes elsewhere in the tab still run outside explicit exception handling. The GUI tests (`test_ui.py`, `test_ui_common.py`) could not be run in the sandboxed documentation-review environment (`tk.Tk()` hangs with no display attached); they need to be run in a session with a real display before relying on them, same limitation noted in Lab 4's `results/ROUND_TRIP.md`.
