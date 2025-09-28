from pathlib import Path

path = Path("app.py")
text = path.read_text(encoding="utf-8")
text = text.replace('start_str = input("Enter start time (YYYY-MM-DD HH:MM): "))', 'start_str = input("Enter start time (YYYY-MM-DD HH:MM): ")')
text = text.replace('new_start_str = input("Enter new start time (YYYY-MM-DD HH:MM): "))', 'new_start_str = input("Enter new start time (YYYY-MM-DD HH:MM): ")')
path.write_text(text, encoding="utf-8")
