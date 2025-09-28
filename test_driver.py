from postgres_driver import PostgresDriver
import traceback
try:
    PostgresDriver()
    print('ok')
except Exception:
    traceback.print_exc()
