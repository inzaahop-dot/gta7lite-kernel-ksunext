# T225 USB Diagnostic Tool

Read-only Android USB host app for inspecting a Samsung tablet connected to an Android phone (for example, TECNO POVA 5).

## What it detects

- Samsung USB vendor ID (VID 04E8) and the connected product ID (PID).
- USB interface classes, subclasses, protocols, endpoint directions and transfer types.
- Likely normal Android file-transfer mode when an MTP/PTP interface is exposed.
- An ADB interface when USB debugging is enabled and the device exposes it.
- USB attach/detach events while the app is open.

MTP/PTP or ADB descriptors are indicators, not cryptographic proof of the tablet's boot state. Some Android builds expose different USB configurations depending on the selected USB mode. If the tablet is set to charge-only, no USB device may be enumerated.

## Safety boundary

This version is diagnostics-only. It does not execute ADB commands, speak the Odin protocol, access partitions, change device state, or flash firmware. USB permission only grants this app access to the enumerated USB device; it is not ADB authorization.

## Build requirements

The project uses Android Gradle Plugin 8.7.3 and Java 17. The CI workflow uses Gradle 8.9.

Install these components for a local build:

1. JDK 17.
2. Gradle 8.9.
3. Android SDK Command-line Tools.
4. Android SDK Platform 35.
5. Android SDK Build-Tools 35.0.0.
6. Android SDK Platform-Tools (recommended; not required by the Gradle compile task itself).

No third-party Android libraries are currently used.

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
