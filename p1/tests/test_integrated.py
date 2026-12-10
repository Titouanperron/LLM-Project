import unittest
from tempfile import TemporaryDirectory
from unittest.mock import patch
from pathlib import Path
from src.pipeline import ROOT,rows,sections,pa1,pa2,pa3,pa4,exact_match,token_f1
class IntegratedTests(unittest.TestCase):
 def setUp(self):
  temp = self.enterContext(TemporaryDirectory())
  self.enterContext(patch('src.pipeline.OUT', Path(temp)))
 def test_50_clauses(self):
  r=rows(ROOT/'data/clauses_50.csv');self.assertEqual(len(r),50);self.assertEqual(len({x['clause_id'] for x in r}),50)
 def test_25_sections(self):self.assertEqual(len(sections()),25)
 def test_25_questions(self):
  q=rows(ROOT/'data/golden_25.csv');self.assertEqual(len(q),25);self.assertEqual(len({x['question_id'] for x in q}),25)
  self.assertTrue(all(x['expected_source_id'] in {s['source_id'] for s in sections()} for x in q))
 def test_pa1(self):self.assertEqual(pa1()['records'],50)
 def test_pa2(self):self.assertEqual(pa2()['records'],25)
 def test_pa3(self):self.assertEqual(pa3()['questions'],25)
 def test_pa4(self):
  pa3();m=pa4();self.assertEqual(m['questions'],25);self.assertEqual(m['scored_generation_count'],0)
 def test_metric(self):self.assertEqual(exact_match('EUR 120,000','EUR 120,000'),1);self.assertAlmostEqual(token_f1('red blue','red blue'),1)
if __name__=='__main__':unittest.main()
