# Waqt 2 · وقت

Prayer times, Adhan reminders and a bilingual Quran reader for Windows and Android.

**[Download Waqt Setup for Windows x64](https://github.com/shirroow/Waqt/releases/latest/download/Waqt-Setup.exe)** · [Release notes](https://github.com/shirroow/Waqt/releases/latest)

**[Download the Android preview APK](https://github.com/shirroow/Waqt/releases/download/v2.2.0/Waqt-Android.apk)** · [Phone preview](Android-Phone.png) · [Quran reader](Android-Reader.png)

![Waqt showing the evening countdown](Waqt.png)

[Morning](Morning.png) · [Night](Night.png) · [Arabic](Arabic.png) · [Calendar](Calendar.png) · [Settings](Settings.png)

## Android preview

Use Android 8 or later with a current Android System WebView. Install the APK, choose English or العربية, select a city and tap **Save and continue**. Qibla is optional and hidden by default. Online timetable checks are optional. The Quran text is bundled for offline reading and audio requires internet.

Allow notifications for reminders. On Android 12 and later, grant alarm access for timed Adhan sound. Android may delay silent reminders without alarm access. Android updates are manual. See [Android build and test notes](android/README.md).

## Windows setup

1. Quit any running copy from the system tray. Run **Waqt-Setup.exe** and open Waqt from Start.
2. Choose English or العربية and select the alerts, Adhan sound and update checks you want.
3. Click the pin to choose a city or enter coordinates and a time zone. The default location is Makkah.

Closing the main window keeps reminders running in the tray. Use **Stop Adhan** on the [prayer alert](Notice.png) or in the tray menu. Right-click the tray icon and choose **Quit** to exit.

## The dashboard

The countdown shows the next prayer in hours, minutes and seconds. The sky changes at Fajr, Asr and Isha in the selected location. After Isha the countdown points to tomorrow’s Fajr. The calendar shows Gregorian and Umm al-Qura dates. Islamic midnight and the final third use the interval between Maghrib and the following Fajr.

**Qibla is hidden by default.** Open Settings, enable **Show Qibla bearing from true north**, and save. This number is the clockwise angle from true north at your chosen location. Waqt cannot tell which direction your laptop is facing.

On Windows, the information icon opens Credits, where you can check the active timetable source, calculation method and time zone.

## القرآن الكريم · Quran

اختر العربية عند التشغيل الأول. اضغط على أيقونة الكتاب لقراءة القرآن كاملًا دون اتصال أو للاستماع إلى تلاوة مشاري العفاسي عبر الإنترنت. يمكنك إيقاف الأذان من التنبيه مباشرة. لإظهار اتجاه القبلة، فعّل الخيار في الإعدادات ثم اضغط على حفظ.

Open the [Quran reader](Quran.png) with the book icon. All 114 surahs are available for offline reading. Search by number or Arabic or English name, then press **Play** to stream Mishary Alafasy via [MP3Quran](https://mp3quran.net/). Continuous play advances through the remaining surahs. Closing the reader stops playback.

## Prayer data and updates

Waqt uses Muslim World League calculations and standard Asr. It checks [Aladhan](https://aladhan.com/prayer-times-api) first, then nine backup services if needed. Online checks send the selected coordinates to the services used. Offline estimates are available without an internet connection. Local mosque schedules and moon sightings may differ.

With updates enabled on Windows, Waqt checks GitHub on launch and every six hours. After the installer download is verified, select **Install update and exit** in Settings.

[Credits and providers](Credits.txt) · [Build instructions](source/build.txt) · [Discord support](https://discord.gg/K3QEmywvnt)

Made with ❤️ for the Muslim community.
