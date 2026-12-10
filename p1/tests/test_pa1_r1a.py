import unittest, tempfile, csv
from pathlib import Path
from src.pa1_experiment import load_rows, prompt_for, normalize, run, compare, LABELS

class PA1R1ATests(unittest.TestCase):
    def test_shared_ids_taxonomy(self):
        r=load_rows();self.assertEqual(len(r),50)
        self.assertEqual(len({x['clause_id'] for x in r}),50)
        self.assertEqual({x['section'] for x in r},set(LABELS))
    def test_prompt_no_gold_label_leak(self):
        row=load_rows()[0]
        for variant in ('zero_shot','few_shot','guided'):
            prompt=prompt_for(variant,row['clause_text'])
            self.assertIn(row['clause_text'],prompt)
            self.assertNotIn('{{CLAUSE}}',prompt)
    def test_normalization(self):
        self.assertEqual(normalize('SERVICE LEVEL'),'SERVICE LEVEL')
        self.assertEqual(normalize('Something else'), 'INVALID')
    def test_full_offline_and_compare(self):
        with tempfile.TemporaryDirectory() as d:
            for v in ('zero_shot','few_shot','guided'):run(v,'offline',50,d)
            report=compare(d)
            self.assertEqual(len(report),3)
            self.assertTrue(all(x['n']==50 for x in report))
            self.assertTrue(all(x['origin']=='keyword_heuristic_not_llm' for x in report))
if __name__=='__main__':unittest.main()
