# Applied Cryptography — Lab 5

Lab 5 extends the Lab 4 client to exchange an encrypted AES key and image with the instructor. The existing **Lab 4** tab handles both directions.

## Submission Results

| File | Result |
|---|---|
| [Received image](from_perk/mdeku_mperkin2_image.jpg) | Image recovered from the instructor's encrypted key and image. |
| [Outgoing original image](to_perk/image.png) | Original image chosen for the instructor. |
| [Outgoing encrypted image](to_perk/mperkin2_mdeku_image.png.enc) | AES-GCM ciphertext for the outgoing exchange. |
| [Verification record](results/ROUND_TRIP.md) | Fresh checks, test results and limits of the evidence. |

The exchange key files remain local and gitignored. The handout directs us to transfer the encrypted key and image through the shared Drive.

## Supporting Files

- [Requirements v1](Requirements_v1.md) — scope in our established requirements style.
- [Requirements v2](requirements_v2.md) — decisions, detailed rules and remaining implementation gaps.
- [Design v1](design_v1.md) — how the existing client supports the exchange.
- [Interrogation](interrogation.md) — design questions and answers.
- [Setup and exchange steps](SETUP.md) — running the program, using the existing controls and testing.
- [Lab handout](Lab%205.pdf) and [message specification](crypto_message_spec_v3.md).
- [Source and tests](crypto_client/).

The Lab 5 documents were rewritten with AI assistance after the inherited implementation and exchange artifacts existed. The existing Git history retains that chronology.
