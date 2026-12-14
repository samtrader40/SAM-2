import unittest
from unittest.mock import patch
from sam_runtime.readiness import collect_readiness,REQUIRED_RELATIONS

class _Cursor:
 def __init__(self): self.calls=0
 def __enter__(self): return self
 def __exit__(self,*args): return False
 def execute(self,*args): self.calls+=1
 def fetchone(self): return (1,)
 def fetchall(self): return [(x,x) for x in REQUIRED_RELATIONS]
class _Connection:
 def __enter__(self): self.cursor_value=_Cursor(); return self
 def __exit__(self,*args): return False
 def cursor(self): return self.cursor_value

class ReadinessTests(unittest.TestCase):
 @patch("sam_runtime.readiness.connection",return_value=_Connection())
 def test_ready_when_all_contract_relations_exist(self,_):
  self.assertEqual(collect_readiness("postgresql://example")["status"],"ready")
if __name__=="__main__":unittest.main()
