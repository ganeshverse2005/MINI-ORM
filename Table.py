import Column as c
import Exceptions as e 
class Table:
    def __init__(self,name):
        self.tname=name
        self.columns={}
        self.pcol=None
        
    def __init_subclass__(cls):
        pkey=False
        pcol=None
        if not hasattr(cls, "db"):
            raise ValueError("Table subclass must define db")
        
        t=Table(cls.__name__)
        for i in cls.__dict__:
            if isinstance(cls.__dict__[i],c.Column):
                if i in t.columns:
                    raise e.IntegrityError(f"column {i} already present")
                if cls.__dict__[i].primary_key and pkey:
                    raise e.IntegrityError(f"Primary key already set for the table in the column {pcol}")
                elif  cls.__dict__[i].primary_key ==True and pkey !=True:
                    pkey=True
                    pcol=i
                  
                    t.pcol=i
                cls.__dict__[i].name=i
                cls.__dict__[i].table=cls.__name__

                t.columns[i]=cls.__dict__[i]
        cls.db.ddict[t.tname]=t
    def add_column(self, column):
        if not isinstance(column, c.Column):
            raise ValueError("Only Column object accepted")

        if not isinstance(column.name, str) or not column.name.isidentifier():
            raise ValueError("Invalid column name")

        if column.name in self.columns:
            raise e.IntegrityError(
                f"column {column.name} already present"
            )

        if column.primary_key and self.pcol is not None:
            raise e.IntegrityError(
                f"Primary key already set in column {self.pcol}"
            )

        if column.primary_key:
            self.pcol = column.name

        column.table = self
        self.columns[column.name] = column
    def __getitem__(self, key):
        if not isinstance(key,str):
            raise ValueError("Must be string type ")
        if key not in self.columns:
                 raise KeyError(f"Column {key} not found")
        return self.columns[key]
    def __setitem__(self, key, value):
        if not isinstance(key,str):
            raise ValueError("Must be string type ")
        if not isinstance(value, c.Column):
            raise ValueError("Only Column object accepted")
        if key in self.columns:
          raise e.IntegrityError(f"column {key} already present")

        if value.primary_key and self.pcol is not None:
          raise e.IntegrityError(
            f"Primary key already set in column {self.pcol}"
        )
        if value.primary_key:
           self.pcol = key

        self.columns[key]=value
    
        

   
