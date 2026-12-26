# Building the English CGS1 interface

The Windows installer runs this builder automatically. It reads the owner's original SnowApp on the computer, writes the modified copy to a separate directory and leaves the input untouched. It does not connect to a monitor.

## Compatibility checks

For the reference application from **4.1.8_0287**, the builder checks the file size and SHA-256 digest before using known resource offsets.

For another factory build, [layout.py](layout.py) checks the ARM32 ELF headers, Qt 5 dependencies, CGS1 identifiers and Qt resource tables. It locates the language path, eight QML pages and the embedded English catalog. Offsets and compression can differ. The decoded pages and English catalog must match the reference. These checks constrain which variants the installer will accept. They cannot establish where an application came from or guarantee that a different firmware build will run correctly.

The builder rejects files larger than 8 MiB, missing symbols, ambiguous tables, changed pages and replacements that would exceed the original resource slots. It reads each replacement back and checks the result.

## What changes

Only two QML resources change. `MainPage.qml` adds the news page and banner and lets the weather page load before the stock clock is initialized. `SummaryView.qml` loads the separate Yandex Weather page. The native language menu, guided setup, clocks, unit formatting and embedded translation catalogs stay intact.

The builder produces two files.

| File | Purpose |
| --- | --- |
| `SnowApp` | Locally assembled copy with the two updated pages |
| `launcher.sh` | Starts the services and the UI, checks the app digest and can fall back to the verified original |

When the installer sets the `first-run` marker, the launcher selects English (`4096`) in the application section of `setting.ini`. It removes the marker after saving the change. Later launches leave the native language choice alone. The extra pages always use English.

## Offline verification

Run the following from the repository root in PowerShell, using the original file from your own CGS1. Keep the input and output outside the repository. The files are private and are insufficient for a complete installation without the services and setup scripts.

```powershell
$env:CGS1_STOCK = Read-Host "Path to your original SnowApp"
$out = Join-Path ([System.IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString())
python -B -m builder --source $env:CGS1_STOCK --output-dir $out
python -B -m unittest -v builder.test_builder
```

The build command prints the output checksums. The extended tests expect the reference application from 4.1.8_0287. They check the exact ranges of modified bytes, a simulated 64 KiB shift of the resource tables, incompatible inputs and the two edited pages with `qmllint` if installed. With a POSIX shell and `sha256sum`, the tests also exercise first launch, later language choices and fallback using temporary files and stand-in programs.

When changing the embedded QML, update `QRC_MTIME` in [layout.py](layout.py) to a new fixed Unix timestamp in milliseconds so Qt can invalidate its cache.
