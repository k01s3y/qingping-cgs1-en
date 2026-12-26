# Qingping Air Monitor CGS1 · English edition

Add a **48-hour Yandex Weather forecast**, a **news reader** and **CVE alerts** to the Qingping Air Monitor CGS1. The Windows installer updates the interface over USB. Once set up, the monitor gets weather and news over its own Wi-Fi connection.

[Download the Windows installer](https://github.com/k01s3y/qingping-cgs1-en/releases) · [Check compatibility](#compatibility) · [Install on Windows](#install-on-windows) · [Russian edition](https://github.com/k01s3y/qingping-cgs1-ru)

## On the screen

| Yandex Weather | Air quality | Settings |
| :---: | :---: | :---: |
| [![Hourly forecast, temperature and wind](docs/screenshots/weather.png)](docs/screenshots/weather.png) | [![PM2.5, tVOC, CO₂, humidity and temperature](docs/screenshots/air.png)](docs/screenshots/air.png) | [![CGS1 settings in English](docs/screenshots/settings.png)](docs/screenshots/settings.png) |
| **News and notifications** | **Article reader** | **Security** |
| [![Feed headlines and banner filters](docs/screenshots/news.png)](docs/screenshots/news.png) | [![Reading an article on the monitor](docs/screenshots/reader.png)](docs/screenshots/reader.png) | [![Sample CVEs with CVSS scores](docs/screenshots/security.png)](docs/screenshots/security.png) |

Select a preview to see it at 720 × 720. These desktop Qt previews use sample readings, weather, articles and fictional CVE identifiers. Fonts and spacing can vary on the device.

## Compatibility

Check the label on the monitor. **Only model CGS1 is supported.** The Air Monitor Lite and Air Monitor 2 use different hardware.

The CGS1 appears under several names.

| Reference | Model name |
| --- | --- |
| [Qingping declaration](https://qingping.co/static/media/snow_eu_doc.pdf#page=5) | Qingping Air Monitor CGS1 |
| [FCC documentation](https://fcc.report/FCC-ID/2AQ3F-CGS1/4025937.pdf#page=4) | ClearGrass Air Monitor CGS1 |
| [Retail listing](https://www.iq-mi.ru/catalog/ryukzaki_chemodany_i_instrumenty/umnyy_dom/1993/) | Xiaomi Mijia ClearGrass Air Detector CGS1 |
| [iXBT review](https://www.ixbt.com/live/chome/monitor-kachestva-vozduha-xiaomi-cleargrass-cgs1-obzor-vozmozhnosti-podklyuchenie-v-home-assistant.html) | Xiaomi ClearGrass CGS1, ClearGrass Qingping S1 |
| [4PDA](https://4pda.to/forum/index.php?showtopic=1095525) and [Jeedom](https://community.jeedom.com/t/qingping-air-monitor-cleargrass-s1-cgs1/40390) | Xiaomi Qingping Air Monitor CGS1, ClearGrass S1 |
| [Chinese listing](https://best.pconline.com.cn/yuanchuang/6530536.html) | 青萍空气检测仪 CGS1 |

**Which firmware builds work?** The reference is `4.1.8_0287`. Support for other compatible CGS1 builds is experimental. Select **Check device** for a read-only check. If the stock app differs from the reference, the installer copies it to a temporary directory on the PC and attempts a local build. The check makes no changes to the monitor and does not reboot it.

The installer can handle different resource locations if the required Qt pages and English catalog match. It stops before writing to the monitor if the layout is incompatible, files are missing or an edit is too large.

**This is a pre-release.** Installation, updates and restore have been tested in a simulator using the original app from `4.1.8_0287` and modified test copies. This English release has yet to be verified on a physical monitor or another factory firmware. A successful local build checks resource compatibility only.

## Features

| Feature | How it works |
| --- | --- |
| Weather | Current conditions, feels-like temperature, wind and hourly icons for Today and Tomorrow |
| Language | Starts in English and retains the native English, Simplified Chinese and Traditional Chinese options. Weather and news controls stay in English. |
| News | TASS, RBC and Interfax, checked every minute |
| Security | NVD and CISA Known Exploited Vulnerabilities, checked every 30 minutes |
| Custom feeds | Up to eight extra RSS or Atom feeds. Each built-in source can be switched off. |
| Reader | Up to 48 hours of history. Tap a headline to see the full text or summary supplied by the feed. |
| Banners | Three-second alerts. Tap to read or swipe to dismiss. Choose All, News, Security or Off. |

**For English headlines**, open **Feeds**, deselect the three Russian news outlets and add your preferred English RSS or Atom feeds. The defaults match the Russian edition. Articles stay in the publisher’s language.

## Install on Windows

1. Download **`CGS1-Setup-EN.exe`** from [Releases](https://github.com/k01s3y/qingping-cgs1-en/releases). Python is bundled. If you need ADB, download [Android SDK Platform Tools for Windows](https://developer.android.com/tools/releases/platform-tools) and extract the `platform-tools` folder next to the installer. You can also select `adb.exe` under **Connection & restore**.
2. On the monitor, open **Settings → About** and tap the device name seven times. Turn on **Enable debug mode** and **Adbd Debugging**. Connect only one ADB device. Use a USB data cable and keep the power stable.
3. Run the installer and select **Check device**. Installation needs at least 26 MiB free in `/data`. The exact requirement depends on the stock application size.
4. For weather, enter your [Yandex Weather API key for Smart Home](https://yandex.ru/pogoda/b2b/console/smarthome), city name, latitude, longitude and UTC offset under **Yandex Weather**. The coordinates determine the forecast. The city name is a label. Decimal points and commas both work. Update the offset manually when daylight saving time changes. You can leave all fields empty to skip weather for now.
5. Under **Feeds**, pick your sources. Each custom feed needs a name, a direct public HTTPS URL and a topic. Use URLs without passwords or tokens. Skip this step to keep the defaults.
6. Select **Install / update** once. Leave the USB cable connected through the reboot and verification. Check the language, swipe between pages and confirm the readings update. Enable Wi-Fi on the monitor for online features. Turn off debugging when you finish.

The installer checks that the app starts and that both local services respond. The monitor validates the key with Yandex when it requests weather. The first forecast may take a little while. Up to five requests run between midnight and 06:00 and up to 25 during the rest of the day. Missed requests are skipped. The first news refresh after a restart is silent.

[Weather settings and limits](weather/README.md) · [Feeds, history and banners](news/README.md)

## Updates and restore

**Updating or switching from the Russian USB installer.** Use **Install / update**. On a managed Russian installation the English edition reuses the factory backup and selects English once. Later updates keep the selected stock language. Leave weather fields blank to keep saved credentials and location. You can replace just the key. To change the location, enter the city, both coordinates and the UTC offset together.

**Editing feeds.** Choose **Load from device** before editing an existing list. Saving an edited list replaces the whole list. **Reset to defaults** selects the five built-in sources. Updates preserve the weather request history and banner preferences.

**Restoring the original.** Select **Connection & restore → Restore original**. The installer restores the original app and language, reboots, verifies startup and removes the modification’s data, including the saved key, feeds and archive. Wi-Fi and sensor settings remain intact. Restore the original app before installing a factory firmware update.

**If setup is interrupted**, keep the monitor powered and wait for it to start. Re-enable debugging and check the connection. You may need to reboot once before retrying setup or restore. If the backup is damaged or the monitor has an unrelated modification, setup will stop. Use the original recovery procedure for earlier manual modifications. Keep the backup directory in place.

## What changes on the monitor

The installer [builds a local copy](builder/README.md) of SnowApp using the owner's device. Only the main carousel and summary page change inside the application. The original catalogs, language menu, operating system, bootloader and sensor firmware stay intact. The repository excludes SnowApp and its language files.

The installer saves the original app and its SHA-256 digest in `/data/custom/cgs1-setup/stock`. Updates and restore verify the backup against this digest. Setup verifies the transfer, unpacks the new files in a separate directory and switches a link to activate them. If the modified app fails its integrity check, the launcher attempts to start the verified original.

**Privacy.** The API key is masked in the installer, transferred in a temporary USB package and stored on the monitor as plain text with permissions `0600`. A device administrator can read it. Setup removes the temporary package on normal completion and keeps the key out of logs, source and command arguments. The monitor sends the key and coordinates to Yandex over HTTPS and contacts feed publishers directly. Keep device dumps, settings and the contents of `/data` out of public bug reports.

## Run from source

Use Python 3.11 with Tk and ADB. Node.js on the PC is only needed for tests. The monitor uses its own Node.js runtime.

```powershell
python -m pip install -r requirements.txt
python -B setup_cgs1.py
```

## Test and build

```powershell
python -m pip install -r requirements-build.txt
python -B tools/check.py
python -B tools/release.py --windows
```

The `dist` directory contains the installer, source ZIP and `SHA256SUMS.txt`. The build uses a fresh temporary directory and a [public file list](tools/public-files.txt). Keep private files out of that list. Omit `--windows` to build just the source ZIP. To verify the downloaded EXE, run `Get-FileHash .\CGS1-Setup-EN.exe -Algorithm SHA256` in PowerShell and compare the result with the release checksum.

Run the POSIX tests on Linux or WSL with `/usr/bin/node` installed. For extended checks, set `CGS1_STOCK` to your own reference SnowApp outside the repository. The tests use no real device or external APIs. See the [builder guide](builder/README.md).

GitHub Actions runs checks, builds the EXE and stores the artifacts. Pushing a version tag such as `v1.0.0-rc.2` prepares a draft release for review. The workflow needs no Yandex key.

[Third-party components and credits](THIRD_PARTY.md)
