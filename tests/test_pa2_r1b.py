import json
import unittest
from tempfile import TemporaryDirectory
from unittest.mock import patch
from pathlib import Path
from src.pa2_r1b import (ClauseExtraction, read_sections, fixture_extract,
  check_provenance, process, demo_scenarios, extract_with_retries)
from pydantic import ValidationError

class TestPA2R1B(unittest.TestCase):
    def setUp(self):
        self.source = read_sections()[0]
        temp = self.enterContext(TemporaryDirectory())
        self.enterContext(patch('src.pa2_r1b.OUTPUT', Path(temp)))

    def test_numeric_fields_preserve_source(self):
        by_id = {row['source_id']: row for row in read_sections()}
        fees = by_id['CTR-001::FEES']
        self.assertEqual(fixture_extract(fees).amount_mentioned, 'EUR 120,000')
        service = by_id['CTR-001::SERVICE_LEVEL']
        correct = fixture_extract(service)
        self.assertIn('99.90%', correct.evidence_quote)
        wrong = correct.model_copy(update={'percentage_mentioned': '99.91%'})
        with self.assertRaisesRegex(ValueError, 'Numeric mention'):
            check_provenance(wrong, service)

    def test_shared_sections_25(self):
        records=read_sections()
        self.assertEqual(len(records),25)
        self.assertEqual(len({x['source_id'] for x in records}),25)
    def test_five_contracts(self):
        self.assertEqual(len({x['contract_id'] for x in read_sections()}),5)
    def test_valid_fixture(self):
        d=fixture_extract(self.source)
        self.assertIs(check_provenance(d,self.source),d)
    def test_invalid_category(self):
        d=fixture_extract(self.source).model_dump();d['category']='INVALID'
        with self.assertRaises(ValidationError):ClauseExtraction.model_validate(d)
    def test_review_requires_reason(self):
        d=fixture_extract(self.source).model_dump();d['requires_review']=True
        with self.assertRaises(ValidationError):ClauseExtraction.model_validate(d)
    def test_source_id_mismatch(self):
        d=fixture_extract(self.source).model_dump();d['source_id']='FAKE'
        with self.assertRaisesRegex(ValueError,'Provenance'):check_provenance(ClauseExtraction(**d),self.source)
    def test_fabricated_quote(self):
        d=fixture_extract(self.source).model_dump();d['evidence_quote']='Does not appear anywhere'
        with self.assertRaisesRegex(ValueError,'Evidence'):check_provenance(ClauseExtraction(**d),self.source)
    def test_three_demo_scenarios(self):
        p=demo_scenarios();self.assertEqual(p['scenarios'],3)
        vals=json.loads(Path(p['file']).read_text())
        self.assertEqual([x['status'] for x in vals['scenarios']],['ok','review','error'])
    def test_offline_one_row_each(self):
        out=process('offline',limit=3,sleeper=lambda _:None)
        self.assertEqual(out['input_records'],out['output_records'])
        self.assertEqual(out['input_records'],3)
        self.assertEqual(out['mode'],'offline')
    def test_error_retained_as_row(self):
        def fail(_):raise ValueError('Bad request injected')
        out=process('offline',limit=2,provider=fail,sleeper=lambda _:None)
        self.assertEqual(out['errors'],2);self.assertEqual(out['output_records'],2)
    def test_bounded_timeout_attempts(self):
        n=[]
        def fail(_):n.append(1);raise TimeoutError()
        with self.assertRaises(TimeoutError):extract_with_retries(self.source,fail,sleeper=lambda _:None)
        self.assertEqual(len(n),3)
    def test_bad_request_no_retry(self):
        n=[]
        def fail(_):n.append(1);raise ValueError('Invalid source')
        with self.assertRaises(ValueError):extract_with_retries(self.source,fail,sleeper=lambda _:None)
        self.assertEqual(len(n),1)

if __name__=='__main__':unittest.main()
