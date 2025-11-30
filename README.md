# CYBER-GUARDIAN-GAME

Created by Kingsley Nyarko  
author: king_Bless XMD

Terminal Ping-Pong (Pong) game designed to run in Termux or any POSIX terminal using Python's `curses` library.

Features
- Single-player (vs simple AI) and two-player modes
- Responsive to terminal size
- Controls displayed in-game
- Pause, quit, and scorekeeping
- No special permissions required (no root, no network)

Requirements
- Termux on Android or any terminal with Python 3 and curses support
- Python 3 (install in Termux with pkg)

Installation (Termux)
1. Update packages and install Python:
   ```bash
   pkg update && pkg upgrade
   pkg install python -y
   ```

2. Save the game script:
   - Use an editor (e.g. `nano`) or `wget`/`curl` to download `cyber_guardian.py` into a folder.

3. Make executable (optional):
   ```bash
   chmod +x cyber_guardian.py
   ```

Run
```bash
python3 cyber_guardian.py
```

Controls
- Player 1 (left paddle): W (up), S (down)
- Player 2 (right paddle): Up Arrow, Down Arrow
- Space: pause / resume
- Q: quit

Troubleshooting
- If you see an import error for `curses`:
  - In many Termux installations, `python` already includes `curses`. If not, try:
    ```bash
    pkg install ncurses-utils python -y
    ```
  - Ensure you're using the default Termux terminal (not some limited terminal emulator that lacks full curses support).

Customization
- Open `cyber_guardian.py` and edit constants at the top:
  - `FRAME_DELAY` â€” frame timing
  - `PADDLE_HEIGHT_RATIO` â€” paddle size relative to terminal height
  - `BALL_SPEED` â€” base ball speed
  - `AI_SPEED` â€” single-player difficulty
  - `WIN_SCORE` â€” set a winning score (0 disables instant-win)

Notes
- This is a harmless terminal game designed for fun. It doesn't perform any privileged or network actions.
- Use responsibly and enjoy!

License
- Feel free to modify and share. No warranty provided.

Credits
- CYBER-GUARDIAN GAME
- Created by Kingsley Nyarko
- author: king_Bless XMD
