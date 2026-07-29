"""Cover image pipeline: match gates, quality gates, WebP compression."""
from __future__ import annotations

import io

from django.test import SimpleTestCase

from apps.catalog.image_pipeline import (
    COVER_MAX_EDGE,
    CoverCandidate,
    allowed_sources_for_console,
    assess_image,
    collection_mismatch,
    compress_to_webp,
    cover_title_ok,
    cover_title_reason,
    prepare_cover,
)


def _png_bytes(width: int, height: int, *, noise: bool = True) -> bytes:
    """Synthetic art: large-scale gradient (like box art) or a flat placeholder."""
    from PIL import Image, ImageDraw

    img = Image.new('RGB', (width, height), (20, 30, 40))
    if noise:
        draw = ImageDraw.Draw(img)
        bands = 8
        for i in range(bands):
            top = int(height * i / bands)
            bottom = int(height * (i + 1) / bands)
            shade = int(255 * i / max(bands - 1, 1))
            draw.rectangle([0, top, width, bottom], fill=(shade, 255 - shade, 128))
    buf = io.BytesIO()
    img.save(buf, format='PNG')
    return buf.getvalue()


def _noisy_png(width: int, height: int) -> bytes:
    """Small but byte-heavy image, so size gates do not mask dimension gates."""
    import random

    from PIL import Image

    rnd = random.Random(7)
    img = Image.new('RGB', (width, height))
    img.putdata(
        [
            (rnd.randrange(256), rnd.randrange(256), rnd.randrange(256))
            for _ in range(width * height)
        ]
    )
    buf = io.BytesIO()
    img.save(buf, format='PNG')
    return buf.getvalue()


class CoverTitleGateTests(SimpleTestCase):
    def test_rejects_wrong_sports_year(self):
        self.assertFalse(cover_title_ok('NBA 2K26', 'NBA 2K25'))
        self.assertTrue(cover_title_ok('NBA 2K26', 'NBA 2K26'))

    def test_rejects_wrong_sequel(self):
        self.assertFalse(
            cover_title_ok(
                'Call of Duty Modern Warfare 4', 'Call of Duty Modern Warfare III'
            )
        )
        self.assertFalse(
            cover_title_ok('Call of Duty Black Ops 7', 'Call of Duty Black Ops Cold War')
        )

    def test_rejects_collection_art_for_single_game(self):
        self.assertEqual(
            collection_mismatch('Mafia Definitive Edition', 'Mafia Trilogy'),
            'edition_collection candidate_is_pack',
        )
        self.assertEqual(
            collection_mismatch(
                'Crash Bandicoot Crash Team Racing',
                'Crash Bandicoot N. Sane Trilogy',
            ),
            'edition_collection candidate_is_pack',
        )

    def test_rejects_other_sub_franchise(self):
        self.assertFalse(
            cover_title_ok(
                'Call of Duty : Modern Warfare II',
                'Call of Duty®: Infinite Warfare - Free Trial',
            )
        )
        self.assertFalse(
            cover_title_ok('Call of Duty Vanguard', 'Call of Duty Ghosts')
        )
        self.assertTrue(
            cover_title_ok(
                'Call of Duty : Modern Warfare II',
                'Call of Duty®: Modern Warfare® II',
            )
        )

    def test_rejects_non_game_store_entries(self):
        self.assertEqual(
            collection_mismatch('Uncharted 4', 'Uncharted 4 Soundtrack'),
            'edition_non_game candidate',
        )
        self.assertTrue(cover_title_reason('Control', 'Control Demo'))

    def test_cross_gen_bundle_is_an_edition_not_a_pack(self):
        self.assertIsNone(
            collection_mismatch(
                'Call of Duty Modern Warfare III Cross-Gen Bundle',
                'Call of Duty®: Modern Warfare® III',
            )
        )
        self.assertTrue(
            cover_title_ok(
                'Call of Duty Modern Warfare III Cross-Gen Bundle',
                'Call of Duty®: Modern Warfare® III',
            )
        )

    def test_full_dlc_edition_keeps_base_game_art(self):
        self.assertTrue(
            cover_title_ok('Mortal Kombat 11 Ultimate Full DLC', 'Mortal Kombat 11')
        )

    def test_rejects_remaster_art_for_base_game(self):
        self.assertTrue(
            cover_title_reason(
                'Marvel\'s Spider-Man', "Marvel's Spider-Man Remastered"
            )
        )

    def test_accepts_safe_edition_difference(self):
        self.assertTrue(
            cover_title_ok('EA Sports FC 27 Ultimate Edition', 'EA Sports FC 27')
        )

    def test_rejects_dlc_pro_pack_listings(self):
        self.assertTrue(
            cover_title_reason(
                'Call of Duty Modern Warfare II',
                'Call of Duty®: Modern Warfare® II - Griffin: Pro Pack',
            )
        )

    def test_console_source_order(self):
        self.assertEqual(allowed_sources_for_console('xbox')[0], 'steam')
        self.assertEqual(allowed_sources_for_console('playstation')[0], 'ps_store')
        self.assertEqual(allowed_sources_for_console('playstation')[-1], 'wikipedia')


class ImageQualityTests(SimpleTestCase):
    def test_accepts_portrait_box_art(self):
        result = assess_image(_png_bytes(600, 900))
        self.assertTrue(result.ok, result.reason)
        self.assertEqual((result.width, result.height), (600, 900))

    def test_rejects_landscape_header(self):
        result = assess_image(_png_bytes(920, 430))
        self.assertFalse(result.ok)
        self.assertIn('landscape_art', result.reason)

    def test_rejects_low_resolution(self):
        result = assess_image(_noisy_png(120, 160))
        self.assertFalse(result.ok)
        self.assertIn('low_resolution', result.reason)

    def test_rejects_tiny_payload(self):
        result = assess_image(b'\x89PNG\r\n\x1a\n' + b'0' * 100)
        self.assertFalse(result.ok)
        self.assertEqual(result.reason, 'too_small_bytes')

    def test_rejects_blank_placeholder(self):
        result = assess_image(_png_bytes(600, 900, noise=False))
        self.assertFalse(result.ok)
        self.assertEqual(result.reason, 'blank_placeholder')

    def test_rejects_non_image_bytes(self):
        self.assertFalse(assess_image(b'not-an-image').ok)


class WebpCompressionTests(SimpleTestCase):
    def test_compresses_to_webp_and_downscales(self):
        raw = _png_bytes(1600, 2400)
        out, meta = compress_to_webp(raw)
        self.assertTrue(meta['compressed'])
        self.assertEqual(meta['image_format'], 'WEBP')
        self.assertEqual(out[:4], b'RIFF')
        self.assertLessEqual(max(meta['width'], meta['height']), COVER_MAX_EDGE)
        self.assertLess(len(out), len(raw))

    def test_prepare_cover_rejects_bad_art_before_compressing(self):
        data, assessment = prepare_cover(_png_bytes(920, 430))
        self.assertEqual(data, b'')
        self.assertFalse(assessment.ok)

    def test_prepare_cover_returns_webp_for_good_art(self):
        data, assessment = prepare_cover(_png_bytes(600, 900))
        self.assertTrue(assessment.ok)
        self.assertEqual(data[:4], b'RIFF')
        self.assertEqual(assessment.meta['image_format'], 'WEBP')


class CoverCandidateTests(SimpleTestCase):
    def test_candidate_defaults(self):
        cand = CoverCandidate(url='https://example.com/a.jpg')
        self.assertEqual(cand.source, '')
        self.assertEqual(cand.source_title, '')
