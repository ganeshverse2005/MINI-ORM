class Adapter:

    adapdict = {

        # PostgreSQL
        "psycopg2": "postgresql",
        "pg8000": "postgresql",

        # MySQL
        "pymysql": "mysql",
        "mysqlclient": "mysql",

        # SQLite
        "sqlite3": "sqlite",

        # Oracle
        "cx_Oracle": "oracle",

        # SQL Server
        "pyodbc": "sqlserver"
    }

    def __init__(self, adapter_name):

        if adapter_name not in self.adapdict:
            raise ValueError("Unsupported adapter")

        self.adapter_name = adapter_name
        self.dialect = self.adapdict[adapter_name]

    def get_dialect(self):
        return self.dialect

    def connect(self, dbname, host=None,
                port=None,
                username=None,
                password=None):

        # PostgreSQL
        if self.adapter_name == "psycopg2":

            import psycopg2

            conn = psycopg2.connect(
                host=host,
                port=port,
                user=username,
                password=password,
                dbname=dbname
            )

            return conn

        elif self.adapter_name == "pg8000":

            import pg8000

            conn = pg8000.connect(
                host=host,
                port=port,
                user=username,
                password=password,
                database=dbname
            )

            return conn

        # MySQL
        elif self.adapter_name == "pymysql":

            import pymysql

            conn = pymysql.connect(
                host=host,
                port=port,
                user=username,
                password=password,
                database=dbname
            )

            return conn

        # SQLite
        elif self.adapter_name == "sqlite3":

            import sqlite3

            conn = sqlite3.connect(dbname)

            return conn

        else:
            raise ValueError(f"Connection logic not implemented...The Adapter {self.adapter_name} not supported!!!")