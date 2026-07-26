from __future__ import annotations

import io

from django.test import SimpleTestCase

from apps.partner.excel import build_sample_workbook, parse_catalog_workbook


class PartnerExcelTests(SimpleTestCase):
    def test_sample_roundtrip(self):
        raw = build_sample_workbook()
        rows = parse_catalog_workbook(io.BytesIO(raw))
        self.assertGreaterEqual(len(rows), 2)
        self.assertEqual(rows[0]['console'], 'playstation')
        caps = {o['capacity'] for o in rows[0]['offers']}
        self.assertEqual(caps, {1, 2, 3})
