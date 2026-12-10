# Lab 5 — Setup and Exchange Steps

## Running the Existing Client

Use Python 3 with tkinter available. From the `lab5` directory:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pip install pytest
.venv/bin/python -m crypto_client.main
```

Keep the course-provided `Pre_installed_CA_information.txt` in this directory. Keep your own `keypair.txt` and `config.local.json` here too; both remain gitignored. Use `config.example.json` as the settings template. Never put the private key in the shared repository.

## Receiving the Instructor's Image

1. Download your encrypted key and encrypted image from **Lab 5 from Perk** in the shared Drive.
2. Open the **Lab 4** tab. Select the received key and choose **Decrypt Received Key**.
3. Select the corresponding encrypted image and choose **Decrypt File with AES Key**.
4. The application appends `.dec` to the selected encrypted filename. Check that the result opens as an image, and keep the decrypted image for submission.

The status message no longer includes the recovered key. A malformed key file (wrong line count/length, out-of-range values, or a recovered value that isn't a valid 32-byte key) is rejected with an error and clears any previously recovered key, instead of silently leaving an earlier key active.

## Sending an Image to the Instructor

1. In the **Lab 4** tab, enter `mperkin2` and choose **Get Certificate**. Continue only after verification succeeds.
2. Choose **Generate AES Key**, then **Encrypt Key for Recipient**.
3. Select the image and choose **Encrypt File with AES Key**. Do not generate another AES key between these steps; doing so now shows a warning status and you must regenerate both outgoing files with the new key.
4. The app saves `mperkin2_encrypted_key.txt` in the project directory and `<selected-image>.enc` beside the original image. Rename or copy these to the exchange names needed for the shared folder.
5. Upload the encrypted key and encrypted image to **Lab 5 to perk**. Keep the outgoing image artifacts identified in the README for submission.

Drive transfers are manual. This documentation update does not perform an upload or confirm that the instructor has decrypted the files.

## Tests

Tests without a GUI:

```sh
.venv/bin/python -m pytest crypto_client/ --ignore=crypto_client/tests/test_ui.py --ignore=crypto_client/tests/test_ui_common.py -q
```

The fake-server tests need permission to bind a local loopback socket. In an environment with a working tkinter display, run the UI files separately:

```sh
.venv/bin/python -m pytest crypto_client/tests/test_ui.py -q
.venv/bin/python -m pytest crypto_client/tests/test_ui_common.py -q
```

See [the verification record](results/ROUND_TRIP.md) for checks actually performed during this documentation update.
