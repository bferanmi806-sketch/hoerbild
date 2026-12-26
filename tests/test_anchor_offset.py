"""Anchor times round-trip through LRC offset handling."""

import unittest

import lyrics_sync as ls


class AnchorOffsetTests(unittest.TestCase):
    def test_anchor_round_trip_with_or_without_existing_timestamps(self):
        for header, expected_offset in (
            ('[offset:+500]', 0.5), ('[offset:-750]', -0.75),
            ('[offset:abc]', 0.0), ('[offset:nan]', 0.0),
            ('[offset:inf]', 0.0), ('', 0.0),
        ):
            for existing in ('', '[00:12.00]'):
                with self.subTest(header=header, existing=existing):
                    rows = [header, existing + 'Second line']
                    offset = ls.lrc_offset_seconds('\n'.join(rows))
                    self.assertEqual(offset, expected_offset)
                    rows[1] = ls.set_anchor_in_line(rows[1], 40.0 + offset)
                    _, timeline = ls.build_timeline('\n'.join(rows))
                    self.assertEqual(timeline[0]['t'], 40.0)

    def test_non_offset_metadata_is_ignored(self):
        self.assertEqual(ls.lrc_offset_seconds('[ar:Artist]\nPlain line'), 0.0)


if __name__ == '__main__':
    unittest.main()
