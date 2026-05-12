import os


if os.getenv('DB_ENGINE', 'sqlite').lower().strip() == 'mysql':
    try:
        import pymysql

        pymysql.install_as_MySQLdb()
    except Exception:
        pass
