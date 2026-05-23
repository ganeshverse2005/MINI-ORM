import re
import datetime


class Column:
    VALID_TYPES = {
        "INTEGER", "INT", "BIGINT", "SMALLINT",
        "TEXT", "VARCHAR", "CHAR",
        "FLOAT", "REAL", "DOUBLE",
        "DECIMAL", "NUMERIC",
        "BOOLEAN",
        "DATE", "TIME", "DATETIME", "TIMESTAMP",
        "JSON", "BLOB", "UUID", "ENUM"
    }

    STRING_TYPES = {"TEXT", "VARCHAR", "CHAR", "UUID", "ENUM"}
    INT_TYPES = {"INTEGER", "INT", "BIGINT", "SMALLINT"}
    FLOAT_TYPES = {"FLOAT", "REAL", "DOUBLE", "DECIMAL", "NUMERIC"}
    DATE_TYPES = {"DATE", "TIME", "DATETIME", "TIMESTAMP"}

    def __init__(
        self,
        dtype="TEXT",
        primary_key=False,
        nullable=True,
        unique=False,
        index=False,
        default=None,
        server_default=None,
        autoincrement=False,
        max_length=None,
        precision=None,
        scale=None,
        check=None,
        enum_values=None,
        min_value=None,
        max_value=None,
        regex=None,
        choices=None,
        comment=None,
        readonly=False,
        insertable=True,
        updatable=True,
        validator=None,
    ):
        dtype = self._validate_dtype(dtype)

        self._validate_bool("primary_key", primary_key)
        self._validate_bool("nullable", nullable)
        self._validate_bool("unique", unique)
        self._validate_bool("index", index)
        self._validate_bool("autoincrement", autoincrement)
        self._validate_bool("readonly", readonly)
        self._validate_bool("insertable", insertable)
        self._validate_bool("updatable", updatable)

        if primary_key:
            nullable = False
            unique = True

        if autoincrement:
            if dtype not in self.INT_TYPES:
                raise ValueError("autoincrement only works with integer columns")
            if not primary_key:
                raise ValueError("autoincrement should be used with primary_key=True")

        if max_length is not None:
            if not isinstance(max_length, int) or max_length <= 0:
                raise ValueError("max_length must be a positive integer")
            if dtype not in {"VARCHAR", "CHAR"}:
                raise ValueError("max_length only allowed for VARCHAR or CHAR")

        if precision is not None:
            if not isinstance(precision, int) or precision <= 0:
                raise ValueError("precision must be positive integer")
            if dtype not in {"DECIMAL", "NUMERIC"}:
                raise ValueError("precision only allowed for DECIMAL/NUMERIC")

        if scale is not None:
            if not isinstance(scale, int) or scale < 0:
                raise ValueError("scale must be non-negative integer")
            if precision is None:
                raise ValueError("scale requires precision")

        if check is not None and not isinstance(check, str):
            raise ValueError("check must be SQL string")

        if server_default is not None and not isinstance(server_default, str):
            raise ValueError("server_default must be SQL string")

        if enum_values is not None:
            if dtype != "ENUM":
                raise ValueError("enum_values only allowed for ENUM type")
            if not isinstance(enum_values, (list, tuple, set)) or not enum_values:
                raise ValueError("enum_values must be non-empty list/tuple/set")
            if not all(isinstance(x, str) for x in enum_values):
                raise ValueError("enum_values must contain strings only")

        if regex is not None:
            if not isinstance(regex, str):
                raise ValueError("regex must be string")
            re.compile(regex)

        if choices is not None:
            if not isinstance(choices, (list, tuple, set)) or not choices:
                raise ValueError("choices must be non-empty list/tuple/set")

        if min_value is not None and dtype not in self.INT_TYPES | self.FLOAT_TYPES:
            raise ValueError("min_value only allowed for numeric columns")

        if max_value is not None and dtype not in self.INT_TYPES | self.FLOAT_TYPES:
            raise ValueError("max_value only allowed for numeric columns")

        if min_value is not None and max_value is not None and min_value > max_value:
            raise ValueError("min_value cannot be greater than max_value")

        if comment is not None and not isinstance(comment, str):
            raise ValueError("comment must be string")

        if validator is not None and not callable(validator):
            raise ValueError("validator must be callable")

        self.name = None
        self.table = None

        self.dtype = dtype
        self.primary_key = primary_key
        self.nullable = nullable
        self.unique = unique
        self.index = index
        self.default = default
        self.server_default = server_default
        self.autoincrement = autoincrement
        self.max_length = max_length
        self.precision = precision
        self.scale = scale
        self.check = check
        self.enum_values = list(enum_values) if enum_values else None
        self.min_value = min_value
        self.max_value = max_value
        self.regex = regex
        self.choices = list(choices) if choices else None
        self.comment = comment
        self.readonly = readonly
        self.insertable = insertable
        self.updatable = updatable
        self.validator = validator

    def _validate_dtype(self, dtype):
        if not isinstance(dtype, str):
            raise ValueError("dtype must be string")

        dtype = dtype.upper()

        if dtype not in self.VALID_TYPES:
            raise ValueError(f"Unsupported dtype: {dtype}")

        return dtype

    def _validate_bool(self, name, value):
        if not isinstance(value, bool):
            raise ValueError(f"{name} must be bool")

    def bind(self, name, table):
        if not isinstance(name, str) or not name.isidentifier():
            raise ValueError("Invalid column name")

        self.name = name
        self.table = table

    def full_name(self):
        if self.table is not None:
            return f"{self.table.tname}.{self.name}"
        return self.name

    

    def validate_value(self, value):
        if value is None:
            if not self.nullable:
                raise ValueError(f"{self.name} cannot be NULL")
            return True

        if self.dtype in self.INT_TYPES and not isinstance(value, int):
            raise ValueError(f"{self.name} must be int")

        if self.dtype in self.FLOAT_TYPES and not isinstance(value, (int, float)):
            raise ValueError(f"{self.name} must be number")

        if self.dtype in self.STRING_TYPES and not isinstance(value, str):
            raise ValueError(f"{self.name} must be string")

        if self.dtype == "BOOLEAN" and not isinstance(value, bool):
            raise ValueError(f"{self.name} must be bool")

        if self.dtype == "DATE" and not isinstance(value, datetime.date):
            raise ValueError(f"{self.name} must be date")

        if self.dtype in {"DATETIME", "TIMESTAMP"} and not isinstance(value, datetime.datetime):
            raise ValueError(f"{self.name} must be datetime")

        if self.max_length is not None and isinstance(value, str):
            if len(value) > self.max_length:
                raise ValueError(f"{self.name} exceeds max_length {self.max_length}")

        if self.min_value is not None and value < self.min_value:
            raise ValueError(f"{self.name} must be >= {self.min_value}")

        if self.max_value is not None and value > self.max_value:
            raise ValueError(f"{self.name} must be <= {self.max_value}")

        if self.regex is not None and isinstance(value, str):
            if not re.match(self.regex, value):
                raise ValueError(f"{self.name} does not match regex")

        if self.choices is not None and value not in self.choices:
            raise ValueError(f"{self.name} must be one of {self.choices}")

        if self.enum_values is not None and value not in self.enum_values:
            raise ValueError(f"{self.name} must be one of {self.enum_values}")

        if self.validator is not None:
            result = self.validator(value)
            if result is False:
                raise ValueError(f"{self.name} failed custom validation")

        return True
    def __and__(self, other):
        return Binaryexpression(self,"and",other)
    def __or__(self, other):
        return Binaryexpression(self,"or",other)
    def __lt__(self, other):
        return Binaryexpression(self, "<", other)

    def __gt__(self, other):
        return Binaryexpression(self, ">", other)

    def __eq__(self, other):
        return Binaryexpression(self, "=", other)

    def __ne__(self, other):
        return Binaryexpression(self, "!=", other)

    def __le__(self, other):
        return Binaryexpression(self, "<=", other)

    def __ge__(self, other):
        return Binaryexpression(self, ">=", other)

 

class Binaryexpression:
    def __init__(self,lhs,op,rhs):
        self.lhs=lhs
        self.op=op
        self.rhs=rhs
    def __and__(self, other):
        return Binaryexpression(self,"and",other)
    def __or__(self, other):
        return Binaryexpression(self,"or",other)
    def __lt__(self, other):
        return Binaryexpression(self, "<", other)

    def __gt__(self, other):
        return Binaryexpression(self, ">", other)

    def __eq__(self, other):
        return Binaryexpression(self, "=", other)

    def __ne__(self, other):
        return Binaryexpression(self, "!=", other)

    def __le__(self, other):
        return Binaryexpression(self, "<=", other)

    def __ge__(self, other):
        return Binaryexpression(self, ">=", other)
