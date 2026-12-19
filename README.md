# 💰 BillTracker - The Premium Financial Hub

**Source version 8.3.0** | Created with ❤️ by **Grouvya**

A modern, high-performance financial management ecosystem built with Python and PyQt6. Streamline your bills, automate your subscriptions, and crush your savings goals—all from a beautifully crafted, highly customizable interface.

## ✨ Features

- **📊 Comprehensive Dashboard**: Track your budget, unpaid bills, remaining balance, and upcoming bills at a glance. Use **Add Bill** (or Ctrl+N) to open the bill-entry dialog.
- **💸 Savings & Subscriptions**: Dedicated hubs to manage your monthly recurring subscriptions and track progress towards your long-term savings goals.
- **🌍 Multi-Currency Support**: Add bills in different currencies and refresh exchange rates over the internet.
- **🎨 Premium Themes**: Personalize your experience with over 8 beautiful themes, including Dark, Light, Neon Night, Nordic Forest, Shattered Glass, and Pastel Dream. You can also pick a custom accent color!
- **🔒 Optional PIN Protection**: Enable a PIN to encrypt your financial data; without a PIN, data is stored as plain JSON.
- **☁️ Cloud Sync**: Sync data to a selected local directory, including a folder managed by a cloud-drive client.
- **📅 Calendar Integration**: See your upcoming bills plotted directly on an interactive calendar.
- **📉 Import & Export**: Import bank statements and export data to CSV or PDF.

<!-- app:hide:start -->
## Screenshots

The screenshots use fictional example data.
The redesigned dashboard shown here is currently available when running this source,
not in the 8.2.0 installer.

![Dashboard with example budget](docs/screenshots/dashboard.png)
![Unpaid bills with example entries](docs/screenshots/unpaid-bills.png)
<!-- app:hide:end -->

## 🛠️ Installation & Setup

For Windows, download the latest installer (currently version 8.2.0) from
[GitHub Releases](https://github.com/Grouvya/BillTracker/releases/latest).
It installs for the current user without administrator access. The redesigned
dashboard in version 8.3.0 is currently available from source only.

To run from source:

1. Make sure you have **Python 3.10+** installed.
2. Clone the repository and install the dependencies:
   ```bash
   git clone https://github.com/Grouvya/BillTracker.git
   cd BillTracker
   python -m venv .venv
   ```
   Activate the virtual environment (`.venv\Scripts\activate` on Windows or
   `source .venv/bin/activate` on Linux/macOS), then install:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the application:
   ```bash
   python Billtracker_qt.py
   ```

The application stores its configuration and data in `~/.bill_tracker`.
Back up this directory before moving or reinstalling the app. Exchange-rate
updates require internet access; the app can use cached rates when available.

## 📦 Building the Windows installer

You can build a standalone Windows Installer using NSIS:
1. Install [NSIS](https://nsis.sourceforge.io/).
2. Install PyInstaller and build the application with its resources:
   ```powershell
   pip install pyinstaller
   python -m PyInstaller --noconfirm --clean --onefile --windowed --name Billtracker_qt --icon billtracker.ico --add-data "billtracker.ico;." --add-data "billtracker.png;." --add-data "tray.ico;." --add-data "README.md;." --add-data "README_GE.md;." --add-data "icons;icons" Billtracker_qt.py
   ```
3. Compile `Billtracker_qt_installer.nsi` with NSIS. The installer is written
   to `dist\BillTracker-8.3.0-Setup.exe`. Pass `APP_VERSION` and `WIN_VERSION`
   to NSIS when building another version.

### Microsoft Store / MSIX

The Microsoft Store package requires the Windows SDK, PyInstaller and Pillow:

```powershell
pip install pyinstaller pillow
python scripts/build_msix.py --identity "Grouvya.BillTracker" --publisher "CN=YOUR_PUBLISHER_ID" --publisher-name "Grouvya!"
```

The generated package is `BillTracker.msix`; its version is read from the application.

## Development

Run the focused refresh tests from the project root:

```bash
python -m unittest discover -s tests
```

The application UI and its tests require PyQt6. The About tab displays this
README (or `README_GE.md` when Georgian is selected), so keep both descriptions
in sync when changing user-facing features.

## License

BillTracker is available under the [MIT License](LICENSE).

## 🤝 Support & Donate

💖 **Enjoying BillTracker?** 
If this app has helped you save money or organize your life, consider buying me a coffee to support future development and updates!
- **Donate (Buy me a coffee ☕)**: [revolut.me/grouvya](https://www.revolut.me/grouvya)
- **Contact**: [Nia Kupatadze (Grouvya!) — Windows App Developer in Switzerland & AI App Builder](https://grouvya.site/)

## 📝 Changelog

### Version 8.3.0 (source)
- Redesigned the dashboard with summary cards, upcoming bills, and an Add Bill dialog.
- Refreshed themes, navigation, and tables; improved the layout for narrower windows.

### Version 8.0.33
- **Startup Performance:** Removed artificial splash-screen delays and reduced decorative animation overhead for a snappier launch.
- **Stability:** Removed internal debug output and hardened startup behavior.

### Version 8.0.32
- **Converter Crash Fix:** Fixed an `AttributeError` crash when clicking the currency search `??` button inside the Converter window.
- **Converter Math Fix:** Resolved an issue where the exchange rate lookups failed due to key mismatches, restoring accurate fiat mathematical conversions.

### Version 8.0.31
- **Currency Converter Patch:** Patched a severe memory garbage-collection crash inside `HistoryAPIThread` that would crash the app when converting currencies.
- **Improved Testing:** Hardened internal structures to prevent unexpected UI rendering crashes.

### Version 8.0.30
- Fixed a subtle bug in UI localization where translation keys ("Search") were overlapping.

### Version 8.0.29
- Fixed a bug causing the application to crash when clicking "Mini Mode".
- Fixed a NameError bug occurring when generating PDF reports without `reportlab` installed.
- Fixed an undefined variable bug when clicking on the calendar.
- Updated PayPal donation link.

### Version 8.0.28
- **Feature**: Replaced pure white/black font shadows with an intelligent contrast-based drop-shadow system (black shadows for light text, white shadows for dark text).
- **UI Polish**: Light themes now use explicitly light-styled dropdown menus to ensure high contrast against dark text.
- **UI Polish**: LGBT Pride theme now uses a dark gray background to dramatically improve the visibility of the vibrant flag elements and UI cards.
- **Bug Fix**: Fixed a massive `STATUS_STACK_BUFFER_OVERRUN` crash caused by a misplaced initialization block that prevented the main window from creating its UI.
- **Bug Fix**: Fixed a `SyntaxError` caused by unbalanced parentheses in the emoji physics engine.
- **Bug Fix**: Resolved `UnicodeEncodeError` crashes on startup caused by dynamically generating Zero Width Joiner (ZWJ) emojis.
- **Stability**: Hardened string encoding throughout the entire application lifecycle.

### Version 8.0.14
- **Feature**: Replaced static upward floating objects with an interactive 2D physics engine (objects now float chaotically, bump off walls, and collide/bounce off each other!) for a truly dynamic UI.
- **Feature**: Added a global black drop-shadow to all app fonts and tables to vastly improve readability everywhere.
- **Fix**: Floating emojis now correctly animate and move in the Pride and Trans Pride themes.
- **Feature**: Added floating flag emoji backgrounds (🏳️‍🌈 and 🏳️‍⚧️) for Pride and Trans Pride themes, with transparent menus passing over them beautifully.
- **Fix**: Pastel Dream Theme now renders correctly without black background and the floating background decorations no longer interfere with menus/buttons.
- **Fix**: Resolved `AttributeError` upon closure by fixing an unhandled variable error in theme initialization.
- **Feature**: Rebuilt UI with beautiful Windows 11 Fluent Design / Mica styling! Glass effects everywhere.
- **Feature**: Added daily budget tracker which automatically divides remaining budget by the days left in the current month.
- **UI Polish**: Removed duplicate emojis on Donate, Contact, and About sections.
- **Bug Fixes**: Fixed missing undefined variables in synchronization code, Savings Goal currency dialog, and Calendar parsing logic.
- **Enhancements**: Updated the donation link.
- **Core Stability**: Resolved encoding bugs that caused Mojibake UI corruption.
- **Themes**: Fixed the Shattered Glass theme crash by rendering dynamic backgrounds directly on `paintEvent`.
- **Logic**: Fixed Savings data saving regression.
