# Lab 5 — Design v1

## Approach

We will reuse the Lab 4 application for both directions of the exchange. The Lab 4 tab already has controls for certificate verification, key generation, key encryption, received-key decryption, and local file encryption and decryption. Lab 5 does not need a new network message or a new cryptographic algorithm.

This document describes the inherited implementation and the adjustments required by [requirements v2](requirements_v2.md). It was rewritten after the code existed.

## Existing Modules

| File | Responsibility |
|---|---|
| `crypto_client/ui.py` | Two tabs, file selection, action handlers and separate incoming/outgoing key state. |
| `crypto_client/ui_common.py` | Worker thread, result queue, progress and status handling. |
| `crypto_client/cert.py` | Verify the certificate format, RSA-PSS signature, username, parameters and public-key range. |
| `crypto_client/ca_info.py` | Load the course parameters and CA public RSA key. |
| `crypto_client/elgamal.py` | Encrypt and recover the 4-byte groups of the base64 AES key. |
| `crypto_client/keypair.py` | Read the local private El Gamal key. |
| `crypto_client/crypto_ops.py` | AES-256-GCM, random AES key generation and the inherited custom HMAC. |
| `crypto_client/net.py`, `protocol.py` | Course-server requests and message framing. |
| `crypto_client/companions.py` | Derive companion output paths. |
| `crypto_client/config.py` | Load local connection settings. |
| `crypto_client/fake_server.py` | Local protocol test server. |

## Receiving Flow

1. Choose the received encrypted-key file.
2. Load the private El Gamal key and course parameters locally.
3. Decode the 11 encrypted pairs and recover the base64 AES key text.
4. Decode that text into the raw AES key.
5. Choose the encrypted image and authenticate/decrypt it locally.
6. Write the result only after authentication succeeds.

The UI stores the incoming key as `_received_aes_key_b64`. It is now cleared before each replacement attempt and accepts a new value only after `elgamal.parse_key_file` validates the full 11-line CRLF format and field range, and the recovered text decodes to exactly 32 bytes. The status message reports success without including the key itself.

## Sending Flow

1. Enter the instructor's Andrew ID and request the certificate.
2. Verify the certificate using the pre-installed CA information.
3. Generate and locally save a new base64 AES key.
4. Encrypt that text with the verified public key and save the El Gamal file.
5. Encrypt the selected image using the same raw AES key.

The outgoing key is stored as `_aes_key_b64`, separately from the incoming key. The encrypted-key filename uses the verified certificate's username. The user must still regenerate both outgoing files if they generate another AES key partway through this workflow; the app now tracks that with `_aes_key_exported` and surfaces a warning status (rather than silently allowing a mismatched pair) when a replacement key is generated after the previous one was already exported or used.

## File Formats and Names

| Output | Current naming or format |
|---|---|
| Local plaintext AES key | `aes_key.b64.txt`, 44 base64 characters; gitignored. |
| Outgoing encrypted AES key | `<verified-recipient>_encrypted_key.txt`; 11 CRLF-terminated base64 lines. |
| Encrypted image | `<selected-image>.enc`; 12-byte nonce, ciphertext, 16-byte tag. |
| Decrypted image | `<selected-encrypted-image>.dec`; original image bytes. |

The named images under `from_perk/` and `to_perk/` are submission artifacts. Their names do not imply that the application uploads files or automatically creates those directories.

## Errors and Responsiveness

Certificate requests use the existing worker thread and queue. Local file operations currently run in the action handlers. The inherited encryption size limit keeps outgoing images small, but does not guarantee that every local operation will remain responsive.

AES-GCM decryption returns authenticated plaintext or raises an error. The UI writes output after successful decryption, which preserves the authentication boundary. File access and key decoding still need consistent error handling, as listed in requirements v2.

## Verification

Use the published test vectors to check correctness independently of the implementation's own round trips. Use a synthetic El Gamal key pair for automated key transport tests. Check the actual received image against its saved plaintext without printing key material. Record fresh results and untested cases in [results/ROUND_TRIP.md](results/ROUND_TRIP.md).
