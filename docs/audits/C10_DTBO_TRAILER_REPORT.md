# C10 — DTBO trailer investigation

Date: 2026-12-13
Inputs: decoded DTBO `dtbo.img` (41,632 bytes, SHA-256 `e796b381c63ab3fde925155221517b8625315ce689e639d79d2ba6e9cd9932db`). No alternative DTBO was created; the trailer was not modified.

## 1. DT table and payload

- DT table: magic `0xd7b7ab1e`, `total_size = 37,421`, one entry.
- Entry: offset 64, size 37,357, SHA-256 `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31`. The entry is a FIT (filesystem image table) blob whose magic is `0xd00dfeed`.
- The entry is byte-identical to the repository CI overlay `mt8768t_gta7lite_eur_open_00.dtb` (37,357 bytes, same SHA-256) — payload identity confirmed.
- Entry `id`, `rev`, and `custom[]` fields are all zero; no Samsung SKZ/EUR selection rule was found in the available public sources, so no selection conclusion is made.

## 2. Trailer layout (4,211 bytes, starting at offset 37,421 in `dtbo.img`)

| Offset (in trailer) | Length | Content |
|---:|---:|---|
| 0x000 | 0x203 (515) | cert1 container header (name string `cert1` at 0x00b; magic `0x12345678` at 0x2b; padding) |
| 0x203 | 0x6ad (1,709) | cert1 DER: `30 82 06 a9 ...` |
| 0x8b0 | 0x203 (515) | cert2 container header (name `cert2`; magic `0x12345678` at 0x8db) |
| 0xab3 | 0x3bd (957) | cert2 DER: `30 82 03 b9 ...` |
| 0xe73 | 0x100 (256) | SignerVer02 metadata block (name `SignerVer02`, serial tag `96147655R`, `T225XXSBEYE4`, date `20250513164600`, key id `SM-T225_EUR_XX_MKEY0`, slot tag `SRPTL16A011` ×2, `usr\0frp\0mrk\0dtbo.img\0`) |
| 0xf73 | 0x100 (256) | signature block (opaque, 256 bytes) |

- Trailer total: 4,211 bytes; trailer SHA-256 `e8a71fa3f22eda0defcc70693a3f940a3183b71c544d67a62eb5275f5a27c5bf`.
- cert1 DER SHA-256 `d2b7615e4863d6072b53a16162f92e41c3cc37c94867acb9d173b25ab4cbbb3c`; cert2 DER SHA-256 `317f3f7e25d1061bbbf8f76a6d4c427e9eb9b1f0e1e8444c8798261e4e4d3d08`.
- 3 bytes (0x0e70..0x0e73) of zero padding separate the cert section from the SignerVer02 block.

## 3. Certificate analysis (static only)

Both certs are X.509 v3 certificates, `sha256WithRSAEncryption`, serial `8DCC21F6BCC0525C` (both), validity 2015-06-04 to 2035-06-04, subject/issuer `C=AU, ST=Some-State, O=Mediatek`, and carry custom MediaTek OIDs (`2.16.886.2454.*`). They are not Samsung production certificates; their keys are not a Samsung trust anchor.

## 4. Signature verification — NOT performed / failed

- No public Samsung/MTK `SignerVer02` specification or verifier was found in the available public sources.
- RSA-2048 candidates (cert1/cert2 public keys) were tested with SHA-256 and SHA-1, PKCS#1 v1.5, over plausible message ranges (declared DT table, trailer before signature, signer metadata block, combinations). All failed; none produced a valid PKCS#1 v1.5 block.
- The boot and recovery images carry a structurally identical 528-byte trailer (`SEANDROIDENFORCE` magic + 256-byte SignerVer02 metadata + 256-byte signature) but contain no cert chunks; their signature could not be tested without an external key.
- **Conclusion: the trailer signature is unvalidated.** No claim of validity is made.

## 5. Cross-image evidence

- The boot and recovery images have the same SignerVer02 metadata strings (`SignerVer02`, `96147655R`, `T225XXSBEYE4`, date `20250513164600`, `SM-T225_EUR_XX_MKEY0`, `SRPTL16A011`, and the component name `boot.img` / `recovery.img`), confirming the trailer family is the same, but the boot/recovery signatures are also unverified.

## Result

**BLOCKED (trailer signature and selection).**
