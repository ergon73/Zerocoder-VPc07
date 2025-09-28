import os
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

class PostgresDriver:
    def __init__(self, env_path: str | Path | None = None):
        env_file = Path(env_path) if env_path else Path(__file__).resolve().parent / ".env"
        if not env_file.exists():
            raise FileNotFoundError(f"Не найден файл с переменными окружения: {env_file}")

        # Набор кодировок для чтения .env. Для Windows-пользователей часто
        # встречается cp1251 ("ANSI" в блокноте), поэтому делаем попытку
        # автоматически подобрать корректную кодировку.
        load_error = None
        for encoding in ("utf-8", "utf-8-sig", "cp1251"):
            try:
                load_dotenv(dotenv_path=env_file, override=True, encoding=encoding)
                load_error = None
                break
            except UnicodeDecodeError as exc:
                load_error = exc

        if load_error is not None:
            raise UnicodeDecodeError(
                load_error.encoding,
                load_error.object,
                load_error.start,
                load_error.end,
                "Не удалось прочитать файл .env. Сохраните его в UTF-8 и попробуйте снова."
            ) from load_error

        db_url = (
            f"postgresql+psycopg2://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}@"
            f"{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
        )
        self.engine = create_engine(db_url)
        self.Session = sessionmaker(bind=self.engine)

    def get_session(self):
        return self.Session()
