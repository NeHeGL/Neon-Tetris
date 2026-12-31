# Neon Tetris

**Runs on Windows, Linux and macOS.** The release download is for Windows; on Linux and macOS, run `sh setup.sh` from the source. macOS is untested.

## Setup (from the source code)

To build the Linux and Mac version, download the source code first: **Code**, then **Download ZIP** (or `git clone`). The release download is only the Windows program.

Run `setup.bat` (Windows) or `sh setup.sh` (Linux, macOS). It prepares everything the first time, then lets you **start the app** or **build an .exe**.

## What's New

### v2.0.0

- **Added:** Linux and macOS support (`sh setup.sh`). Windows is tested most; macOS is untested. The download is for Windows.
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

## Project Structure

| File               | Description                                            |
|--------------------|--------------------------------------------------------|
| `tetris.py`        | Entire game — rendering, input, and logic              |
| `setup.bat` / `setup.sh` | Setup menu: install, start, build, shortcuts |
| `requirements.txt` | Dependencies (pygame-ce)                               |
| `highscore.txt`    | Saved high score                                       |

## License

Licensed under the **GNU General Public License v3.0** (GPL-3.0). Free to use and change; if you share a modified version, you must share its source under the same license. See [LICENSE](LICENSE).

© 2026 Jeff Molofee

## Support

If you find this project useful, you can support my work on [Ko-fi](https://ko-fi.com/nehegl).

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/nehegl)
