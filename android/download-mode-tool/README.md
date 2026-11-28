# T225 USB Control Center

Android USB-host app for inspecting a Samsung tablet connected to an Android phone (for example, TECNO POVA 5).

## Interface and design

The app uses a compact card-based layout inspired by Material Design, implemented with native Android views so it stays lightweight and Java-based.

## Appearance

- Persistent light/dark theme switch on the main screen. The selected theme is remembered between app launches.

## USB detection

- Samsung USB vendor ID (VID 04E8) and connected product ID (PID).
- USB interface classes, subclasses, protocols, endpoint directions and transfer types.
- Likely normal Android file-transfer mode when an MTP/PTP interface is exposed.
- ADB interface detection when USB debugging is enabled and the device exposes it.
- USB attach/detach events while the app is open.

MTP/PTP and ADB descriptors are indicators, not cryptographic proof of the tablet's boot state. Some Android builds expose different USB configurations depending on the selected USB mode.

## ADB terminal and authorization

The ADB screen provides a separate **Connect / RSA authorization** action and an ADB shell command field. The first connection triggers Android's normal RSA trust dialog; the generated key pair is retained in the app's private storage. USB permission and ADB RSA trust are separate steps.

Shell commands are sent through the standard `shell:` ADB service and run as Android's `shell` user. The app does not automatically invoke `su`. Commands can still change device settings or data, so only enter commands you understand.

The app vendors the Java ADB protocol library **AdbLib** by Cameron Gutman (BSD 3-Clause; see `third_party/AdbLib-LICENSE`) and adapts its socket transport to Android USB bulk endpoints.

The app also provides confirmation-protected reboot actions. Shell access is intended for ordinary diagnostic and maintenance commands; it is not root and does not provide an automatic `su` bridge.

## Fastboot and Samsung Download Mode

A read-only Fastboot client detects the standard Fastboot USB interface and requests only `getvar:version`, `getvar:product`, and `getvar:unlocked`. It does not expose flashing, erase, unlock, or partition-write commands.

Samsung Download Mode High Speed is not Fastboot. Samsung uses the Odin/Loke protocol, which is not interchangeable with ADB or Fastboot.

The app first performs passive USB descriptor inspection. A separate, confirmation-protected **ODIN → LOKE handshake test** is restricted to the SM-T225 USB ID `04E8:685D`. It sends exactly four ASCII bytes (`ODIN`) and reads the four-byte reply (`LOKE`). It does not begin an Odin session, request the PIT, send partition commands, transfer firmware, or write device storage. A successful handshake confirms only the initial protocol response; it does not establish support for later Odin operations.

No firmware flashing, PIT modification, erase, unlock, or partition-write feature is implemented.

## Build requirements

The project uses Android Gradle Plugin 8.7.3 and Java 17. The CI workflow uses Gradle 8.9.

Install these components for a local build:

1. JDK 17.
2. Gradle 8.9.
3. Android SDK Command-line Tools.
4. Android SDK Platform 35.
5. Android SDK Build-Tools 35.0.0.
6. Android SDK Platform-Tools (recommended; not required by the Gradle compile task itself).

Set `ANDROID_SDK_ROOT` to the Android SDK directory, accept the SDK licences, then install the packages:

```sh
sdkmanager --licenses
sdkmanager "platform-tools" "platforms;android-35" "build-tools;35.0.0"
```

Build from this directory:

```sh
gradle --no-daemon assembleDebug
```

APK output:

`app/build/outputs/apk/debug/app-debug.apk`

## CI build

GitHub Actions installs Temurin JDK 17, Gradle 8.9, Android SDK command-line tools, Platform 35 and Build-Tools 35.0.0, then runs `assembleDebug` and uploads the debug APK as an artifact.
