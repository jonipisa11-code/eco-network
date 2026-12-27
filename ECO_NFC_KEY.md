# ECO NFC KEY — v0.1

**Status:** Android NDEF reader/writer prototype. The physical card has not been inspected or written from this repository. No HUB handshake or EMV payment integration is deployed.

## Purpose

ECO NFC KEY is a physical NFC entry point for the ECO ecosystem. The first prototype uses a phone as an NFC reader/writer and a passive NDEF tag as a launcher/identifier. It keeps three capabilities separate:

1. **ECO KEY:** read a public ECO tag identifier.
2. **ECO PING-PONG:** a future authenticated exchange with an authorized ECO HUB.
3. **ECO PAY:** open a compatible Bitcoin wallet using a Bitcoin URI. POS/EMV payments are a separate future integration.

## v0.1 NDEF layout

The Android prototype writes two NDEF records:

| Order | Record | Payload |
|---|---|---|
| 1 | MIME: `application/vnd.eco.nfc-key` | UTF-8: `ECO-NFC-KEY|1|<UUID>` |
| 2 | URI | `bitcoin:bc1qt0y8e9q85axvtraqvtrj6en8fsrjqxes48t8rj` |

The UUID is a public label, not a secret. The Bitcoin URI contains the public receiving address supplied for this project. No private key, seed phrase, password, access token or signing key is written to the tag.

The app checks that an NDEF tag is writable and has enough capacity. Writing replaces the tag's existing NDEF message. The user must explicitly arm the write operation and confirm the overwrite in the app. Do not write to a tag whose existing data you need to preserve.

## Current behaviour

- Open the Android app and choose **Read NFC card**, then tap a tag.
- The app reads NDEF and looks for the ECO MIME record and a `bitcoin:` URI.
- Choose **Write ECO + Bitcoin to card** only after confirming that the selected tag can be overwritten.
- The app reports an unsupported/non-NDEF tag or a read/write error rather than claiming success.
- The app does not contact the internet, a HUB, a wallet, a bank or a payment terminal in v0.1.

## Trust levels — do not confuse identification with authentication

A basic NDEF sticker/card can be copied. Its UUID and NDEF content can be read and reproduced. Therefore v0.1 only says **“recognized ECO-format tag”**; it must never grant sensitive permissions or prove that the physical card is genuine.

Planned security levels:

- **Level 0 — NDEF marker:** convenient discovery only; cloneable.
- **Level 1 — owner device:** after reading the tag, require local user presence/biometric approval and a device key held in Android Keystore. This authenticates the enrolled phone, not the tag.
- **Level 2 — cryptographic card:** use a tag with an appropriate secure applet/challenge-response capability. The app sends a fresh random challenge and verifies the card's cryptographic response against an enrolled public key. A plain NDEF tag cannot perform this step.

Never use the tag UID or static NDEF UUID as an authentication secret.

## Future ECO PING-PONG contract

The intended exchange is:

1. Phone reads the tag and obtains the public `key_id`.
2. Phone creates a cryptographically random, single-use challenge and sends a scoped PING to an explicitly configured HTTPS HUB endpoint.
3. HUB validates protocol version, timestamp, expiry, nonce uniqueness, registered key status and permission scope.
4. HUB responds with PONG containing the same challenge, a request/correlation ID, timestamp and an Ed25519 signature over the canonical response.
5. Phone verifies the signature against a trusted, pinned ECO HUB public key and checks challenge, expiry and replay state.
6. Only then may the app display **HUB authenticated**. Sensitive actions still require Jonatan's explicit approval.

The public ECO Network documentation currently does not establish a deployed public HUB endpoint or a registered signing key. Therefore the v0.1 app does not send a fake PING or display a fake PONG. A later implementation must add the real endpoint, key rotation/revocation and conformance tests before enabling the handshake.

## Bitcoin and retail payment boundary

The second NDEF record is a `bitcoin:` payment URI containing only the receiving address. A compatible wallet may open it and prefill the recipient; the payer must review and approve the transaction. It does not contain BTC, convert euros to BTC or move funds by itself.

A static URI does not encode a dynamic €5 invoice. A future dynamic request needs a trusted EUR/BTC quote, amount, expiry and invoice/payment verification. Never infer payment completion merely because a wallet opened.

A normal passive NFC tag is not an EMV bank card. Tapping this tag on a conventional payment terminal will not make it pay. Dataphone payments require a separate, properly provisioned payment product/provider and EMV-compatible credentials or hardware. That must remain separate from ECO identity and must not expose wallet private keys.

## Physical validation checklist

Before relying on the card:

- Identify the tag technology and NDEF support using a trusted NFC reader app.
- Read and record its current contents before any overwrite.
- Check writability and available capacity.
- Write the two-record message from the prototype app.
- Read it again and verify both records.
- Test the Bitcoin URI only with a compatible wallet and do not send a transaction during the test.
- Do not claim cryptographic card authentication unless the exact chip and challenge-response protocol have been verified.

## Implementation links

- Android app: [android/eco-nfc-key](android/eco-nfc-key/)
- Android NFC documentation: https://developer.android.com/develop/connectivity/nfc
- Android advanced NFC documentation: https://developer.android.com/develop/connectivity/nfc/advanced-nfc
- Bitcoin payment URI specification (BIP 321): https://github.com/bitcoin/bips/blob/master/bip-0321.mediawiki
- ECO protocol baseline: [ECO_PROTOCOL.md](ECO_PROTOCOL.md)
- ECO security baseline: [ECO_SECURITY.md](ECO_SECURITY.md)

**Governance:** Jonatan retains final authority over enrolment, permissions, payment decisions and changes to private ECO infrastructure.
