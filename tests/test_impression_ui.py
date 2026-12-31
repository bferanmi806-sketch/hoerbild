import copy
import sys
import tkinter as tk
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


def test_switching_language_keeps_impression_keys_and_selections(tmp_path, monkeypatch):
    try:
        probe = tk.Tk()
        probe.destroy()
    except tk.TclError:
        pytest.skip("Tk display unavailable")

    import impression_i18n as i18n
    from hoerbild_app import HoerbildApp

    settings = tmp_path / "settings.json"
    monkeypatch.setattr(i18n, "settings_path", lambda: settings)
    app = HoerbildApp()
    try:
        app.eindruck = {"regler": {"energie": 75}, "tags": ["fröhlich"],
                        "markierungen": [{"zeit_s": 2.5, "art": "gaensehaut"}],
                        "notiz": "Test"}
        app._apply_eindruck_to_ui()
        original = copy.deepcopy(app.eindruck)
        chip = app._tag_chips["fröhlich"]
        assert chip.active and chip.text == "fröhlich"

        app._language_var.set("English")
        app._change_impression_language()
        assert chip.active and chip.text == "fröhlich" and chip._label == "cheerful"
        assert "Goosebumps" in app.mark_list.get(0)
        assert app.eindruck == original
        assert i18n.load_language(settings) == "en"

        app._language_var.set("Deutsch")
        app._change_impression_language()
        assert chip.active and chip._label == "fröhlich"
        assert "Gänsehaut" in app.mark_list.get(0)
        assert app.eindruck == original
        assert i18n.load_language(settings) == "de"
    finally:
        app.destroy()
