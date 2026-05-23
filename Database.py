import Engine 
import  Query
import Table 
import Column
class Database:
    def __init__(self,engine,dbname):
        if not isinstance(engine,Engine.Engine) or not isinstance(dbname,str):
            raise ValueError("Type not supported")
        self.engine=engine
        self.dbname=dbname
        self.ddict={}
    def __getitem__(self, key):
        if not isinstance(key,str):
            raise ValueError("Must be a string ")
        return self.ddict[key]
    def __setitem__(self, key, value):
        if not isinstance(key,str):
            raise ValueError("Only string type supported for key ")
        if not isinstance(value,Table.Table):
            raise ValueError("Only instance of Table supported ")
        self.ddict[key]=value
    def create_all(self):
       queries = Query.Query.create_all_querygen(
        self.engine.adapter,
        self.ddict
       )

       con = self.engine.connect(self.dbname)
       cur = con.cursor()
       try:
        for query in queries:
            cur.execute(query)

        con.commit()
        print("All tables created successfully!")
       except Exception:
           con.rollback()
           raise
       finally:
        cur.close()
        con.close()
    def delete_table(self,table_name):
       if not isinstance(table_name,str):
            raise ValueError("Must be a string ")
       
       query = Query.Query.delete_table_querygen(self.engine.adapter, table_name)
       con = self.engine.connect(self.dbname)
       cur = con.cursor()
       try:
      
        cur.execute(query)

        con.commit()
       finally:
        cur.close()
        con.close()
    def add_row(self,tbname,val):
        if not isinstance(val,list):
            raise ValueError("Must be a List ")
        query = Query.Query.add_row_querygen(self.engine.adapter, tbname, val)
        con = self.engine.connect(self.dbname)
        cur = con.cursor()
        try:
        
         cur.execute(query)

         con.commit()
        finally:
         cur.close()
         con.close()
    def add_rows(self, table_name, rows):

     queries = []

     for row in rows:

        q = Query.Query.add_row_querygen(
            self.engine.adapter,
            table_name,
            row
        )

        queries.append(q)

     con = self.engine.connect(self.dbname)
     cur = con.cursor()

     try:
        for query in queries:
            cur.execute(query)

        con.commit()

     except Exception:
        con.rollback()
        raise

     finally:
        cur.close()
        con.close()
