Waqt for Windows • 2.2.0

Quit older versions from the system tray, run Waqt-Setup.exe and open Waqt from Start. Use the pin icon to choose a city. 
Select a result or enter coordinates and select the matching time zone. The clock follows the chosen location. Preferences are saved in %APPDATA%\Waqt.json.

Closing the window keeps reminders running in the system tray. Right-click the icon to quit. Enable sign-in launch in Settings to open in the tray. Waqt shows its own desktop notification with a Stop Adhan button. Keep Waqt running in the tray to receive it. Audio plays locally when notifications and Adhan sound are both enabled. Preview, stop or choose a PCM WAV under Settings. Stop playback from the tray menu. The same recording plays for all five prayers.

Timekeeping
Waqt uses the Muslim World League calculation method and standard Asr. It requests the previous, current and next date from Aladhan, then IslamCave, SITP, PrayCalc, Niyyara, UmmahAPI, QuranGallery, GlianaLabs, Zikr e Quran and Azan Quran ET in order until a complete timetable is available. The services receive the selected coordinates, date and time zone. Refresh runs hourly, on date or location change, and every five minutes while on backup. Without network access it starts with PrayTimes estimates or keeps the last working timetable for the same day and place. Polar locations may lack usable timings. Follow local guidance where calculations differ.
Islamic midnight and the final third divide the interval from Maghrib to next Fajr. The calendar uses civil dates with Umm al-Qura conversion. Verse of the day rotates through 14 Arabic verses with English renderings. Waqt checks github.com/shirroow/Waqt on startup and every six hours when enabled. The updater verifies the repository ID and the GitHub SHA-256 digest for Waqt-Setup.exe. Choose Install update and exit in Settings to start the verified installer. Morning starts at Fajr, evening at Asr and night at Isha. Click the opening animation to skip it.

Credits
Aladhan https://aladhan.com/prayer-times-api
Powered by IslamCave https://islamcave.com
SITP https://sitp.app/en/docs
PrayTimes by Hamid Zarrabi-Zadeh and Python contributors https://pypi.org/project/praytimes/2.3.2/
City list adapted from GeoNames https://www.geonames.org/ via geonamescache 3.0.2. Fields selected and labels combined. CC BY 4.0 https://creativecommons.org/licenses/by/4.0/
HijriDate 2.7.0 https://pypi.org/project/hijridate/
IANA time zones via tzdata 2026.6 https://www.iana.org/time-zones
Python 3.12 https://www.python.org/
PyInstaller 6.21 https://pyinstaller.org/
Qt and PySide6 6.11.1, The Qt Company and contributors, dynamically linked under LGPLv3. Sources at https://download.qt.io/archive/qt/ and https://download.qt.io/official_releases/QtForPython/
Users may modify, replace and debug the LGPL components. Application source and build recipe included.
Support quote is original to Waqt. Address labels were supplied by the project owner and have not been verified.


Adhan recording by Adam-synagda, CC0 public domain dedication, converted to mono WAV with FFmpeg.
https://commons.wikimedia.org/wiki/File:Beautiful_adhan.ogg
https://creativecommons.org/publicdomain/zero/1.0/
PrayCalc https://praycalc.org/features/api
Niyyara https://niyyara.com/widget/
UmmahAPI https://ummahapi.com/prayer-times-api
QuranGallery https://qurangallery.com/prayer/developers
GlianaLabs https://ai.glianalabs.com/id/api/jadwal-sholat
Zikr e Quran https://zikrequran.com/api-docs
Azan Quran ET https://azan.quran.et/


First launch
Choose English or العربية. Notifications, Adhan sound and automatic update checks are opt-in. Switch languages in Settings, then quit from the tray and reopen.

Quran
Select the open book. Search by surah number or by Arabic or English name. Select a surah and press Play. Continuous play starts enabled. Close the reader to stop playback. An audible prayer alert pauses recitation. Resume with Play.
All 114 surahs and 6,236 Arabic verses are available for offline reading. Audio streams over the internet from MP3Quran when you press Play.
Recitation by Mishary Alafasy, Hafs, via https://mp3quran.net/
Arabic Quran text from https://alquran.cloud/ (quran-uthmani), with credit to the Tanzil Project https://tanzil.net/ . Text is retained as supplied in quran.json.
Amiri Quran by the Amiri Quran Project Authors, SIL OFL 1.1. See _internal/Amiri-LICENSE.txt.


Qibla is optional. Enable Show Qibla bearing from true north in Settings. This is a calculated bearing, not a live device heading. Select Credits for the active timing source, calculation method and time zone.
