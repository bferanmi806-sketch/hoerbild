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
        app.nb.select(2)
        app.update()

        def assert_tags_visible():
            tab = app.nametowidget(app.nb.tabs()[2])
            bottom = tab.winfo_rooty() + tab.winfo_height()
            for chip in app._tag_chips.values():
                assert chip.winfo_rooty() + chip.winfo_height() <= bottom

        app.eindruck = {"regler": {"energie": 75}, "tags": ["fröhlich"],
                        "markierungen": [{"zeit_s": 2.5, "art": "gaensehaut"}],
                        "notiz": "Test"}
        app._apply_eindruck_to_ui()
        original = copy.deepcopy(app.eindruck)
        chip = app._tag_chips["fröhlich"]
        assert chip.active and chip.text == "fröhlich"
        assert_tags_visible()

        app._language_choice.focus_force()
        app.update()
        app._language_var.set("English")
        app._language_choice.event_generate("<<ComboboxSelected>>")
        app.update()
        assert app.focus_get() is app and not app._typing()
        assert_tags_visible()
        assert chip.active and chip.text == "fröhlich" and chip._label == "cheerful"
        assert "Goosebumps" in app.mark_list.get(0)
        assert app.eindruck == original
        assert i18n.load_language(settings) == "en"

        app._language_var.set("Deutsch")
        app._change_impression_language()
        app.update()
        assert_tags_visible()
        assert chip.active and chip._label == "fröhlich"
        assert "Gänsehaut" in app.mark_list.get(0)
        assert app.eindruck == original
        assert i18n.load_language(settings) == "de"
    finally:
        app.destroy()
