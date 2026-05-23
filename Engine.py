import Adapters as ad
class Engine:
    def __init__(self,  **kwarg):
        self.host=kwarg["host"]
        self.port=kwarg["port"]
        self.username=kwarg["username"]
        self.password=kwarg["password"]
        self.dialect=kwarg["dialect"]
        self.adapter=kwarg["adapter"]
    def connect(self,dbname):
        a=ad.Adapter(self.adapter)
        return a.connect(dbname,self.host,self.port,self.username,self.password)
    

