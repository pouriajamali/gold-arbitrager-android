"""Build input and emulator checks for the networkless Android lifecycle fixture."""

import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import time
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = "com.pouriaquant.goldarb"
ACTIVITY = PACKAGE + "/.MainActivity"
UNKNOWN = "جهت معامله مشخص نیست"
STALE = "قدیمی یا نامعتبر"
FRESH = "دوطرفه با عمق اجرا"
SELL_ONLY = {"فروش ثبت شد؛ خرید متناظر موجود نیست", "چرخه خرید و فروش بسته شد"}


def prepare(destination):
    destination = destination.resolve()
    delivery = (ROOT / ".git" / "delivery").resolve()
    if delivery not in destination.parents or destination.exists():
        raise ValueError("Use a new directory under .git/delivery for the fixture")
    for filename in ("build.gradle.kts", "settings.gradle.kts", "gradle.properties", "gradlew", "gradlew.bat"):
        destination.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / filename, destination / filename)
    shutil.copytree(ROOT / "gradle", destination / "gradle")
    shutil.copytree(ROOT / "app", destination / "app", ignore=shutil.ignore_patterns("build", ".gradle"))
    package_dir = destination / "app/src/main/java/com/pouriaquant/goldarb"
    model = package_dir / "ui/GoldArbViewModel.kt"
    source = model.read_text(encoding="utf-8")
    old = "private val repository: MarketRepository = PublicFeedMarketRepository()"
    if source.count(old) != 1:
        raise ValueError("Default repository binding changed")
    model.write_text(source.replace(old, "private val repository: MarketRepository = com.pouriaquant.goldarb.data.OfflineLifecycleRepository()"), encoding="utf-8")
    shutil.copy2(ROOT / "scripts/fixtures/OfflineLifecycleRepository.kt", package_dir / "data")
    manifest = destination / "app/src/main/AndroidManifest.xml"
    source = manifest.read_text(encoding="utf-8")
    permission = '    <uses-permission android:name="android.permission.INTERNET" />\n'
    if source.count(permission) != 1:
        raise ValueError("Internet permission declaration changed")
    manifest.write_text(source.replace(permission, ""), encoding="utf-8")
    print(destination)


class Emulator:
    def __init__(self, adb, port, serial, avd):
        if not re.fullmatch(r"emulator-\d+", serial) or port == 5037:
            raise ValueError("Use an isolated ADB server and emulator serial")
        self.adb = [adb, "-P", str(port), "-s", serial]
        if self.run("emu", "avd", "name").splitlines()[0] != avd:
            raise ValueError("AVD name does not match")
        self.shell("cmd", "connectivity", "airplane-mode", "enable")
        self.shell("svc", "wifi", "disable")
        self.shell("svc", "data", "disable")
        if self.shell("settings", "get", "global", "airplane_mode_on") != "1":
            raise RuntimeError("Airplane mode is required")

    def run(self, *args, timeout=30):
        return subprocess.run([*self.adb, *map(str, args)], check=True, capture_output=True, timeout=timeout).stdout.decode("utf-8", "replace").strip()

    def shell(self, *args):
        return self.run("shell", *args)

    def nodes(self):
        path = "/data/local/tmp/rasad-lifecycle.xml"
        for _ in range(4):
            result = self.run("shell", "uiautomator", "dump", path, timeout=35)
            if "dumped to:" in result:
                xml = self.run("exec-out", "cat", path)
                return list(ElementTree.fromstring(xml).iter("node"))
            time.sleep(1)
        raise AssertionError("UI Automator did not return the app hierarchy: " + result)

    def find(self, label, attempts=6, scroll=False):
        for _ in range(attempts):
            nodes = self.nodes()
            for node in nodes:
                if label in (node.get("text"), node.get("content-desc")):
                    return node, nodes
            if scroll:
                display = re.findall(r"(\d+)x(\d+)", self.shell("wm", "size"))[-1]
                width, height = map(int, display)
                if self.rotation() in ("1", "3"):
                    width, height = height, width
                self.shell("input", "swipe", width // 2, height * 4 // 5, width // 2, height * 2 // 5, 340)
            time.sleep(0.4)
        raise AssertionError(f"Missing UI label: {label}")

    def tap(self, label):
        node, _ = self.find(label)
        x1, y1, x2, y2 = map(int, re.findall(r"\d+", node.attrib["bounds"]))
        self.shell("input", "tap", (x1 + x2) // 2, (y1 + y2) // 2)

    def rewind(self):
        for node in self.nodes():
            if node.get("content-desc") == "بازگشت به ابتدای صفحه":
                x1, y1, x2, y2 = map(int, re.findall(r"\d+", node.attrib["bounds"]))
                self.shell("input", "tap", (x1 + x2) // 2, (y1 + y2) // 2)
                time.sleep(1)
                return
        display = re.findall(r"(\d+)x(\d+)", self.shell("wm", "size"))[-1]
        width, height = map(int, display)
        if self.rotation() in ("1", "3"):
            width, height = height, width
        for _ in range(5):
            self.shell("input", "swipe", width // 2, height // 3, width // 2, height * 4 // 5, 280)

    def rotation(self):
        result = re.search(r"\bmRotation=(\d) mDeferredRotationPauseCount", self.shell("dumpsys", "window", "displays"))
        if not result:
            raise RuntimeError("Android did not report the display orientation")
        return result.group(1)

    def assert_rotated(self):
        for _ in range(30):
            if self.rotation() in ("1", "3"):
                return
            time.sleep(0.5)
        raise AssertionError("The activity did not rotate to landscape")

    def verify_unknown(self, scroll=False):
        _, nodes = self.find(UNKNOWN, scroll=scroll)
        if SELL_ONLY.intersection(n.get("text") for n in nodes):
            raise AssertionError("An unknown side appeared in a sell or closed-cycle card")

    def alive(self):
        pid = self.shell("pidof", PACKAGE)
        if not pid.isdecimal():
            raise AssertionError("The app process is missing")
        return pid


def verify(args):
    emulator = Emulator(args.adb, args.port, args.serial, args.avd)
    if "package:" + PACKAGE in emulator.shell("pm", "list", "packages", PACKAGE).splitlines():
        raise RuntimeError("Start with a disposable emulator without an installed RASAD app")
    emulator.shell("input", "keyevent", "KEYCODE_WAKEUP")
    emulator.shell("wm", "dismiss-keyguard")
    emulator.shell("input", "keyevent", "82")
    emulator.shell("wm", "fixed-to-user-rotation", "enabled")
    emulator.shell("wm", "user-rotation", "lock", 0)
    emulator.shell("logcat", "-c")
    if "Success" not in emulator.run("install", "-t", args.apk, timeout=120):
        raise AssertionError("Fixture APK install failed")
    try:
        package_info = emulator.shell("dumpsys", "package", PACKAGE)
        if "android.permission.INTERNET" in package_info or "versionName=0.20.8" not in package_info:
            raise AssertionError("Expected the networkless RASAD 0.20.8 fixture")
        emulator.shell("am", "start", "-W", "-n", ACTIVITY)
        emulator.tap("باز کردن منوی اصلی")
        emulator.tap("تتر")
        emulator.verify_unknown(scroll=True)
        emulator.find(FRESH, scroll=True)
        pid = emulator.alive()
        emulator.tap("به‌روزرسانی گزارش سرور")
        emulator.find("قطع ارتباط")
        emulator.find(STALE, scroll=True)
        emulator.shell("wm", "user-rotation", "lock", 1)
        emulator.assert_rotated()
        _, rotated = emulator.find(STALE, scroll=True)
        if not any(node.get("text") == "۱۰۱ تومان" for node in rotated):
            raise AssertionError("The selected synthetic USDT quote did not survive rotation")
        emulator.shell("input", "keyevent", "KEYCODE_HOME")
        for _ in range(15):
            activities = emulator.shell("dumpsys", "activity", "activities")
            resumed = [line for line in activities.splitlines() if "mResumedActivity" in line]
            if resumed and all(PACKAGE not in line for line in resumed):
                break
            time.sleep(0.5)
        else:
            raise AssertionError("The app did not enter the background")
        emulator.shell("am", "start", "-W", "-n", ACTIVITY)
        emulator.find("قطع ارتباط")
        # The retained page can resume at its previous scroll position.
        emulator.rewind()
        emulator.verify_unknown(scroll=True)
        emulator.find(STALE, scroll=True)
        if emulator.alive() != pid or PACKAGE in emulator.shell("logcat", "-b", "crash", "-d"):
            raise AssertionError("The process died or Android logged an app crash")
        result = {"version": "0.20.8", "api": int(emulator.shell("getprop", "ro.build.version.sdk")),
                  "synthetic": True, "internetPermission": False, "airplaneMode": True,
                  "checks": {"initialQuoteDisplayed": True, "outageMarkedPriorQuoteStale": True,
                             "rotatedToLandscape": True, "retainedSelectedMarket": True,
                             "backgroundAndResume": True, "unknownSideStayedUnknown": True,
                             "sameProcessWithoutCrash": True}}
        args.result.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    finally:
        emulator.run("uninstall", PACKAGE)
        emulator.shell("wm", "user-rotation", "lock", 0)
        emulator.shell("wm", "fixed-to-user-rotation", "default")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    build = commands.add_parser("prepare")
    build.add_argument("destination", type=Path)
    test = commands.add_parser("verify")
    test.add_argument("--adb", default="adb")
    test.add_argument("--port", required=True, type=int)
    test.add_argument("--serial", required=True)
    test.add_argument("--avd", required=True)
    test.add_argument("--apk", required=True, type=Path)
    test.add_argument("--result", required=True, type=Path)
    args = parser.parse_args()
    if args.command == "prepare":
        prepare(args.destination)
    else:
        verify(args)


if __name__ == "__main__":
    main()
