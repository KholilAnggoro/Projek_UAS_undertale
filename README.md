# Wira Nusa — 10 November

A Pygame story game with Chapters 1–3, branching choices, and endings based on Nyali, Harapan, and Gema.

## Run

1. Install Python 3.10+.
2. In this folder, run `python -m pip install -r requirements.txt`.
3. Run `python main.py`.

## Controls
- Dialogue: `Z`, `Enter`, `Space`, or click.
- Choices: `Up/Down` or `W/S`, then `Enter/Space`; mouse selection also works.
- Maps: `WASD` or arrow keys. Interact with `E` where shown.
- Battle 7 (Gelombang Harapan): follow the displayed arrow sequence using arrow keys. Complete four rounds.
- Battles 8–10 (radio signal): type the numerical answer and press `Enter`. Correct answers temporarily stabilize the Signal Bar; wrong answers reduce it faster. Ten questions, increasing difficulty.
- `F11` toggles fullscreen.

## Chapters
- Chapter 1: Bara di Jembatan Merah
- Chapter 2: Penjaga Harapan di Tengah Api
- Chapter 3: Suara yang Menyatukan

The selected choices increase Nyali, Harapan, or Gema. Ending is determined by the dominant score; a tie for the highest score selects Gema.
