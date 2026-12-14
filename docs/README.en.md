<p align="center"><img src="../estante_x/web/icono.svg" width="110" alt="Estante X logo"></p>

<h1 align="center">Estante X</h1>

<p align="center"><a href="../README.md">Español</a> · <b>English</b> · <a href="README.zh.md">中文</a> · <a href="README.hi.md">हिन्दी</a> · <a href="README.ar.md">العربية</a> · <a href="README.fr.md">Français</a> · <a href="README.pt.md">Português (Brasil)</a> · <a href="README.ja.md">日本語</a> · <a href="README.ru.md">Русский</a></p>

> This translation was made automatically from the Spanish manual and may contain mistakes. If you are a native speaker, corrections are very welcome: open an issue or a pull request on GitHub. The source code, file names and folder names are in Spanish.

A game launcher for Linux and Windows that shows your library on a 3D shelf. It brings together games from Steam, Lutris, Heroic (Epic, GOG, Amazon), emulators and your own executables; it tracks your sessions, rewards you with achievements and weekly challenges, saves screenshots and clips with the controller, can be controlled from your phone and lets you play from another computer with Moonlight. Everyone at home gets their own profile, with their own progress, notes and language: the interface is available in Spanish, English, Mandarin Chinese, Hindi, Arabic, French, Brazilian Portuguese, Japanese and Russian.

It is designed for Arch Linux with KDE Plasma and works on any distribution with Python 3.10 or later and Qt 6; there is a `.deb` package for Debian and Ubuntu. The Windows version is ready but has not been tested on a real computer yet. The remote control has an app for Android, Linux and Windows.

> **Version 1.0:** the remote control, streaming with Sunshine and Moonlight, and sync between computers are hidden in this version and will come back in a future update. In exchange, everything works with the controller: settings, the game editor and a pointer for the browser.

![Shelf](capturas/estanteria.jpg)

> The screenshots use fictional games with covers generated for the demo. Most of them show the Spanish interface.

## Contents

1. [Screenshots](#screenshots)
2. [Installation](#installation)
3. [Getting started](#getting-started)
4. [User guide](#user-guide)
5. [Controls](#controls)
6. [Where your data is stored](#where-your-data-is-stored)
7. [How to modify Estante X](#how-to-modify-estante-x)
8. [Troubleshooting](#troubleshooting)
9. [License](#license)

## Screenshots

| | |
|---|---|
| ![Interface in English](capturas/idioma-en.jpg) Interface in English | ![Interface in Arabic](capturas/idioma-ar.jpg) Arabic, right to left |
| ![Interface in Japanese](capturas/idioma-ja.jpg) Japanese | ![Cyrillic keyboard](capturas/idioma-ru.jpg) Russian, with the Cyrillic on-screen keyboard |
| ![Neon theme](capturas/tema-neon.jpg) Neon theme | ![Minimal theme by day](capturas/tema-minimalista.jpg) Minimal theme, daytime ambience |
| ![Wood at sunset](capturas/tema-madera-atardecer.jpg) Wood at sunset | ![Game menu](capturas/menu-juego.jpg) Game menu, usable with the controller |
| ![Achievements](capturas/logros.jpg) Achievements and levels | ![Statistics](capturas/estadisticas.jpg) Statistics |
| ![Gallery](capturas/galeria.jpg) Gallery of framed screenshots | ![Framed screenshot](capturas/captura-enmarcada.jpg) Screenshot viewer |
| ![Loading screen](capturas/pantalla-de-carga.jpg) Loading screen | ![Achievement notice](capturas/aviso-logro.jpg) Achievement unlocked notice |
| ![On-screen keyboard](capturas/teclado.jpg) On-screen keyboard | ![Quick menu](capturas/menu-rapido.jpg) Controller quick menu |
| ![Built-in browser](capturas/navegador.jpg) Built-in browser with tabs | ![Settings](capturas/ajustes.png) Settings |
| ![Weekly challenges](capturas/retos.jpg) Weekly challenges | ![Roulette](capturas/ruleta.jpg) Roulette: what to play? |
| ![Clips in the gallery](capturas/galeria-clips.jpg) Clips and screenshots in the gallery | ![Remote control QR code](capturas/codigo-qr.jpg) Remote control QR code |
| ![Choose a profile](capturas/perfiles.jpg) Choosing a profile at startup | ![Profile PIN](capturas/pin.jpg) Optional PIN per profile |
| ![Display case](capturas/vitrina.jpg) Display case view: the open case with the disc | ![Note and length](capturas/nota-y-duracion.jpg) Game note and time to complete |
| ![New games](capturas/nuevos.jpg) New games found, added only if you want | ![Seasonal decorations](capturas/temporada.jpg) Seasonal decorations (Halloween) |
| ![Startup animation](capturas/arranque.jpg) Startup animation | <img src="capturas/remoto-escritorio.png" width="260" alt="Estante X Remote"> Estante X Remote: choosing the PC from another computer |
| ![Year in review](capturas/resumen-del-anio.jpg) Year in review | ![Wishlist](capturas/lista-de-deseos.jpg) Wishlist with prices |
| ![Saved games](capturas/partidas-guardadas.jpg) Save backups | ![Performance diagnostics](capturas/diagnostico.jpg) Performance diagnostics (F3) |
| ![Per-game performance](capturas/rendimiento.png) Per-game performance | <img src="capturas/control-remoto.png" width="260" alt="Remote control from the phone"> Remote control from the phone |

## Installation

### Requirements

| Required | What for |
|---|---|
| Python 3.10 or later | Running Estante X |
| PyQt6 and PyQt6-WebEngine | Window, shelf and browser |
| psutil and Pillow (Windows only, included in the installer) | Tracking running games and taking screenshots |

| Optional | What for |
|---|---|
| python-evdev | Using the controller while a game is open (screenshots) and in the browser |
| spectacle | Taking screenshots on KDE Plasma (grim, gnome-screenshot or ImageMagick also work) |
| gpu-screen-recorder and ffmpeg | Clips of the last seconds and their thumbnails; ffmpeg also saves Steam trailers |
| yt-dlp | Background videos from YouTube and other sites |
| python-yaml (PyYAML) | Save backups (reads Ludusavi's game list) |
| noto-fonts and noto-fonts-cjk | Showing the interface in Chinese, Japanese, Hindi and Arabic |
| Sunshine | Playing from another computer with Moonlight |
| gamemode, mangohud, gamescope | Per-game performance options |
| retroarch and its cores | Emulator games |
| Steam, Lutris, Heroic | Importing their libraries |

### With the installer (recommended)

```bash
git clone https://github.com/ArukouFX/estante-x.git
cd estante-x
./instalar.sh                  # starts automatically when you log in
./instalar.sh --sin-autoinicio # without automatic start
```

The installer detects your system:

- **Arch and derivatives** (pacman): installs `python-pyqt6` and `python-pyqt6-webengine`, and offers the optional packages.
- **Debian, Ubuntu and derivatives** (apt): installs `python3-pyqt6` and `python3-pyqt6.qtwebengine`, and offers `python3-evdev`, `gamemode` and `mangohud`.
- **Other distributions**: creates a `.venv` virtual environment inside the repository and installs the dependencies with pip.

It then creates the `estante-x` command in `~/.local/bin`, the application menu entry and, unless you use `--sin-autoinicio`, the automatic start.

Estante X runs from the repository folder: do not move or delete that folder after installing. To update, just run `git pull`, or use **+ > Check for updates**.

### As an Arch package

The repository includes a `PKGBUILD` (`estante-x-git`) that installs Estante X in `/usr/share/estante-x`:

```bash
git clone https://github.com/ArukouFX/estante-x.git
cd estante-x
makepkg -si
```

In this case, update by running `makepkg -si` again or with your AUR helper.

### .deb package (Debian, Ubuntu, KDE neon)

Download `estante-x_<version>_all.deb` from the [releases page](https://github.com/ArukouFX/estante-x/releases) and install it:

```bash
sudo apt install ./estante-x_0.8.0_all.deb
```

It installs the system Qt dependencies and adds **Estante X** and **Estante X Remote** to the menu. To update, install the `.deb` of the new version. To build it yourself: `./herramientas/construir-deb.sh` (the result goes to `dist/`).

### Flatpak

```bash
flatpak install flathub org.kde.Sdk//6.9 com.riverbankcomputing.PyQt.BaseApp//6.9
flatpak-builder --user --install --force-clean compilado flatpak/io.github.ArukouFX.EstanteX.yml
flatpak run io.github.ArukouFX.EstanteX
```

Every release on GitHub also includes an `EstanteX-<version>.flatpak` file, installed with `flatpak install --user EstanteX-<version>.flatpak`. Inside Flatpak, games, Steam, Lutris, Heroic, ffmpeg and the screenshot tools run on the system through `flatpak-spawn --host`, so they must be installed on the computer. Playtime for games that detach from their launcher (some Wine games) can be less precise than with the regular package.

### Windows (untested)

> The Windows version is ready but has not been tested on a real computer yet. If you try it, please open an issue describing what works and what does not.

Download `EstanteX-<version>-Windows.exe` from the [releases page](https://github.com/ArukouFX/estante-x/releases) and run it. The installer adds **Estante X** and **Estante X Remote** to the Start menu and, if you tick the option, opens Estante X when you sign in.

Differences from Linux:

- The controller is read through XInput (Xbox and compatible controllers); the combinations with the center button work the same way.
- Estante X takes the screenshots itself. Clips need ffmpeg (`winget install ffmpeg`), which records the screen in 5-second segments.
- Steam, Heroic and RetroArch are looked up in their Windows folders. Lutris, GameMode, MangoHud and gamescope do not exist on Windows.
- From source: install Python 3.12, run `pip install PyQt6 PyQt6-WebEngine psutil Pillow`, then `python -m estante_x --ventana`. The installer is built with `pyinstaller herramientas/windows/estante-x.spec` and then Inno Setup with `herramientas/windows/estante-x.iss`.

### Without installing

```bash
git clone https://github.com/ArukouFX/estante-x.git
cd estante-x
./estante-x --ventana
```

### Uninstall

```bash
rm -f ~/.local/bin/estante-x ~/.local/share/applications/estante-x.desktop ~/.local/share/applications/estante-x-remoto.desktop ~/.config/autostart/estante-x.desktop
rm -rf ~/.config/estante-x ~/.local/share/estante-x   # this also deletes your catalog, progress and screenshots
```

With the `.deb` package: `sudo apt remove estante-x`. On Windows: **Settings > Apps > Estante X > Uninstall**.

## Getting started

The first time, the **welcome assistant** opens: language, theme, text size, how to use the controller and game import. You can repeat it from **Settings > System**.

1. Open Estante X. The first time, **Who's playing?** appears: choose the profile created with your user name or create others. From then on it starts with the last profile used.
2. If the shelf is empty, press **+** in the top bar.
3. Choose **Import > From Steam**, **From Lutris** or **From Heroic**. Covers, descriptions and genres are downloaded in the background.
4. For a game that is not in any store, use **Add game…**: choose the executable (if it is an `.exe`, the command is completed with `wine`), a vertical cover and, if you like, a horizontal background.
5. For emulators, use **Import > ROM folder…**, then choose the system and the folder. Each system gets its own shelf.
6. Pick a game with the arrow keys or the controller and press **Enter** or **A** to play.

## User guide

### The shelf

Games stand on their spines, like books. The selected one comes out of the shelf, turns to show its cover and the screen background takes on its artwork. Shelves appear in this order, and a game can be on several of them:

1. **Favorites**
2. **Recently played**
3. **In progress**
4. **Backlog**
5. Your **categories** (including one shelf per emulator system)
6. **All**

Below it is the game card: status, source, genres, achievements earned, description, your note, time played, the last time you opened it and, if you entered it, how long it takes to complete and what percentage you have done.

### Views: shelf, grid and list

The library can be shown in three ways, from **Settings > Appearance > Library view** or **Quick menu > View**:

- **3D shelf**: the classic view, with games standing on their spines.
- **Grid**: one row of covers per shelf, like on consoles. Up and down change shelves.
- **List**: shelves as tabs and each game in a row with its source, playtime, last session and status. Up and down go through the games; left and right change shelves.

The view belongs to each profile.

### Game details

Press **Y** on a game (or **Options > Game details**) to see everything together: cover, status, genres and categories, description, your note, total playtime and the last 30 days, number of sessions, longest session, first and last session, the game's achievements, screenshots and save backups. From the details page you can play (**A**), mark it as a favorite (**X**), open the options (**Y**), the editor, screenshots and achievements.

### Search and filters

Search ignores case and accents, accepts words in any order and recognizes initials: `gtav` finds *Grand Theft Auto V*. The filter button in the bar (or **Quick menu > Filters**) narrows the library by platform, status, category, favorites or games that run well on Linux. Active filters are shown at the top left, with a button to clear them.

### Settings and game editor

**Settings** opens inside Estante X and works with the controller: up and down go through the options, left and right change the value, **A** toggles or opens the on-screen keyboard, **X** picks a file or folder, **LB/RB** change sections and **B** goes back. Changes apply right away. The sections are Appearance, Accessibility, Sound, Controller, Clips, Saves, Accounts and System.

**Add game…** and **Edit…** use the same screen, with the General, Images and video, Performance, Saved games and Remove sections.

### Themes

Six themes are included: **Wooden bookcase**, **Neon**, **Minimalist**, **Modern console**, **Retro arcade** (with TV scanlines and 8-bit sounds) and **Light**. In **Settings > Appearance > Create or edit themes…** you create your own theme from the one in use: choose the shelf, the accent color, the second color, the background color and the typeface. The editor opens at the side so you see the changes on the shelf right away. Your themes are saved as `.json` files in `~/.config/estante-x/temas/` and can be copied to another computer.

With **Accent color taken from the selected game's cover**, the accent follows each game's cover.

### Accessibility

In **Settings > Accessibility**: text size (small, normal, large or very large), high contrast and reduce motion (no box spins, dust or long transitions).

### Controller pointer

In the browser and in Estante X windows, the controller drives a pointer:

| Controller | Action |
|---|---|
| Left stick | Move the pointer |
| A | Click (hold to drag) |
| Right stick | Scroll the page |
| Hold LT | Slow pointer for precise aiming |
| B | Back or close the window |

The pointer snaps to nearby links and buttons. Speed, stick dead zone, scroll direction, snapping and vibration are changed in **Settings > Controller**. The D-pad still goes through links as before.

### Notifications

Notices and achievements are kept in **Quick menu > Notifications**, in case you missed them.

### Profiles

Each profile has its own favorites, statuses, time played, achievements, levels, challenges, notes, appearance (theme, ambience, sound, scale) and language. The game catalog and screenshots are shared.

- **The first time** you open this version, **Who's playing?** appears with large avatars. Your previous data moves to the first profile, named after your user name.
- **After that** it starts straight away with the last profile used. If that profile has a PIN, it asks for it at startup.
- **Switch profile**: the avatar in the top bar, or **Quick menu > Switch profile**.
- **Create, edit or delete**: in **Who's playing?**, the **New profile** card; with **Y** (or right click) on a profile you can edit its name, color and PIN, or delete it.
- **PIN**: optional, 4 to 6 digits, typed with the controller on the number pad or with a physical keyboard. It is stored hashed (PBKDF2), never as plain text.

### Display case

Press **V**, **R3** or **Options > View in display case**. The game comes out of the shelf in large size, the case opens and the disc, with the cover printed on it, spins next to the booklet with your time, achievements, estimated length and note. **←/→** switches game without leaving, **X** opens or closes the case, **A** plays and **B** goes back.

### Notes, length and background videos

In the game **Options**:

- **Add note**: a short reminder, such as where you left off. It is typed with the on-screen or physical keyboard. It belongs to each profile.
- **Time to complete**: type the hours (for example `25` or `25-60`), look them up on **IGDB** if you entered credentials in Settings > Accounts, or open the **HowLongToBeat** search in the built-in browser.
- **Background video**: after a few seconds on a game, its video plays muted behind the shelf. It can be the **Steam trailer** (a 90-second local copy is saved with ffmpeg), a **link** (a direct file, or YouTube and other sites with yt-dlp) or a **file** on your computer. It can be turned off in Settings > Appearance. Downloaded videos go to `~/.local/share/estante-x/videos/`.

### New games

At startup and every half hour, Estante X checks Steam, Lutris, Heroic and the ROM folders you imported before. If it finds installed games that are not on the shelf, the **+** button shows how many and **New games found** appears: each one can be **added** or **ignored** (it will not show up again), or you can add them all. Nothing is added without your confirmation. It can be turned off in Settings > System.

### The top bar

It floats over the shelf and hides itself after a few seconds. It comes back when you move the mouse to the top edge or use the controller. From left to right:

- **Library / Browser**: switches between the shelf and the built-in browser.
- **Search game**: filters the shelf as you type.
- **+**: add a game, import, backup and check for updates.
- **Level**: your level and the experience towards the next one. Opens the achievements.
- **Statistics**, **on-screen keyboard**, **controller** status, **remote control** (when on) and **network**.
- **Clock**, **profile**, **Settings** and **Power** (sleep, restart, shut down, exit to desktop). Restart and shut down ask for a second press to confirm.

In browser mode, the same bar shows back, forward, reload, the address and the tabs.

### When you play

1. The case flies towards the screen and a loading screen with the game's artwork appears.
2. Estante X follows the game process:
   - Steam: by its game number.
   - Lutris: by `lutris-wrapper`.
   - Heroic: by the installation folder.
   - Everything else: by the process group it creates, Wine included.
3. When the game window takes focus, Estante X hides. If nothing takes focus, it hides anyway after 45 seconds.
4. When you close the game, Estante X comes back by itself, records the session, adds the time and checks achievements.

If the game does not appear within 3 minutes, loading is cancelled and Estante X stays visible. You can stop waiting with **Esc** or **B**. While it is hidden, the system tray icon lets you show it again.

### Statuses, achievements and levels

Each game can be **pending**, **in progress**, **completed** or **abandoned** (game menu > Status). A game with no status or pending moves to “in progress” by itself the first time you play it.

**Per-game achievements (9 each)**

| Achievement | How to earn it | XP |
|---|---|---|
| First step | Play it for the first time from Estante X | 10 |
| Warming up | 1 hour of play | 15 |
| Dedication | 10 hours | 40 |
| Veteran | 50 hours | 100 |
| The return | Come back after 14 days or more without playing it | 25 |
| Consistency | Play it 3 days in a row | 30 |
| Mission accomplished | Mark it as completed | 100 |
| Saved from oblivion | Complete a game that was pending or abandoned | 50 |
| Photographer | 5 screenshots of the game | 15 |

**General achievements (14)**

| Achievement | How to earn it | XP |
|---|---|---|
| Collector, Great collection, Living library | 10, 25 and 50 games on the shelf | 20, 40, 80 |
| Explorer, Globetrotter | Play 5 and 15 different games | 30, 80 |
| Perfect week, Unstoppable | Play 7 and 30 days in a row | 70, 250 |
| Ending hunter, Completionist | Complete 3 and 10 games | 80, 200 |
| Marathon | A 3-hour session without a break | 40 |
| Night owl | End a session between 2 and 5 a.m. | 15 |
| Early bird | Start playing between 6 and 8 a.m. | 15 |
| Personal museum | 25 screenshots in total | 40 |
| One hundred hours | 100 hours across all games | 120 |

Experience raises your level: level 2 needs 100 XP, level 3 needs 250 and each following level needs a bit more.

### Steam and RetroAchievements achievements

In **Settings > Accounts**:

- **Steam**: your Web API key (created at steamcommunity.com/dev/apikey) and your SteamID; if you leave it empty, it is taken from the last user who signed in to Steam on the PC. Your Steam profile must have game details set to public.
- **RetroAchievements**: your user name and Web API key (on retroachievements.org, in your account settings). Games are matched by the name of the imported ROMs.

With that, **Game achievements** also shows the store's real achievements, with icon and date. Responses are cached for six hours so the APIs are not queried on every visit.

### Weekly challenges

Every Monday three new challenges appear with extra experience, chosen from your library: playing your backlog, returning to a forgotten game, a long session in a game in progress, completing a game, playing several games or several days, or saving screenshots and clips. The flag button in the bar shows how many you have done.

### Roulette

Not sure what to play? The dice button (or the **R** key) spins the backlog shelf, or the All shelf if you have no backlog, and stops on a random game. You can play it or spin again.

### Statistics

Total time, last 7 days, current and best streak, completed games, a chart of the last 14 days, the five most played games and the breakdown by status. Only sessions played from Estante X count.

### Screenshots

With `python-evdev` installed, Estante X reads the controller even while a game is open. Choose the combination in **Settings > Controller**:

- Share button (Xbox Series controllers)
- View + RB
- View + LB
- Guide + A

The screenshot is taken with Spectacle (or whatever tool is available), a shutter sound plays and it is saved in the gallery of the game that is open. The gallery (the **Screenshots** button on the card or the **C** key) shows your screenshots and Steam's, framed according to the theme. From the viewer you can:

- **Use as background** (X): sets that screenshot as the game's background.
- **Open folder**: opens the screenshots folder.
- **Delete** (Y): asks for a second press to confirm.

### Clips

With `gpu-screen-recorder` installed, the last 30 seconds are kept in memory while you play (the length is changed in Settings > Clips). Pressing the clip combination (View + LB by default) saves that stretch as a video in the game's gallery. Recording uses the graphics card and barely affects performance.

To avoid filling the disk:

- Clips are deleted automatically after 30 days.
- If clips exceed 10 GB in total, the oldest ones are deleted first.
- Both values are changed in Settings > Clips. Clips marked **Keep forever** are never deleted.
- **Upload to YouTube** opens YouTube's upload page in the built-in browser with your account; when you press “Select files”, the clip is attached automatically. Afterwards, **Already uploaded: delete copy** frees the space.

Uploading goes through the browser and not the YouTube API because Google locks videos uploaded with unaudited API projects as private, with no way to appeal.

### Playing from another computer (streaming)

> Not available in version 1.0: it comes back in a future update.

Estante X integrates with **Sunshine**, which streams the PC, and **Moonlight**, which receives it on a laptop, a phone or a TV:

1. On the PC: `./herramientas/instalar-streaming.sh`. It installs Sunshine from the AUR, grants it capture permission, sets it up as a service, enables network discovery and remote power-on (Wake-on-LAN), and offers gpu-screen-recorder for clips.
2. Open `https://localhost:47990` and create the Sunshine user. The script also opens the firewall ports (ufw or firewalld) and shows the PC's IP address.
3. In Estante X: Settings > Streaming > **Send library to Sunshine now**. If you keep the automatic option on, the list updates itself when your catalog changes.
4. On the laptop with Debian, Ubuntu or KDE neon: `./herramientas/instalar-moonlight-debian.sh AA:BB:CC:DD:EE:FF`, with the MAC address shown in Settings > Streaming. It installs Moonlight and a shortcut to turn on the PC.
5. Open Moonlight, choose the PC and enter in Sunshine the PIN it shows you.

Moonlight shows **Estante X** and each game with its cover. When you choose a game, Estante X opens it on the PC (with time tracking, achievements and clips) and Sunshine streams it. Without a connected monitor, capture needs an active video output: use an HDMI “dummy” adapter or a virtual display.

### Per-game performance

Game menu > **Performance…**:

- GameMode
- MangoHud
- Gamescope, with its options (for example `-W 2560 -H 1440 -r 144`)
- Environment variables, one per line
- Extra arguments

Where they apply depends on the game's source:

- **Your own games and emulators**: applied when launching them.
- **Steam**: arguments are sent from Estante X, but the rest is applied by Steam. The dialog generates the line to paste into Properties > Launch Options.
- **Lutris and Heroic**: they have their own settings; turn them on there.

### Built-in browser

Tabs, history and saved sessions (you stay signed in to your sites). Downloads go to `~/Downloads`. With the controller:

- Up and down scroll the page.
- Left and right move through the links.
- A opens the selected link and B goes back.
- LB and RB switch tabs.
- Y opens the on-screen keyboard.

### On-screen keyboard

It is used to search games, type addresses and fill in fields on web pages. It opens:

- With the keyboard button in the bar or with **L3**.
- By itself, when you enter a text field on a page with the controller.

Controls:

- A types the selected key, B deletes, X adds a space and Y toggles capitals.
- The ´ key adds an accent to the next vowel.
- Menu confirms and View closes.
- In Russian and Arabic, a key switches between that alphabet and the Latin one.

You can also type with a physical keyboard.

### Remote control

> Not available in version 1.0: it comes back in a future update.

1. Turn it on in **Settings > Remote control**. A 6-digit PIN is generated.
2. On the phone or laptop, connected to the same network, open the address shown there (for example `http://<your PC's IP>:8765`).
3. Enter the PIN.

You can also scan the **QR code** shown in Quick menu > Remote control.

From there you can:

- Search and filter your library and open games.
- Take screenshots and clips of the running game, or close it.
- Show Estante X, and put the PC to sleep or shut it down.

Sensitive actions ask for a second tap. With “Add to Home screen” in the phone's browser it stays as an app. After 5 failed attempts, the PIN is locked for a minute. **Change PIN** disconnects the devices that had already signed in. It is meant for the home network only: do not expose it to the internet.

#### Remote control apps

Besides the browser, there are apps that find the PCs in your home with the remote control enabled on their own:

- **Android**: install `EstanteX-Remoto.apk` from the [releases page](https://github.com/ArukouFX/estante-x/releases) (Android 7 or later; you need to allow installing apps from unknown sources).
- **Linux and Windows**: **Estante X Remote** comes with Estante X, in the application menu or with `estante-x --remoto`. It is useful, for example, to control the living-room PC from the laptop.

If it finds a single PC, it connects right away; if there are several, pick one from the list or type the address. Next time it goes back to the last one used. The PIN is asked only once per device. **Esc** (or Back on Android) returns to the list. Discovery uses port **8764/UDP**: if the PC does not show up, allow it in the PC's firewall.

#### Gallery and notifications on the phone

The remote control page and its apps have a **Gallery** tab with the latest screenshots and clips from every game: you can view them on the phone and download them. The phone also receives the PC's notifications (achievements, price drops, play time, finished downloads). The Android and desktop apps show them as system notifications while they are open.

### Automatic shelves

Besides Favorites, In progress, Pending and your categories, Estante X builds shelves that fill themselves:

- **Almost finished**: you have played at least 70% of the estimated time to complete them.
- **For one afternoon**: they take less than 5 hours to finish.
- **Never played**: you have never opened them from Estante X.
- **Not played in a while**: in progress, but not played for more than 60 days.
- **Run well on Linux**: native, or rated Gold or Platinum on ProtonDB.

A shelf appears when it has at least two games. Choose them in **Settings > Appearance > Automatic shelves**.

### Linux compatibility (ProtonDB)

On Linux, each Steam game's card shows whether it has a native version or its ProtonDB rating (Platinum, Gold, Silver, Bronze or Broken), based on community reports. It is checked once a day and you get a notification if the rating changes. Turn it off in **Settings > System**.

### Year in review

**Quick menu > Year in review** shows your hours, days played, different and new games, most played games, time by month and by day of the week, your favorite time of day, longest session, best streak, achievements, completed games and screenshots, compared with the previous year. Change the year with the arrows or the buttons at the top. From mid-December a notification tells you when your recap is ready.

### Saved games

Before and after each session, Estante X copies the game's saves into a `.zip` file, only if something changed, and keeps the last 10 backups (change it in **Settings > Saves**). In the game menu, **Saved games** shows the backups, lets you make one right away and restore any of them; restoring first backs up the current state.

Where each game saves comes from [Ludusavi](https://github.com/mtkennerly/ludusavi-manifest)'s public list, downloaded once a week; it needs PyYAML (`python-yaml`). It works with native games and with Windows games inside Proton, Wine or Heroic. If a game is missing, set its folder in **Edit > Saved games**.

### Time limits

Each profile can have a daily limit in minutes (different on weekdays and weekends) and an allowed time window. Set them when editing the profile, in **Time limits…**; it asks for a **control PIN**, created the first time and separate from the profile PINs.

Estante X warns 10 minutes and 1 minute before. When time runs out it either just warns or closes the game one minute later, as chosen. With no time left, games can't be opened from Estante X unless someone enters the control PIN to grant 30 more minutes. It is a household limit, not a security lock: it counts games opened from Estante X (and from synced computers).

### Wishlist

**Quick menu > Wishlist** keeps the games you want to buy. **Add game…** searches by name on Steam (and on CheapShark if it isn't on Steam). Estante X checks prices every 6 hours and lets you know when one drops, on the phone too. Steam prices are in your region's currency; CheapShark prices are in US dollars. **View in store** opens the page in the built-in browser.

### Discord status

With Discord open on the PC, your status can show the game you opened from Estante X and for how long you have been playing. Create an application once at [discord.com/developers/applications](https://discord.com/developers/applications) (its name is what appears in "Playing…", for example Estante X) and paste its "Application ID" in **Settings > Accounts**.

### Sync between computers

> Not available in version 1.0: it comes back in a future update.

For example, with the PC and the laptop: turn it on in **Settings > Sync** on each computer with the same code (the **Generate** button creates one). Profiles (with their PIN) are shared, along with their appearance settings, favorites, statuses, notes, play time, achievements and level; each computer keeps its own catalog, and games are matched by Steam ID or by name. Syncing happens at startup, when a game closes and every 5 minutes, or with **+ > Sync now**.

If both computers have a profile with the same name, they are merged into one. For favorites, statuses, notes and settings the most recent change wins; sessions and achievements are added without duplicates. It uses the remote control port (8765/TCP by default) and 8764/UDP; each exchange is signed with the code.

### Console mode

To boot the computer straight into Estante X, without a desktop:

```bash
./herramientas/sesion-consola.sh            # adds the "Estante X (modo consola)" session
./herramientas/sesion-consola.sh --quitar   # removes it
```

On the login screen choose **Estante X (modo consola)**. It uses gamescope if installed and KWin otherwise. Estante X takes the whole screen, and Steam and games open inside the same session. **Power > Sign out** returns to the login screen. To start it automatically, enable automatic login with that session in the login screen settings (SDDM on KDE).

### Performance and light mode

If the shelf doesn't move smoothly:

1. Press **F3** (or **+ > Measure performance**): it shows frames per second, the worst frame, how many boxes are drawn and whether Chromium uses the graphics card. Move around the shelf for a while and press F3 again: a report is saved to `~/.local/share/estante-x/diagnostico.txt`.
2. If it says "Graphics card: no", Chromium is drawing with the processor. Estante X then turns on **light mode** (no blur, glows, shadows or background videos). Also check that **Settings > System > Use the graphics card even if Chromium has it on its blocklist** is ticked.
3. Light mode can also be forced in **Settings > System > Light mode > Always**.

Estante X only draws the boxes near the camera, so the size of your library has little effect.

### Languages

Estante X uses the system language if it is available: Español, English, 中文（普通话）, हिन्दी, العربية, Français, Português (Brasil), 日本語 and Русский. It is changed in **Settings > Appearance > Language** and belongs to each profile, so everyone at home can have their own. When you change it, the interface reloads instantly.

- In Arabic the interface reads from right to left.
- The on-screen keyboard has the Cyrillic alphabet in Russian and the Arabic one in Arabic, besides the Latin one. For Chinese, Japanese and Hindi, use a physical keyboard with your input method.
- Dates, times and numbers follow each language's conventions, and Steam descriptions are downloaded in that language when Steam offers it.
- The phone remote control uses the same language as the active profile.
- Chinese, Japanese, Hindi and Arabic need their fonts to display properly; the installer offers `noto-fonts` and `noto-fonts-cjk`.

> Translations are machine-made and may contain mistakes. If you speak one of these languages, your corrections are welcome: [how to translate](#how-to-translate).

### Appearance and sound

- **Themes**: wooden library, neon and minimal.
- **Ambience**: based on the time (day from 7 to 17, sunset from 17 to 20 and night the rest) or fixed.
- **Interface scale**: from 70 % to 160 %, useful on a TV.
- **Startup animation**: the logo appears between two beams of light in the theme's colors; any button skips it.
- **Seasonal decorations**: Christmas (garlands on the shelves and snow), New Year (fireworks), Carnival (confetti and bunting), Halloween (dry leaves and cobwebs) and southern hemisphere spring (petals). They turn on by themselves according to the date.
- **Sound**: effects when moving and playing. The ambient music is generated by itself or plays a folder of yours (mp3, ogg, opus, flac, wav, m4a); the **M** key turns it on or mutes it.

### Backups

**+ > Backup > Create backup** saves a `.zip` in your home folder with catalog, profiles, settings, progress and screenshots. Backups from before profiles existed are converted when restored. **Restore backup…** brings it back; first it saves the current state in `~/.config/estante-x/antes-de-restaurar`.

### If you came from mi-launcher

The first start copies the catalog, settings, downloaded artwork and browser session from `~/.config/mi-launcher` and `~/.local/share/mi-launcher`. The old folders are left untouched; delete them once you have checked everything is fine.

## Controls

| Keyboard | Controller (Xbox) | Action |
|---|---|---|
| ← → | D-pad or stick | Move along the shelf |
| ↑ ↓, Page Up / Page Down | LB / RB | Change shelf |
| Enter | A | Play |
| Esc | B | Back, cancel loading |
| F | X | Favorite |
| Menu, O, right click | | Game options |
| | Y | Game details |
| C | | Game screenshots and clips |
| V | R3 | Display case |
| R | | Roulette |
| Tab | View | Library or browser |
| | Menu or Guide | Quick menu |
| | L3 | On-screen keyboard |
| M | | Music on/off |
| F1 / F2 | | Library / browser |
| Ctrl F / Ctrl L | | Search game / address bar |
| Ctrl T / Ctrl W / F5 | | New tab / close tab / reload |
| F11 / Ctrl Q | | Full screen / quit |

## Where your data is stored

| What | Where |
|---|---|
| Shared catalog | `~/.config/estante-x/juegos.json` |
| General settings | `~/.config/estante-x/config.json` |
| Profile list | `~/.config/estante-x/perfiles.json` |
| Your themes | `~/.config/estante-x/temas/` |
| Each profile's data (favorites, time, notes, sessions, achievements, appearance, language) | `~/.config/estante-x/perfiles/<id>/` |
| Background videos | `~/.local/share/estante-x/videos/` |
| Interface translations | `estante_x/idiomas/textos.tsv` (in the code) |
| Cached Steam, RetroAchievements and IGDB responses | `~/.local/share/estante-x/cache/` |
| Screenshots | `~/.local/share/estante-x/capturas/<game id>/` |
| Downloaded artwork | `~/.local/share/estante-x/arte/` |
| Browser session | `~/.local/share/estante-x/web/` |
| Save backups | `~/.local/share/estante-x/guardados/<game id>/` |
| Each profile's wishlist | `~/.config/estante-x/perfiles/<id>/deseos.json` |
| Performance report (F3) | `~/.local/share/estante-x/diagnostico.txt` |

They are all readable JSON files; you can edit them while Estante X is closed.

On Windows, `~/.config/estante-x` is `%APPDATA%\estante-x` and `~/.local/share/estante-x` is `%LOCALAPPDATA%\estante-x`.

## How to modify Estante X

### How it is built

Estante X is a **Python application with PyQt6**. The interface (shelf, bar, menus, views and keyboard) is a local web page rendered with Qt WebEngine. Python handles the system side: launching games, following processes, reading the controller, taking screenshots, downloading artwork and saving data. Both sides talk through **QWebChannel**.

```
estante_x/
  app.py            entry point (python -m estante_x)
  ventana.py        main window; the Puente class with everything the web page can ask Python for
  rutas.py          paths, version, default settings and migration from mi-launcher
  perfiles.py       profiles, PIN and each profile's personal data
  idiomas.py        chosen language, tr() and the catalog for the web interface
  idiomas/textos.tsv  translation table
  externos.py       Steam and RetroAchievements achievements, IGDB and background videos
  nuevos.py         new game detection
  importadores.py   Steam, Lutris, Heroic and ROM folders (SISTEMAS table)
  arte.py           download queue: Steam data, Heroic covers and libretro
  partidas.py       final command with performance options, and the Partida class that follows the process
  progreso.py       sessions, achievements (LOGROS_JUEGO and LOGROS_GENERALES), levels and statistics
  mando.py          reading the controller through evdev (Linux) or XInput (Windows) and taking screenshots
  clips.py          clips with gpu-screen-recorder (Linux) or segmented ffmpeg (Windows), cleanup and space limit
  streaming.py      Sunshine integration and Wake-on-LAN data
  qr.py             built-in QR code generator
  remoto.py         remote control HTTP server
  cliente.py        Estante X Remote app (estante-x --remoto)
  plataforma.py     differences between systems: folders, processes, opening files and install commands
  complementos.py   0.9 features wired into the window (notifications, limits, wishlist, sync...)
  guardados.py      save backups using Ludusavi's list
  sincro.py         sync between computers (export, merge and sign)
  limites.py        time limits per profile and control PIN
  resumen.py        year in review
  deseos.py         wishlist: search and prices (Steam and CheapShark)
  compat.py         Linux compatibility (Steam and ProtonDB)
  discord.py        Discord status through its local channel
  navegador.py      built-in browser without its own bar
  dialogos.py       Qt dialogs: game, settings and ROMs
  web/
    estanteria.html page structure
    estanteria.css  styles, themes and ambience
    estanteria.js   3D scene, game card, sound and music
    interfaz.js     bar, menus, views, keyboard, notices and unified input
    extras.js       profiles, display case, background videos, new games, startup and seasons
    idioma.js       T(), date and number formats, and translation of the fixed texts
    iconos.js       SVG icons
    complementos.js year in review, saved games and wishlist views
    diagnostico.js  performance measurement (F3) and light mode
    remoto.html     phone page
herramientas/       streaming, .deb package, APK, Windows installer (windows/) and textos.py for translations
android/            remote control app for Android (Java, no dependencies)
tests/              automated tests
.github/workflows/  tests on every change and release publishing
```

### Running in development mode

```bash
ESTANTEX_DEBUG=1 ./estante-x --ventana
```

- `--ventana` opens in a window instead of full screen.
- `ESTANTEX_DEBUG=1` prints every message from the interface console in the terminal (errors are always shown).
- To keep your real library untouched, use a test home folder: `HOME=/tmp/prueba ./estante-x --ventana`.
- Changes in `web/` show up after restarting Estante X.
- Tests: `QT_QPA_PLATFORM=offscreen python -m unittest discover -s tests -v`. GitHub runs them on every change.
- Releases: when you push a tag (`git tag v0.8.0 && git push --tags`), GitHub builds the Arch and Debian packages, the Windows installer and the Android APK, and publishes the release with its CHANGELOG notes.
- Android APK without GitHub: `./herramientas/construir-apk.sh` (needs Java 17 and the Android SDK in `ANDROID_HOME`; the script asks you to accept the SDK licenses).

### Communication between Python and the interface

- **From the web page to Python**: `py("name", args...)` calls the method with the same name in the `Puente` class in `ventana.py`. For example, `py("jugar", id)` calls `Puente.jugar`.
- **From Python to the web page**: `self.shelf.js("EX.funcion(...)")` calls functions of the `EX` object defined at the end of `interfaz.js` (`EX.juegos`, `EX.ajustes`, `EX.vista`, `EX.aviso`, `EX.logros`, etc.).
- **Input**: keyboard, mouse and controller all end up in `entrada(boton)` in `interfaz.js`. Open menus and views are “layers” and receive the buttons before the shelf.

### Recipes

**Add an achievement.** In `progreso.py`, add an entry to `LOGROS_GENERALES` with `(title, description, xp, icon, (metric, goal))`, marking the texts with `N_("...")`. If the metric is new, compute it in `Progreso.metricas`. For a per-game achievement, add it to `LOGROS_JUEGO` and its condition in `Progreso.evaluar`. The available icons are in `ICONOS_LOGRO` in `interfaz.js`. Then run `python herramientas/textos.py` and translate the new texts.

**Add a theme.**
1. In `estanteria.css`, copy the `body[data-tema="minimal"]` rules, change the name and adjust the colors (`--acento`, `--acento2`, background, shelves, plaques and gallery frames).
2. Add it to `SettingsDialog.TEMAS` in `dialogos.py`.
3. If you want music of its own for the theme, adjust `musica.generar()` in `estanteria.js`.

**Add an emulator system.** Add an entry to `SISTEMAS` in `importadores.py`: extensions, RetroArch cores in order of preference, the command of a standalone emulator (with `{rom}`) and the system name in the libretro thumbnails repository.

**Add an importer.**
1. Write a function in `importadores.py` that returns a list of dictionaries with at least `nombre`, `comando` and `origen`. Optionally add `portada`, `fondo`, `portada_url`, `fondo_url` and `seguir` (a folder that identifies the game process).
2. Register it in `Ventana.do_import` (`ventana.py`) and in `menuImportar()` in `interfaz.js`.
3. If the game opens through another launcher, add its case to `tipo_juego` and `Partida.vivo` (`partidas.py`) so Estante X knows when it ends.

**Add an action to the game menu.** Add an item `{ t, i, accion }` in `UI.menuJuego` (`interfaz.js`), with its text in `T("...")`. If it needs Python, create a method with `@pyqtSlot` in `Puente`.

### How to translate

All texts are in a single table, `estante_x/idiomas/textos.tsv`: one row per text, the first column in Spanish and one column per language. It can be edited with any spreadsheet (tab-separated) or a text editor.

1. Correct or complete your language's column. Keep the parts in braces, such as `{nombre}` or `{n}`: they are replaced by data.
2. If you change texts in the code, run `python herramientas/textos.py`: it adds the new texts to the table and removes the ones no longer used.
3. Run the tests: they check that no translation is missing and that the braces match.

In the code, texts are marked with `tr("...")` in Python and `T("...")` in the web interface; the fixed HTML texts have the `data-t` attribute. To add a new language, add it to `CODIGOS`, `NOMBRES` and `LOCALES` in `estante_x/idiomas.py` and add its column to the table.

### Style and contributions

- Code and comments in neutral Spanish; interface texts go through the translation table.
- Python with descriptive names and no new mandatory dependencies; if something is optional, it should fail with a clear notice (like `python-evdev`).
- Before proposing changes, run `python -m pyflakes estante_x tests`, the tests, and try it with `--ventana`.
- Changes are proposed with a pull request that explains what changes and why, with a screenshot if it touches the interface.

## Roadmap

- Fix the black screen when streaming with Sunshine and Moonlight.
- Test and polish the Windows version on real computers.

## Troubleshooting

| Problem | What to do |
|---|---|
| It does not start and mentions `QtWebEngineWidgets` | Install PyQt6-WebEngine (`python-pyqt6-webengine` on Arch, `python3-pyqt6.qtwebengine` on Debian). |
| The screenshot combination does nothing | Install `python-evdev`. Check that your user can read `/dev/input/event*`: controllers are usually allowed for the active session. |
| “Could not take the screenshot” | Install `spectacle` (KDE) or `grim` (wlroots). |
| Estante X does not come back by itself when a game closes | It happens when it does not recognize the game process. Open it from the system tray and open an issue saying where the game comes from. |
| A Steam game does not apply GameMode or MangoHud | Copy the line generated by the Performance dialog into Steam's launch options. |
| Moonlight does not find the PC | Use the PC's real IP address (`ip -4 addr`) with Moonlight's + button and check that the firewall allows Sunshine's ports (`instalar-streaming.sh` opens them). |
| Moonlight shows a black picture | The PC needs an active video output: connect a monitor, an HDMI “dummy” adapter or a virtual display. Also check the capture permission (`instalar-streaming.sh` grants it). |
| A clip does not play in the gallery | Use “Open in player”. Some Qt WebEngine builds do not include the H.264 codec. |
| The clip combination does nothing | Clips are only recorded with a game opened from Estante X and with gpu-screen-recorder installed. |
| The remote control does not open on the phone | Check that both are on the same network and that the firewall allows the chosen port. |
| I forgot a profile's PIN | With Estante X closed, empty `"pin"` and `"sal"` for that profile in `~/.config/estante-x/perfiles.json`. |
| Steam achievements do not appear | Check the key and that your Steam profile shows game details as public. |
| The background video does not show | Use WebM files (VP9 or AV1); some Qt WebEngine builds do not include H.264. The Steam trailer is saved in AV1. |
| Chinese, Japanese, Hindi or Arabic text shows as boxes | Install `noto-fonts` and `noto-fonts-cjk` (`fonts-noto-core` and `fonts-noto-cjk` on Debian). |
| The remote control app does not find the PC | Check that the remote control is enabled and allow port 8764/UDP and the remote control port (8765/TCP by default) in the PC's firewall. You can also type the address. |
| Windows warns that the installer is not trusted | The installer is not signed. Click **More info > Run anyway**. |
| Clips are not recorded on Windows | Install ffmpeg (`winget install ffmpeg`) and restart Estante X. |
| The shelf doesn't move smoothly | Press F3 to see whether the graphics card is used and follow the steps in "Performance and light mode". |
| A game's saves aren't backed up | Install PyYAML (`python-yaml`) and, if the game isn't in Ludusavi's list, set its folder in Edit > Saved games. |
| Sync doesn't find the other computer | Use the same code on both and allow the remote control port (8765/TCP) and 8764/UDP in the firewall. |
| Discord doesn't show the game | Discord must be open on the same PC (the Flatpak version also works) and the application ID must be correct. |
| The interface looks too small or too big | Change the scale in Settings > Appearance. |

## License

Estante X is distributed under the [MIT license](../LICENSE). You can use, modify and redistribute it freely, keeping the copyright notice.

The controller drawing in the logo comes from [SVG Repo](https://www.svgrepo.com/) (“game controller gaming”).
