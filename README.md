# Neon Tetris

**Runs on Windows, Linux and macOS.** The release download is for Windows; on Linux and macOS, build from source with `build_linux.sh` or `build_mac.sh`. macOS is untested.

A single-file Python/pygame implementation of Tetris, with a modern neon "cyberpunk" visual theme.

This project is an example of what can be created with good AI prompting — it was not hand-written, and isn't presented as original human-authored work.

<p align="center">
  <img src="app_image.jpg" alt="Neon Tetris screenshot" width="100%">
</p>

## What's New

### v2.0.0

- **Added:** build scripts for Linux (`build_linux.sh`) and macOS (`build_mac.sh`). Windows is tested most; macOS is untested. The download is for Windows.
- The Windows build script is now `build_windows.bat` (was `build.bat`).
- No changes to the program itself on Windows.

## Features

- Standard 7-piece set with SRS-style rotation
- Soft drop and hard drop
- Hold piece
- Pause and restart
- High score tracking (`highscore.txt`)

## Controls

| Action              | Keys                  |
|---------------------|-----------------------|
| Move left/right     | Left/Right or A/D     |
| Soft drop           | Down or S             |
| Rotate              | Up/W or Z             |
| Hard drop           | Space                 |
| Hold piece          | C or Left Shift       |
| Pause               | P or Esc              |
| Restart (game over) | R                     |
| Quit                | Q                     |

## Running the Game

**Windows:** Double-click `start_app.bat` — it creates a local `.venv` and installs dependencies from `requirements.txt`, then launches the game. If `.venv` isn't set up yet, `start_app.bat` automatically triggers `install.bat` first; you can also run `install.bat` directly ahead of time if you just want dependencies installed without launching the game.

**Manual install (any platform):**
```bash
pip install -r requirements.txt
python tetris.py
```

## Project Structure

| File               | Description                                            |
|--------------------|--------------------------------------------------------|
| `tetris.py`        | Entire game — rendering, input, and logic              |
| `start_app.bat`    | Windows launcher (auto-installs into .venv if missing) |
| `install.bat`      | Creates .venv and installs requirements.txt            |
| `requirements.txt` | Dependencies (pygame-ce)                               |
| `highscore.txt`    | Saved high score                                       |

## Building from source

Run **`build_windows.bat`** (double-click it, or run it from a command prompt in this folder). It needs Python 3.11 or newer on the PATH; it sets up a local `.venv`, installs the requirements and PyInstaller, and builds `dist\Neon Tetris.exe`.

Releases are made the same way: the GitHub **Release** workflow (`.github/workflows/release.yml`, run from the Actions tab with a version such as `v1.2.3`) runs `build_windows.bat`, then publishes `Neon-Tetris-vX.Y.Z-windows-x64.zip` holding the program, `README.md`, `LICENSE` and `app_image.jpg`.

## Building on Linux and macOS

```bash
sh build_linux.sh   # Linux
sh build_mac.sh     # macOS
```

On Ubuntu, Debian and Mint the Linux scripts install the system packages they need (`sudo` asks for your password).

Needs Python 3.11+ with venv (Debian/Ubuntu: `sudo apt install python3-venv`). The program is written to `dist/`. Windows, Linux and macOS build files are included, but only Windows has been tested thoroughly. The release download is for Windows. On a Mac, get Python from Homebrew (`brew install python@3.12`).

## License

Licensed under the **GNU General Public License v3.0** (GPL-3.0). Free to use and change; if you share a modified version, you must share its source under the same license. See [LICENSE](LICENSE).

© 2026 Jeff Molofee

## Support

If you find this project useful, you can support my work on [Ko-fi](https://ko-fi.com/nehegl).

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/nehegl)
