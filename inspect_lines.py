from pathlib import Path

lines = Path("app.py").read_text(encoding="utf-8").splitlines()
print(repr(lines[110]))
print(repr(lines[117]))
print(repr(lines[123]))
