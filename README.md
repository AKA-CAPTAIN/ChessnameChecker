# chessname finder

a small python cli that checks if a username is free on chess.com.

## run (this)

```bash
pip install -r requirements.txt
python chessname.py
```

the first line installs the packages it needs. the second starts the tool.
it asks the public chess.com api about every name you give it. if the answer is empty, the name is free.
be patient with it: it is a public api and it does not like fast requests.

## license

mit, copyright (c) 2026 aka-captain
