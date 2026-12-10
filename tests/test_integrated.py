import unittest
from tempfile import TemporaryDirectory
from unittest.mock import patch
from pathlib import Path
from src.pipeline import ROOT,rows,sections,pa2,pa3,pa4,exact_match,token_f1
class IntegratedTests(unittest.TestCase):
 def setUp(self):
  temp = self.enterContext(TemporaryDirectory())
  output = Path(temp)
  self.enterContext(patch('src.pipeline.OUT', output))
  self.enterContext(patch('src.pa2_r1b.OUTPUT', output))

 def test_25_sections(self):self.assertEqual(len(sections()),25)
 def test_25_questions(self):
  q=rows(ROOT/'data/golden_25.csv');self.assertEqual(len(q),25);self.assertEqual(len({x['question_id'] for x in q}),25)
  self.assertTrue(all(x['expected_source_id'] in {s['source_id'] for s in sections()} for x in q))
 def test_pa2(self):self.assertEqual(pa2()['output_records'],25)
 def test_pa3(self):self.assertEqual(pa3()['questions'],25)
 def test_pa4(self):
  pa3();m=pa4();self.assertEqual(m['questions'],25);self.assertEqual(m['scored_generation_count'],0)
 def test_metric(self):self.assertEqual(exact_match('EUR 120,000','EUR 120,000'),1);self.assertAlmostEqual(token_f1('red blue','red blue'),1)
if __name__=='__main__':unittest.main()
