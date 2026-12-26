# Components and credits

Qingping CGS1 and SnowApp belong to their respective owners. This is an independent project. The installer uses the monitor owner's copy of SnowApp to build the interface locally. Keep device backups, extracted catalogs, original and modified executables out of public releases.

- [sax-js](https://github.com/isaacs/sax-js) 1.4.1 parses XML. See its [ISC and MIT licenses](news/vendor/LICENSE.sax-js) and [provenance and checksums](news/vendor/sax-provenance.json).
- [certifi](https://github.com/certifi/python-certifi) supplies Mozilla's public root certificates under the [MPL 2.0](https://www.mozilla.org/MPL/2.0/). The installer copies the unchanged `cacert.pem` to the monitor.
- The Windows build uses [Python](https://docs.python.org/3/license.html), [Tcl/Tk](https://www.tcl-lang.org/software/tcltk/license.html) and [PyInstaller](https://pyinstaller.org/en/stable/license.html). The bundled notices are in the installer's `notices` directory.
- Install [Android SDK Platform Tools](https://developer.android.com/tools/releases/platform-tools) separately. The installer does not bundle them.
- [Yandex Weather](https://yandex.ru/dev/weather/doc/ru/) supplies forecasts and icons using the owner's API key. News content comes from the respective publishers. The distribution excludes the monitor's cached data.
- Thanks to [Liudon/qingping-cgs1](https://github.com/Liudon/qingping-cgs1) for documenting the monitor's Qt resources.

These notices cover the dependencies. The repository owner determines the distribution terms for the project's own code.
