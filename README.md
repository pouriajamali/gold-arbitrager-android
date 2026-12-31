# RASAD for Android

RASAD is a Persian, right-to-left dashboard for researchers reviewing arbitrage signals in gold, silver, copper, and USDT. It displays server reports and paper trades. A separate screen shows relative-value research for 13 gold ETF pairs. The Android app does not submit real orders.

Developed and maintained by [Pouria Jamali](https://github.com/pouriajamali). [Rights and reuse](RIGHTS.md) · [Contributing](CONTRIBUTING.md) · [Report a security issue privately](SECURITY.md)

## Version 0.20.8

The selected market survives screen rotation. On return to the foreground, the app refreshes the report and rechecks visible timestamps. A retained price is marked stale or invalid after the feed becomes unavailable or the quote exceeds its freshness window. Where a quote has no usable observation time, the app shows that uncertainty. An unrecognized paper-trade side remains explicitly unknown in the summary and history.

```mermaid
flowchart LR
    Report["Market report"] --> Quote["Check quote time and feed status"]
    Quote --> Current["Current quote"]
    Quote --> Last["Retained quote with a stale label"]
    Report --> Side["Read paper-trade side"]
    Side --> Known["Show buy or sell"]
    Side --> Unknown["Show unknown direction"]
```

[Download the 0.20.8 source and SHA-256 checksum](https://github.com/pouriajamali/gold-arbitrager-android/releases/tag/android-v0.20.8). The release contains source. The Android build produced by the quickstart is a local debug APK.

## Quickstart

Install a JDK 17 or later compatible with Gradle 9.6, Android SDK Platform 36, and Build Tools 36.0.0. The Android minimum is API 26. Set `JAVA_HOME` and `ANDROID_HOME`. With the pinned Gradle distribution and dependencies already cached, run these PowerShell commands from a fresh checkout.

```powershell
.\gradlew.bat --offline testDebugUnitTest assembleDebug
node scripts/verify-distribution-contract.mjs
```

On Linux or macOS use `./gradlew` in place of `.\gradlew.bat`. Exit code 0 means the requested checks succeeded. The local APK is at `app/build/outputs/apk/debug/app-debug.apk`. The JUnit report is at `app/build/test-results/testDebugUnitTest/`. Node.js is needed only for the distribution check.

### Run the synthetic lifecycle check

Start a disposable Android emulator with a dedicated ADB server and no network access. The sample uses ADB server port 5051, serial `emulator-5568`, and AVD name `RasadWave23`. Use your own isolated values where they differ. The fixture runs with airplane mode enabled and without the app's Internet permission.

```powershell
python scripts/offline-lifecycle.py prepare .git/delivery/offline-fixture
Push-Location .git/delivery/offline-fixture
.\gradlew.bat --offline assembleDebug
Pop-Location
python scripts/offline-lifecycle.py verify --port 5051 --serial emulator-5568 --avd RasadWave23 --apk .git/delivery/offline-fixture/app/build/outputs/apk/debug/app-debug.apk --result .git/delivery/lifecycle.json
```

The fixture supplies one synthetic two-sided USDT quote and one paper trade with an unknown side. It then simulates a feed outage. The check observes the stale label, rotates to landscape, backgrounds and resumes the app, checks the direction label again, and verifies the process survived. Exit code 0 produces JSON. [Recorded local results](docs/offline-lifecycle-result.json).

## Upgrade from 0.20.7

Build the new source with version code 38. An existing Android installation can be updated in place only when both builds use the same signing certificate. Keep the source-build fixture on a separate emulator. The report contract remains v13 and the server continues to own the paper history and threshold policy.

Version 0.20.7 introduced the USDT rejection diagnostics and the warning for unverified event time. Version 0.20.6 added independent server thresholds for the four markets and the research screen. The defaults are 0.5% for each market and 0% for fund research. Threshold changes require the existing server administrator permission. Theme, type size, and fingerprint lock are local preferences.

RASAD displays server calculations, reference prices, history, and inventory. Gold ETF prices are shown in rials per unit. Price labels and paper results describe the report the app received. The local checks cover synthetic data and emulator behavior. Live feeds, account behavior, fills, profitability, and personal devices are outside that test coverage.

## Feedback

Use [GitHub Issues](https://github.com/pouriajamali/gold-arbitrager-android/issues) for reproducible problems with synthetic data. Include the app version, Android version, market, and expected result. [Private security reports](https://github.com/pouriajamali/gold-arbitrager-android/security/advisories/new).
