# Applied Cryptography Lab 5 — Key/File Exchange (built on Lab 4)

Lab 5 is "mostly housekeeping" per the handout: it reuses the Lab 4 app as-is.
The Lab 4 tab already has everything Lab 5 asks for (per the handout's own
suggestion that Lab 5 "can be the same app with a new tab added, or a new
field or two added ... to select a file to encrypt and to decrypt a file") —
`Decrypt Received Key` + `Decrypt File with AES Key` for the instructor's
"Lab 5 from Perk" files, and `Encrypt Key for Recipient` + `Encrypt File with
AES Key` for the "Lab 5 to Perk" submission. No application code changed from
Lab 4; see `lab4/` in this same parent directory for that history.

A tkinter client implementing `crypto_message_spec_v3.md`'s certificate fetch/verify
and El Gamal key transport, on top of lab3's unchanged AES-256-GCM encrypt/decrypt
and custom HMAC compute/verify, against the instructor's server. The UI is a
two-tab notebook: Lab 3's workflow unchanged in one tab, the certificate +
El Gamal workflow (reused for Lab 5) in the other. That tab lets you encrypt a
local file with the AES key you generated (to send alongside the El
Gamal-encrypted key), and decrypt a received El Gamal key + file using your
own private key.

Source repository: <https://github.com/DekuMawuli/lab5-applied-crypto>

## Lab 5 steps (from `Lab 5.pdf`)

1. Download the encrypted key and encrypted image from "Lab 5 from Perk" in
   the shared Drive.
2. In the Lab 4 tab: `Browse...` (received key file) -> that key file,
   `Decrypt Received Key` (uses `keypair.txt`, this student's El Gamal private
   key). Then `Browse...` (file to decrypt) -> the encrypted image,
   `Decrypt File with AES Key`. Include the decrypted image in the submission.
3. `Get Certificate` for `mperkin2`, `Generate AES Key`, `Encrypt Key for
   Recipient`, then `Browse...` (file to encrypt) -> an image, `Encrypt File
   with AES Key`. Upload the encrypted key and encrypted image to "Lab 5 to
   perk", and include the same encrypted image in this submission.
4. Submit this repository.

## Workflow (lineage visible in git history)

1. `Requirements_v1.md` — student-authored, committed before any AI involvement.
2. `requirements_v2.md`, `design_v1.md` — AI-assisted refinement.
3. `crypto_client/` — source and tests.
4. `interrogation.md` — design/implementation Q&A.

## Where to find the results

- `crypto_client/tests/` — automated tests, including the spec's section 13.5
  certificate test vector (and its tamper/substitution/parameter-mismatch
  rejections), the chunked El Gamal encode/decode round trip, and an offline
  round trip against `fake_server.py`.
- Run them: `.venv/bin/python -m pytest crypto_client/ --ignore=crypto_client/tests/test_ui_common.py`
  (`test_ui_common.py` passes separately — see Lab 4's `results/ROUND_TRIP.md`
  for why it can't run in the same process here).
- `from_perk/mdeku_mperkin2_image.jpg` — the image from "Lab 5 from Perk",
  decrypted with the AES key recovered from `mdeku_mperkin2_encrypted_aes_key.txt`
  via `keypair.txt` (this student's El Gamal private key). Verified as a
  valid 474x474 JPEG.
- `to_perk/image.png` and `to_perk/mperkin2_mdeku_image.png.enc` — the image
  encrypted for the instructor and uploaded to "Lab 5 to perk" (along with
  `mperkin2_mdeku_encrypted_aes_key.txt`, the El Gamal-encrypted AES key for
  `mperkin2`, verified via his real certificate, pubkey `1034503561`). A
  local round trip (`crypto_ops.decrypt_local` on the ciphertext) confirmed
  the encrypted file decrypts back to byte-identical `image.png` before
  upload.
- Key material is never committed (`.key`/`.hmackey`/`keypair.txt`/
  `config.local.json`/the El Gamal-encrypted key exchange files are all
  gitignored); only the two required images are tracked, as explicit
  exceptions to the blanket `*.enc` rule.
