# Neon Tetris

**Runs on Windows, Mac and Linux.** Ready-made downloads for each are on the [Releases page](https://github.com/NeHeGL/Neon-Tetris/releases/latest). The Mac version hasn't been tried on a real Mac: if you have one, please test it and open an issue.

## Setup (from the source code)

You only need this if you'd rather build it yourself: download the source code (**Code**, then **Download ZIP**, or `git clone`).

Run `setup.bat` (Windows) or `sh setup.sh` (Linux, macOS). It prepares everything the first time, then lets you **start the app** or **build an .exe**.

## What's New

### v2.0.0

- **Added:** Linux and Mac support.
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
