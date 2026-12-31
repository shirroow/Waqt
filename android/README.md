# Waqt for Android

This preview targets API 35 and supports Android 8 or later with a current Android System WebView. The interface runs from bundled local assets. The activity supplies prayer times and settings to the local page. Android schedules reminders through AlarmManager.

## Build on Windows x64

Use Python 3.12. From this directory in PowerShell, run

```powershell
python -m pip install --target tools jdk4py==25.0.5.1
Push-Location tools
python get.py
Pop-Location
python build.py
```

The helper downloads the Android 35 platform, aapt2, D8, apksig and Eclipse compiler. The build shares Quran text, the font, city data and the Adhan recording with the Windows source directory. APK output goes into the repository's outputs directory.

A first local build creates a new signing identity in the ignored private directory. Keep it confidential and backed up. A build signed with another identity cannot update an existing installation. Never commit signing keys or passwords.

## Test notes

The v2.2.0 preview was installed and upgraded on an Android API 32 emulator. The offline dashboard, Hijri date, online Al-Fatihah playback and registration of a reminder with Android were checked. Actual alarm delivery and device-specific battery management need physical-device testing. The app uses online times only if enabled. With online checks off, prayer times are local estimates. Verify against the local mosque.

The desktop update feed does not install Android packages. Obtain Android updates manually from [Releases](https://github.com/shirroow/Waqt/releases).
