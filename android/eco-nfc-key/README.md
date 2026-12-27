# ECO NFC KEY — Android prototype

This is the v0.1 Android NDEF reader/writer for the ECO NFC KEY project.

## What it does

- Reads NDEF records from a compatible NFC tag.
- Recognizes the public ECO MIME record `application/vnd.eco.nfc-key`.
- Detects a `bitcoin:` URI.
- Can write a new public ECO UUID and the receiving Bitcoin URI after an explicit overwrite confirmation.
- Checks whether the tag is NDEF-writable and whether its capacity is sufficient.

## What it does not do

- It does not authenticate a generic NFC tag. Static NDEF data can be copied.
- It does not connect to ECO HUB or claim a PING/PONG response. No public HUB endpoint/signing key is configured in ECO Network yet.
- It does not authorize ECO actions, unlock accounts or store secrets.
- It does not send Bitcoin, hold funds, calculate a live EUR/BTC amount or pay an EMV dataphone.

Read the parent [ECO NFC KEY specification](../../ECO_NFC_KEY.md) before using the writer.

## Build

Requirements: JDK 17, Android SDK Platform 35, Android Gradle Plugin 8.7.3 and Gradle 8.9.

From this directory:

```bash
gradle --no-daemon :app:testDebugUnitTest :app:assembleDebug
```

The debug APK is written to:

```
app/build/outputs/apk/debug/app-debug.apk
```

The repository workflow also builds the app and uploads the debug APK as a GitHub Actions artifact.

## Use

1. Install the debug APK on an Android phone with NFC.
2. Enable NFC in Android settings and open ECO NFC KEY.
3. Select **Leer tarjeta NFC** and tap the tag to inspect it.
4. Only when you are ready to erase the tag's old NDEF content, select **Grabar ECO KEY + Bitcoin**, review the UUID/address and confirm.
5. Tap the intended tag once.
6. Select **Leer tarjeta NFC** and scan again to verify the two written records.

The phone must support NFC reader mode. The physical tag must expose writable NDEF storage and enough capacity. The app intentionally refuses unsupported, read-only or undersized tags.
