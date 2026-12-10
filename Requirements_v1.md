# Lab 5 — Requirements v1

## Overview

This project extends the Lab 4 program so that we can exchange encrypted images with the instructor. The program will decrypt a received AES key using my private El Gamal key, then use the recovered AES key to decrypt the image. It will also generate an AES key, encrypt an image with that key, and encrypt the key using the instructor's verified public key.

We will reuse the Python and tkinter application from Lab 4. The certificate verification and El Gamal format will stay the same. The main work in Lab 5 is using those functions together with AES file encryption and decryption to complete both sides of the exchange.

## Project Requirements

1. The code will be written in Python 3 and will reuse the existing Lab 4 application.
2. The user interface will use tkinter. The Lab 3 AES and HMAC functions must still work, and the interface must provide file selection for the Lab 5 sending and receiving steps.
3. The user will be able to select an El Gamal-encrypted key file received from the instructor.
4. The program will read my private El Gamal key from the local `keypair.txt` file. The private key must not be displayed, logged, sent to the server, or committed to the shared repository.
5. The received key file must contain exactly 11 lines. Each line must contain 12 standard base64 characters representing an 8-byte pair of encrypted values. Every line, including the last, must end with CRLF. Files that do not follow this format must be rejected.
6. For each line, the program will read the first 4 decoded bytes as `sigma` and the next 4 as `y2`, both as big-endian unsigned integers. It will calculate `delta = sigma^a mod p` and `message = delta_inverse * y2 mod p`, where `a` is my private El Gamal key.
7. Each recovered message will be converted back to 4 bytes. Joining the 11 groups in order must produce the 44 ASCII characters of the base64 AES key.
8. Before accepting the recovered key, the program must check that it is valid standard base64 and decodes to exactly 32 bytes. A failed attempt to recover a key must not leave an earlier received key available for decryption.
9. The user will be able to select the instructor's encrypted image. The program will decrypt it locally using the recovered 32-byte AES key and save the decrypted image to a file.
10. AES encryption and decryption will use AES-256-GCM with the existing file format: a 12-byte nonce, followed by the ciphertext, followed by a 16-byte authentication tag. There will be no associated data.
11. If the AES authentication check fails, the program must report that decryption failed. It must not save unauthenticated plaintext as an output image.
12. For the sending side, the user will enter the instructor's Andrew ID. The program will request the certificate using `get_certificate` from `crypto_message_spec_v3.md`.
13. The certificate must pass the Lab 4 checks before its public key is used: the 6-line ASCII and CRLF format, the RSA-PSS signature using SHA-256, MGF1-SHA-256 and a 32-byte salt, the requested username, the course's `p` and `alpha`, and a public key in `1..p-1`. The signature covers lines 1 through 5, including their CRLF endings. The CA information will come from `Pre_installed_CA_information.txt`.
14. If the certificate is missing or any verification check fails, the program must show the reason and must not use that certificate's public key.
15. The program will generate a new random 256-bit AES key locally for the outgoing exchange. It will save the 44-character standard base64 version to a local text file.
16. The program will encrypt that base64 key using the instructor's verified public key. The key text will be divided into 11 groups of 4 ASCII characters, each read as a big-endian unsigned integer.
17. For each group, the program will draw a fresh random value `b` in `1..p-2` and calculate `sigma = alpha^b mod p`, `delta = public_key^b mod p`, and `y2 = delta * message mod p`.
18. The program will save each `(sigma, y2)` pair as two 4-byte big-endian values, base64 encoded to one 12-character line. The output will contain exactly 11 CRLF-terminated lines and no extra text.
19. The user will be able to select an image to encrypt. The program must use the same AES key that it encrypted for the instructor, with a fresh random 12-byte nonce for every file encryption.
20. The outgoing generated AES key and the incoming recovered AES key must be kept separate so that receiving an image does not replace the key being used for the outgoing exchange.
21. Network requests must run outside the tkinter UI thread. Missing files, invalid key files, and failed decryption must produce a clear status message instead of an unhandled exception.
22. Server settings and my username will come from the local `config.local.json` file. This file, the private El Gamal key, and plaintext AES keys must remain outside the shared repository.
23. Verification will include the existing certificate and AES test vectors, an El Gamal round trip with a test key pair, and an image round trip through both key transport and AES encryption. Changing the encrypted image must cause AES authentication to fail.

## Constraints and Important Details

- El Gamal encrypts the 44 ASCII characters of the base64 AES key. AES uses the 32 raw bytes obtained by decoding that text.
- The received key is decrypted with my private El Gamal key. The outgoing key is encrypted with the instructor's verified public key.
- Generating another AES key between encrypting the outgoing key and encrypting the image would produce a mismatched pair. Both outgoing files must be made with the same key.
- The program handles local encryption and decryption. Downloading and uploading the exchange files and submitting the repository are tasks we perform separately.
- The lab handout allows us to extend the existing tab. A third tab is not required.

## Open Questions

1. Should we keep the existing Lab 4 tab name or rename it to show that the same tab is also used for Lab 5?
2. Should the program derive output filenames from the selected input file, or let the user choose where each result is saved?
3. Should we keep the current separate buttons for certificate verification, key generation, key encryption, and image encryption, or combine the outgoing steps to reduce the chance of using different AES keys?
