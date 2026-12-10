# Lab 5 — Interrogation

These questions examine the inherited implementation during the Lab 5 documentation review. They were written with AI assistance after the code existed. They focus on design choices and what would change under another choice.

## 1. Why do we need separate incoming and outgoing AES keys instead of one shared key variable?

The two directions are independent. The instructor chose the incoming key, while we generate the outgoing key. A shared variable would let recovering the instructor's key replace our outgoing key between exporting it and encrypting our image. The instructor would then receive a key and image that do not match. `ui.py` keeps `_aes_key_b64` and `_received_aes_key_b64` separate. A combined exchange workflow would still need this separation internally.

## 2. Why encrypt the base64 key text with El Gamal instead of the 32 raw key bytes?

The course's Lab 4 format transports 44 ASCII characters in 11 groups of 4 bytes. Using raw bytes would produce 8 groups and would disagree with the recipient's expected format. The printable base64 characters also keep each group's integer below the course prime. Raw 4-byte groups can reach values at or above that prime and would require an encoding rule to avoid losing information modulo `p`. Once the text is recovered, AES uses its decoded 32 bytes.

## 3. Why does a valid certificate signature still need a username check?

A valid signature proves that the CA signed the certificate's contents. It does not prove that the server returned the certificate we requested. A different user's correctly signed certificate would pass the signature check. Comparing the signed username with the requested Andrew ID prevents accepting that other user's key for the instructor. The parameter and range checks also remain part of the certificate acceptance rules.

## 4. Why must authentication finish before saving the decrypted image?

AES-GCM detects a changed ciphertext or tag, and also fails when the wrong key is used. Saving plaintext before checking the tag would let an unauthenticated result appear to be a completed image. `crypto_ops.decrypt_local` uses `AESGCM.decrypt`, and the UI writes its returned bytes only after that call succeeds. A streaming implementation would need temporary storage and would only publish the output after successful verification.

## 5. Why is counting 11 received-key lines not enough validation?

A line can have the wrong length, invalid base64, the wrong decoded size, or values outside the expected field. Even 11 decryptable pairs can recover text that is not a valid 256-bit AES key. The inherited UI removed empty lines before counting, and the decoder did not enforce all these rules. This review added `elgamal.parse_key_file` to check the full format and field range before decryption, and a 32-byte-decode check on the recovered key before it's accepted into state. The fix also clears the earlier incoming key before each attempt, so a later image is never tried against a stale value from a previous file.

## 6. Why keep separate sending buttons if they allow us to generate a different key halfway through?

Separate buttons make it easy to see whether certificate verification, key transport or image encryption failed. Their cost is that the user must keep the outgoing pair consistent. The client still permits another key generation after the encrypted key has been saved -- a combined action could capture one key and produce both outputs together instead, and remains a larger change than this review made. The smaller fix applied here tracks which outputs belong to the current generated key (`_aes_key_exported`, set once the key has been exported or used to encrypt a file) and warns, rather than silently proceeding, when generating a new key would leave an already-sent pair mismatched. It still allows the regeneration, since blocking it outright would make it impossible to recover from a mistaken earlier key.

## 7. Does a local round trip prove the instructor can decrypt our outgoing image?

It proves that our encryptor and decryptor agree for that test. They could still share the same format mistake. Published vectors check selected operations against an independent expected result. The received instructor image provides evidence from another implementation. Confirmation that the instructor recovered our outgoing image would provide evidence for the outgoing direction too; it must be recorded separately when available.
