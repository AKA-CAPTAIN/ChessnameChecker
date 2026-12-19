# ChessName Finder

A small async Python CLI that generates clean usernames and checks which ones are free on Chess.com, using their public player API.

```bash
git clone https://github.com/AKA-CAPTAIN/ChessnameChecker.git
cd ChessnameChecker
pip install -r requirements.txt
python chessname.py
```

For each candidate it asks `https://api.chess.com/pub/player/<name>`; an empty answer means the name is available. Since it is a public API, be reasonable with how often you run it.

MIT, copyright (c) 2026 AKA-CAPTAIN.
