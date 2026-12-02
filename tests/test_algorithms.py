import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from algorithms import apriori,eclat,rules_from_itemsets
from analysis import parse_csv
class TestMethods(unittest.TestCase):
 def test_agreement(self):
  baskets=[{'A','B'},{'A','B','C'},{'A','C'},{'B','C'},{'A','B'}]
  a=apriori(baskets,.2);e=eclat(baskets,.2)
  self.assertEqual(a,e)
  self.assertEqual(a[frozenset(['A','B'])],3)
 def test_rules(self):
  b=[{'A','B'},{'A','B'},{'A'},{'B'}];r=rules_from_itemsets(apriori(b,.25),4,0,0)
  self.assertTrue(any(x['antecedent']=='A' and x['consequent']=='B' for x in r))
 def test_parse(self):
  b,s=parse_csv('Order_ID,Produkti,Sasia\n1,A,1\n,B,1\n2,A,-1\n')
  self.assertEqual(s['orders'],1);self.assertEqual(s['excluded_rows'],1)
if __name__=='__main__':unittest.main()
