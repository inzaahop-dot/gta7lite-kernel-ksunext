# T225 USB Control Center

Android USB-host app for inspecting a Samsung tablet connected to an Android phone (for example, TECNO POVA 5).

## Interface and design

The app uses a compact card-based layout inspired by Material Design, implemented with native Android views so it stays lightweight and Java-based.

## USB detection

- Samsung USB vendor ID (VID 04E8) and connected product ID (PID).
- USB interface classes, subclasses, protocols, endpoint directions and transfer types.
- Likely normal Android file-transfer mode when an MTP/PTP interface is exposed.
- ADB interface detection when USB debugging is enabled and the device exposes it.
- USB attach/detach events while the app is open.

MTP/PTP and ADB descriptors are indicators, not cryptographic proof of the tablet's boot state. Some Android builds expose different USB configurations depending on the selected USB mode.

## ADB actions

The app vendors the Java ADB protocol library **AdbLib** by Cameron Gutman (BSD 3-Clause; see `third_party/AdbLib-LICENSE`) and adapts its socket transport to Android USB bulk endpoints.

Available commands are deliberately limited to:
- `shell:reboot bootloader` — restart the tablet into its bootloader/download path.
- `shell:reboot` — restart Android normally.

Before an action, the app asks for confirmation. Android USB permission and ADB RSA authorization are separate: after the USB permission prompt, the tablet may show an ADB authorization dialog. Accept the key on the tablet to let this app connect. The generated ADB key pair is stored in the app's private internal storage.

The app does not expose an arbitrary shell, run Odin commands, access partitions, write firmware, or flash images. The bootloader action changes the tablet's boot state and may require a manual restart to return to Android.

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
