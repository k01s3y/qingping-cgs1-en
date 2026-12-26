"""ADB transport. Keep the vendor shell's raw responses out of logs and dialogs."""
from contextlib import suppress
from dataclasses import dataclass
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time

from builder import STOCK_SHA256, MAX_STOCK_SIZE
from .config import Options, SetupError, checked_feeds
from .package import ROOT, loader_hash, digest, assemble, verify_build

BASE = "/data/custom/cgs1-setup"
APP = "/data/bin/SnowApp"
STOCK = BASE + "/stock/SnowApp"
MARKER = "CGS1-USB-SETUP-1"
OK = "__CGS1_OK__"
LOCK = "/tmp/cgs1-setup.lock"
ADB_URL = "https://developer.android.com/tools/releases/platform-tools"


def find_adb():
    exe = "adb.exe" if os.name == "nt" else "adb"
    home = Path(sys.executable).parent if getattr(sys, "frozen", False) else ROOT
    locations = [home / "platform-tools" / exe, home / exe]
    for name in ("ANDROID_HOME", "ANDROID_SDK_ROOT"):
        if os.getenv(name):
            locations.append(Path(os.environ[name]) / "platform-tools" / exe)
    if os.getenv("LOCALAPPDATA"):
        locations.append(Path(os.environ["LOCALAPPDATA"]) / "Android" / "Sdk" / "platform-tools" / exe)
    return next((str(path) for path in locations if path.is_file()), shutil.which(exe))


@dataclass(frozen=True)
class Status:
    installed: str
    managed: bool
    has_backup: bool
    has_key: bool
    has_location: bool
    free_kb: int
    original: str
    original_size: int

    @property
    def modified(self):
        return self.installed != self.original

    @property
    def variant(self):
        return self.original != STOCK_SHA256


class Device:
    def __init__(self, adb=None):
        self.adb = adb or find_adb()
        if not self.adb:
            raise SetupError("ADB not found. Extract Platform Tools next to the installer or select the ADB executable.")
        self.serial = None
        # The device selector must resolve to one USB transport. No network ADB.
        serial = self.run("get-serialno", timeout=12)
        if not re.fullmatch(r"[a-zA-Z0-9._-]{3,128}", serial) or serial == "unknown":
            raise SetupError("Connect one CGS1 via USB and turn on Adbd Debugging.")
        self.serial = serial

    def run(self, *args, timeout=60):
        selector = ["-s", self.serial] if self.serial else ["-d"]
        try:
            result = subprocess.run([self.adb, *selector, *map(str, args)], capture_output=True,
                                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0), timeout=timeout)
        except (OSError, subprocess.TimeoutExpired):
            raise SetupError("ADB did not respond. Check the ADB path and USB connection.") from None
        if result.returncode:
            raise SetupError("Cannot reach the CGS1. Check your cable and Adbd Debugging. Connect only one USB ADB device.")
        return result.stdout.decode("utf-8", "replace").replace("\r", "").strip()

    def shell(self, script, timeout=45):
        # This version of adbd can return exit code zero for a failed shell script.
        answer = self.run("shell", "set -e; " + script + "; echo " + OK, timeout=timeout)
        if not answer.endswith(OK):
            raise SetupError("A device command failed. Check compatibility and try again.")
        return answer[:-len(OK)].strip()

    def _probe(self):
        """Check device ownership and backup identity, without classifying Qt compatibility."""
        try:
            reply = self.shell(
                'test "$(id -u)" = 0; test "$(uname -m)" = armv7l; '
                'test -x /usr/bin/node; test -r /data/etc/setting.ini; '
                'for t in sha256sum tar awk readlink curl flock wc; do command -v "$t" >/dev/null; done; '
                f'test -f {APP}; test ! -L {APP}; '
                f'sha256sum {APP} | cut -d " " -f 1; '
                "df -k /data | awk 'END {print $(NF-2)}'; "
                f'if [ -e {BASE} ] || [ -L {BASE} ]; then test ! -L {BASE}; cat {BASE}/owner; '
                'else echo factory; fi')
            installed, space, owner = reply.splitlines()
            space = int(space)
        except (SetupError, ValueError):
            raise SetupError("Could not verify the CGS1 model, ADB permissions or system layout.") from None
        managed = owner == MARKER
        if owner not in ("factory", MARKER) or not re.fullmatch("[0-9a-f]{64}", installed):
            raise SetupError("Could not identify the installed app. No changes made.")
        try:
            extra = self.shell(
                f"cd /data; for m in ui weather news; do x=custom/cgs1-$m; "
                f'if [ -e "$x" ] || [ -L "$x" ]; then test "{int(managed)}" = 1; '
                f'test "$(readlink "$x")" = "{BASE}/state/$m"; fi; done; '
                f'if [ -e {STOCK} ]; then test -f {STOCK}; test ! -L {STOCK}; '
                f'sha256sum {STOCK} | cut -d " " -f 1; wc -c < {STOCK}; '
                f'else echo none; wc -c < {APP}; fi; '
                f'if [ -f {BASE}/stock/sha256 ]; then cat {BASE}/stock/sha256; else echo legacy; fi; '
                f'for f in key location.json; do if [ -s {BASE}/current/weather/$f ]; '
                'then echo y; else echo n; fi; done')
            backup, size, recorded, key, place = extra.splitlines()
            size = int(size)
        except (SetupError, ValueError):
            raise SetupError("Found unexpected files on the CGS1. Setup will leave them in place.") from None
        saved = backup != "none"
        original = backup if saved else installed
        if saved:
            trusted = STOCK_SHA256 if recorded == "legacy" else recorded
            if not managed or not re.fullmatch("[0-9a-f]{64}", trusted) or original != trusted:
                raise SetupError("The original app backup is missing or damaged.")
            if installed not in (original, loader_hash(original)):
                raise SetupError("The installed app has changed and no longer matches the backup.")
        elif recorded != "legacy" or installed == loader_hash(STOCK_SHA256):
            raise SetupError("No verified backup of the original app was found.")
        if original != STOCK_SHA256 and not (52 <= size <= MAX_STOCK_SIZE):
            raise SetupError("The size of SnowApp does not match supported CGS1 builds. "
                             "The reference firmware is 4.1.8_0287.")
        return Status(installed, managed, saved, key == "y", place == "y", space, original, size)

    def inspect(self):
        info = self._probe()
        if info.variant:
            with tempfile.TemporaryDirectory(prefix="cgs1-check-") as work:
                folder = Path(work)
                self.run("pull", STOCK if info.has_backup else APP, folder / "original")
                verify_build(folder, info.original)
        return info

    def feeds(self):
        if not self.inspect().managed:
            return checked_feeds({})
        f = BASE + "/current/news/feeds.json"
        raw = self.shell(f'if [ -f {f} ]; then head -c 32769 {f}; else echo "{{}}"; fi')
        try:
            return checked_feeds(json.loads(raw))
        except (ValueError, UnicodeError):
            raise SetupError("The device returned an invalid feed list.") from None

    def apply(self, options: Options | None, report):
        """Install/update or restore (None). No credentials in process arguments."""
        report("Checking the app, backup and free space…")
        info = self._probe()
        if options is None:
            if not info.managed or not info.has_backup:
                raise SetupError("No installation with a backup was found on this device.")
        else:
            options.files()
            if options.key and not (options.place or info.has_location):
                raise SetupError("Enter a city, coordinates and UTC offset with your API key.")
            if options.place and not (options.key or info.has_key):
                raise SetupError("Enter a Yandex API key to set up weather for the first time.")
        size_mb = (info.original_size + 1048575) // 1048576
        required = max(7, size_mb + 2) if options is None else max(26, size_mb * 3 + 10)
        if info.free_kb < required * 1024:
            raise SetupError(f"Not enough free space in /data. At least {required} MiB required.")
        with tempfile.TemporaryDirectory(prefix="cgs1-") as work:
            folder = Path(work)
            if options is not None:
                report("Testing compatibility with this CGS1 build on your computer…" if info.variant
                       else "Building the English interface from the original app…")
                self.run("pull", STOCK if info.has_backup else APP, folder / "original")
            bundle, expected = assemble(folder, info.installed, options, original=info.original)
            report("Build complete. Transferring files via USB and verifying SHA-256…" if options is not None
                   else "Sending the restore script to the device…")
            self.transfer(bundle, info, report)
        report("Restarting the device. Keep the USB cable connected…")
        self.reboot_and_check(expected, options is None)
        if options is None:
            self.clean_restored()

    def transfer(self, bundle, info, report):
        # Precreate the destination. Some vendor adbd builds fail on a new path.
        self.shell(f"mkdir {LOCK}")
        prepared = False
        try:
            # The free space may change because archives are being updated.
            check = self._probe()
            if (check.installed, check.managed, check.has_backup, check.original) != (
                    info.installed, info.managed, info.has_backup, info.original):
                raise SetupError("Device state changed. Run Check device again.")
            if not info.managed:
                self.shell(f"umask 077; mkdir -p /data/custom; mkdir {BASE}; echo {MARKER} > {BASE}/owner")
            guard = f'cd {BASE}; test "$(cat owner)" = {MARKER}; '
            self.shell(guard + "umask 077; rm -rf pending; rm -f update.tar; touch update.tar; chmod 600 update.tar")
            prepared = True
            self.run("push", bundle, BASE + "/update.tar", timeout=120)
            self.shell(guard + 'test "$(sha256sum update.tar | cut -d " " -f 1)" = ' + digest(bundle.read_bytes())
                       + "; mkdir -m 700 pending; cd pending; tar -xf ../update.tar; rm -f ../update.tar")
            report("Applying settings and verifying files on the device…")
            try:
                self.shell(guard + "sh pending/apply.sh", timeout=100)
            except SetupError:
                raise SetupError("Could not confirm changes. Check the feeds, USB connection and device status. "
                                 "Retry installation or select Restore original.") from None
        finally:
            with suppress(SetupError):
                if prepared:
                    self.shell(guard + "rm -f update.tar; rm -rf pending")
            with suppress(SetupError):
                self.shell(f"rmdir {LOCK}")

    def reboot_and_check(self, expected, restoring):
        # A RAM-only marker disappears on reboot even if the kernel lacks boot_id.
        token = os.urandom(8).hex()
        flag = "/tmp/cgs1-reboot-" + token
        self.shell(f"touch {flag}")
        with suppress(SetupError):
            self.run("shell", "sync; reboot", timeout=12)
        cmd = (f'test ! -f {flag}; p=$(pidof SnowApp); test -n "$p"; '
               f'test "$(sha256sum /proc/$p/exe | cut -d " " -f 1)" = {expected}; ')
        if not restoring:
            cmd += ("curl -fsS --max-time 4 http://127.0.0.1:8766/weather >/dev/null; "
                    "curl -fsS --max-time 4 http://127.0.0.1:8767/settings >/dev/null; ")
        deadline, previous = time.monotonic() + 120, None
        while time.monotonic() < deadline:
            time.sleep(3)
            try:
                pid = self.shell(cmd + 'echo "$p"', timeout=12)
                if pid.isdigit() and pid == previous:
                    return
                previous = pid
            except SetupError:
                previous = None
        raise SetupError("Files written, but USB startup checks failed. Check the screen and cable. "
                         "Turn on Adbd Debugging and try Check device or Restore original.")

    def clean_restored(self):
        info = self._probe()
        if not (info.managed and info.has_backup and not info.modified):
            raise SetupError("The original app is running. Could not confirm removal of the installation files.")
        self.shell(f'test "$(cat {BASE}/owner)" = {MARKER}; '
                   'for m in ui weather news; do x=/data/custom/cgs1-$m; '
                   f'if [ -L "$x" ]; then test "$(readlink "$x")" = "{BASE}/state/$m"; rm "$x"; fi; done; '
                   f'rm -rf {BASE}; sync')
