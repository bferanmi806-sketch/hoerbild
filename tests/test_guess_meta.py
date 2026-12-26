import sys
import types
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# vocals.py imports the audio stack at module level, but guess_meta()
# never touches it. Stub the heavy modules when they are not installed so
# these tests also run in a plain Python environment without audio support.
for _name in ("librosa", "numpy"):
    try:
        __import__(_name)
    except ImportError:
        _stub = types.ModuleType(_name)
        if _name == "numpy":
            _stub.inf = float("inf")  # used at module level in vocals.py
        sys.modules[_name] = _stub

import lyrics_sync as ls


class TestGuessMeta(unittest.TestCase):
    def test_song_directly_in_generic_folder(self):
        self.assertEqual(
            ls.guess_meta("/home/anna/Music/Morning Light.mp3")[:2],
            ("", "Morning Light"),
        )
        self.assertEqual(
            ls.guess_meta("/home/anna/Downloads/Morning Light.mp3")[:2],
            ("", "Morning Light"),
        )

    def test_artist_album_song_structure(self):
        self.assertEqual(
            ls.guess_meta("/home/anna/Music/Some Artist/Some Album/Song.mp3")[:2],
            ("Some Artist", "Song"),
        )


if __name__ == "__main__":
    unittest.main()
