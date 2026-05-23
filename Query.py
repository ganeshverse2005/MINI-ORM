import Column


class Query:

    @staticmethod
    def get_dialect(adapter):
        if hasattr(adapter, "get_dialect"):
            return adapter.get_dialect()
        return adapter

    @staticmethod
    def quote_querygen(adapter, name):
        name = str(name)

        # keep normal names lowercase and unquoted
        if name.replace("_", "").isalnum():
            return name.lower()

        dialect = Query.get_dialect(adapter)

        if dialect == "mysql":
            return f"`{name}`"

        if dialect == "sqlserver":
            return f"[{name}]"

        return f'"{name}"'

    @staticmethod
    def datatype_querygen(adapter, col):
        dialect = Query.get_dialect(adapter)
        dtype = col.dtype

        if col.primary_key and col.autoincrement:
            if dialect == "postgresql":
                return "SERIAL"
            if dialect == "sqlite":
                return "INTEGER"
            if dialect == "mysql":
                return "INT AUTO_INCREMENT"

        if dtype == "VARCHAR":
            return f"VARCHAR({col.max_length})"

        if dtype == "CHAR":
            return f"CHAR({col.max_length})"

        if dtype in {"DECIMAL", "NUMERIC"}:
            return f"{dtype}({col.precision},{col.scale})"

        if dtype == "ENUM":
            return "TEXT"

        return dtype

    @staticmethod
    def create_all_querygen(adapter, ddict):
        queries = []

        for table_name, table in ddict.items():

            if not hasattr(table, "columns"):
                raise ValueError(f"{table_name} is not valid Table object")

            columns = list(table.columns.values())

            if not columns:
                raise ValueError(f"No columns found for table {table_name}")

            coldefs = []

            for col in columns:
                line = [
                    Query.quote_querygen(adapter, col.name),
                    Query.datatype_querygen(adapter, col)
                ]

                if col.primary_key:
                    line.append("PRIMARY KEY")

                if not col.nullable:
                    line.append("NOT NULL")

                if col.unique and not col.primary_key:
                    line.append("UNIQUE")

                if col.default is not None:
                    line.append(
                        "DEFAULT " + Query.value_querygen(adapter, col.default)
                    )

                coldefs.append(" ".join(line))

            sql = (
                "CREATE TABLE IF NOT EXISTS "
                + Query.quote_querygen(adapter, table_name)
                + " ("
                + ", ".join(coldefs)
                + ")"
            )

            queries.append(sql)

        return queries

    @staticmethod
    def table_name_querygen(adapter, table):
        if isinstance(table, str):
            return Query.quote_querygen(adapter, table)

        if hasattr(table, "tname"):
            return Query.quote_querygen(adapter, table.tname)

        return Query.quote_querygen(adapter, table.__name__)

    @staticmethod
    def column_name_querygen(adapter, col):
        if isinstance(col, str):
            return Query.quote_querygen(adapter, col)

        if col.table is not None:
            return (
                Query.quote_querygen(adapter, col.table)
                + "."
                + Query.quote_querygen(adapter, col.name)
            )

        return Query.quote_querygen(adapter, col.name)

    @staticmethod
    def value_querygen(adapter, value):
        if value is None:
            return "NULL"

        if isinstance(value, bool):
            if Query.get_dialect(adapter) == "sqlite":
                return "1" if value else "0"
            return "TRUE" if value else "FALSE"

        if isinstance(value, (int, float)):
            return str(value)

        if isinstance(value, str):
            return "'" + value.replace("'", "''") + "'"

        return "'" + str(value) + "'"

    @staticmethod
    def expression_querygen(adapter, expr):
        if isinstance(expr, Column.Column):
            return Query.column_name_querygen(adapter, expr)

        if isinstance(expr, Column.Binaryexpression):
            left = Query.expression_querygen(adapter, expr.lhs)
            right = Query.expression_querygen(adapter, expr.rhs)

            op = expr.op.upper()

            if op == "AND":
                return f"({left} AND {right})"

            if op == "OR":
                return f"({left} OR {right})"

            if right == "NULL" and op == "=":
                return f"({left} IS NULL)"

            if right == "NULL" and op == "!=":
                return f"({left} IS NOT NULL)"

            return f"({left} {op} {right})"

        return Query.value_querygen(adapter, expr)

    @staticmethod
    def select_querygen(adapter, queryobject):
        if queryobject._select:
            select_part = ", ".join(
                Query.column_name_querygen(adapter, col)
                for col in queryobject._select
            )
        else:
            select_part = "*"

        sql = f"SELECT {select_part}"

        if queryobject._from:
            from_part = ", ".join(
                Query.table_name_querygen(adapter, table)
                for table in queryobject._from
            )
            sql += f" FROM {from_part}"

        for join in queryobject._join:
            sql += (
                f" {join['type']} JOIN "
                f"{Query.table_name_querygen(adapter, join['table'])} "
                f"ON {Query.expression_querygen(adapter, join['condition'])}"
            )

        if queryobject._where is not None:
            sql += " WHERE " + Query.expression_querygen(adapter, queryobject._where)

        return sql

    @staticmethod
    def delete_table_querygen(adapter, table_name):
        return "DROP TABLE IF EXISTS " + Query.quote_querygen(adapter, table_name)

    @staticmethod
    def add_row_querygen(adapter, table_name, row):
        table = Query.quote_querygen(adapter, table_name)

        if isinstance(row, dict):
            cols = ", ".join(Query.quote_querygen(adapter, k) for k in row.keys())
            vals = ", ".join(Query.value_querygen(adapter, v) for v in row.values())
            return f"INSERT INTO {table} ({cols}) VALUES ({vals})"

        if isinstance(row, list):
            vals = ", ".join(Query.value_querygen(adapter, v) for v in row)
            return f"INSERT INTO {table} VALUES ({vals})"

        raise ValueError("row must be dict or list")
class QueryExecutor:

    @staticmethod
    def execute_query(queryobject, engine, dbname,display):
        sql = Query.select_querygen(
            engine.adapter,
            queryobject
        )
        if display:

          print(sql)

        con = engine.connect(dbname)
        cur = con.cursor()

        try:
            cur.execute(sql)
            rows = cur.fetchall()
            return rows

        except Exception:
            con.rollback()
            raise

        finally:
            cur.close()
            con.close()
class QueryObject:
    def __init__(self):
        self._select = []
        self._from = []
        self._join = []
        self._where = None
        self._groupby = []
        self._orderby = []
        self._having = None
        self._limit = None
        self._offset = None

   

    def select(self, *cols):
     for col in cols:
        if not isinstance(col, Column.Column):
            raise ValueError(f"{col} is not of type Column")

        self._select.append(col)

     return self

  

    def fromm(self, *tables):
        for table in tables:
            if not hasattr(table, "__dict__"):
                raise ValueError(
                    f"{table} is not a valid table"
                )

            self._from.append(table)

        return self


    def filterby(self, bo):
        if not isinstance(bo, Column.Binaryexpression):
            raise ValueError(
                f"{bo} is not of type BinaryExpression"
            )

        self._where = bo
        return self

   

    def andfilter(self, bo):
        if not isinstance(bo, Column.Binaryexpression):
            raise ValueError(
                f"{bo} is not of type BinaryExpression"
            )

        if self._where is None:
            self._where = bo
        else:
            self._where = self._where & bo

        return self

   

    def orfilter(self, bo):
        if not isinstance(bo, Column.Binaryexpression):
            raise ValueError(
                f"{bo} is not of type BinaryExpression"
            )

        if self._where is None:
            self._where = bo
        else:
            self._where = self._where | bo

        return self

   

    def join(self, table, on_condition, join_type="INNER"):
        if not isinstance(on_condition, Column.Binaryexpression):
            raise ValueError(
                "join condition must be BinaryExpression"
            )

        join_type = join_type.upper()

        allowed = {
            "INNER",
            "LEFT",
            "RIGHT",
            "FULL"
        }

        if join_type not in allowed:
            raise ValueError(
                f"{join_type} is invalid join type"
            )

        self._join.append({
            "table": table,
            "condition": on_condition,
            "type": join_type
        })

        return self


    def groupby(self, *cols):
        for col in cols:
            if not isinstance(col, Column.Column):
                raise ValueError(
                    f"{col} is not Column object"
                )

            self._groupby.append(col)

        return self

   

    def having(self, bo):
        if not isinstance(bo, Column.Binaryexpression):
            raise ValueError(
                "HAVING requires BinaryExpression"
            )

        self._having = bo
        return self

    

    def orderby(self, *cols):
        for col in cols:
            if not isinstance(col, Column.Column):
                raise ValueError(
                    f"{col} is not Column object"
                )

            self._orderby.append(col)

        return self

    

    def limit(self, n):
        if not isinstance(n, int):
            raise ValueError(
                "LIMIT must be integer"
            )

        if n < 0:
            raise ValueError(
                "LIMIT cannot be negative"
            )

        self._limit = n
        return self

    

    def offset(self, n):
        if not isinstance(n, int):
            raise ValueError(
                "OFFSET must be integer"
            )

        if n < 0:
            raise ValueError(
                "OFFSET cannot be negative"
            )

        self._offset = n
        return self

   

    def show(self):
        print("SELECT :", self._select)
        print("FROM   :", self._from)
        print("JOIN   :", self._join)
        print("WHERE  :", self._where)
        print("GROUPBY:", self._groupby)
        print("HAVING :", self._having)
        print("ORDERBY:", self._orderby)
        print("LIMIT  :", self._limit)
        print("OFFSET :", self._offset)
       

      
       
    

       
        
       
       

    

    