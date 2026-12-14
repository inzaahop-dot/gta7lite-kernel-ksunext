# C11 — SignerVer02 research

Date: 2026-12-13
Target: SM-T225 / gta7lite, firmware T225XXSBEYE4.

## Scope and method

A search for a public Samsung/MTK `SignerVer02` specification was attempted during C11. The search was **unavailable** in this environment (web search tool error). Therefore no conclusion of "no public specification exists" is made; only "no specification was found in the available public sources" is claimed.

## DTBO trailer (4,211 bytes, offset 37,421 in `dtbo.img`)

| Offset (in trailer) | Length | Content |
|---|---:|---|
| 0x000 | 0x203 (515) | cert1 container header (name string `cert1` at 0x00b; magic `0x12345678` at 0x2b) |
| 0x203 | 0x6ad (1,709) | cert1 DER: `30 82 06 a9 ...` |
| 0x8b0 | 0x203 (515) | cert2 container header (name `cert2`; magic `0x12345678` at 0x8db) |
| 0xab3 | 0x3bd (957) | cert2 DER: `30 82 03 b9 ...` |
| 0xe73 | 0x100 (256) | SignerVer02 metadata block |
| 0xf73 | 0x100 (256) | signature block (opaque, 256 bytes) |

- Trailer total: 4,211 bytes. Trailer SHA-256: `e8a71fa3f22eda0defcc70693a3f940a3183b71c544d67a62eb5275f5a27c5bf`.
- cert1 DER SHA-256: `d2b7615e4863d6072b53a16162f92e41c3cc37c94867acb9d173b25ab4cbbb3c`.
- cert2 DER SHA-256: `317f3f7e25d1061bbbf8f76a6d4c427e9eb9b1f0e1e8444c8798261e4e4d3d08`.

## SignerVer02 metadata block (256 bytes)

Observed strings (common to the DTBO trailer, the boot trailer and the recovery trailer):

- Name `SignerVer02`
- Serial tag `96147655R`
- Component `T225XXSBEYE4`
- Date `20250513164600`
- Key id `SM-T225_EUR_XX_MKEY0`
- Slot tag `SRPTL16A011` (×2)
- Component name: `usr\0frp\0mrk\0dtbo.img\0` in the DTBO trailer; `boot.img` / `recovery.img` in the image trailers

## Certificates

Both certs are X.509 v3 certificates, `sha256WithRSAEncryption`, serial `8DCC21F6BCC0525C` (both), validity 2015-06-04 to 2035-06-04, subject/issuer `C=AU, ST=Some-State, O=Mediatek`, and carry custom MediaTek OIDs (`2.16.886.2454.*`).

## Signature verification attempts

RSA-2048 candidates (cert1/cert2 public keys) were tested with SHA-256 and SHA-1, PKCS#1 v1.5, over plausible message ranges (declared DT table, trailer before signature, signer metadata block, combinations). All attempts failed; none produced a valid PKCS#1 v1.5 block.

## Boot/recovery image trailers

The boot and recovery images carry a structurally identical 528-byte trailer: 16-byte `SEANDROIDENFORCE` magic + 256-byte SignerVer02 metadata block + 256-byte signature. Their signatures could not be tested without an external key.

## Result

**BLOCKED (SignerVer02 specification research; trailer signature unvalidated).**
