"""Regression tests: hiatus-vowel words generate end to end."""
from regenpfeifer.stroke_generator import StrokeGenerator


class TestHiatusGeneration:
    def setup_method(self):
        self.stroke_generator = StrokeGenerator([])

    def test_hiatus_words_generate(self):
        # Two adjacent vowels in separate syllables left the pair inside one
        # chunk (two nuclei -> no valid stroke), so none of these generated.
        for word, word_type, expected in [
            ("Januar", "sg", "SKWRA/TPHU/AR"),
            ("europäisch", "adj", "OEU/RO/PAE/EURB"),
            ("gearbeitet", "ppart", "TKPWE/AR/PWAEU/TET"),
            ("aktuell", "adj", "ABG/TU/EL"),
            ("Material", "sg", "PHA/TE/REU/AL"),
            ("Situation", "sg", "SEU/TU/A/TEU/OPB"),
            ("Theater", "sg", "THE/A/TER"),
            ("Beamte", "sg", "PWE/APL/TE"),
            # splitter keeps the leading vowel attached (ame/ri/ka), but the
            # vowel-initial fallback recovers the proper a|me|ri|ka outline:
            ("Amerika", "sg", "A/PHE/REU/KA"),
        ]:
            strokes = self.stroke_generator.generate(word, word_type)
            assert expected in strokes, f"{word}: {strokes}"

    def test_ge_umlaut_hiatus_words_generate(self):
        # eä/eö/eü: a ge- prefix on an umlaut-initial stem is two syllables.
        # These asserted the *outline*, not just the split, because the fix's
        # payoff is that the word generates at all -- a downstream matcher or
        # aggregation regression could still return no strokes while the
        # splitter test stays green. Einnahmeüberschuss also exercises an e|ü
        # compound seam.
        for word, word_type, expected in [
            ("geändert", "ppart", "TKPWE/AEPB/TKERT"),
            ("geärgert", "ppart", "TKPWE/AER/TKPWERT"),
            ("geöffnet", "ppart", "TKPWE/OEFPBT"),
            ("geölt", "ppart", "TKPWE/OELT"),
            ("geübt", "ppart", "TKPWE/OUBT"),
            ("Einnahmeüberschuss", "sg", "AEUPB/TPHA/PHE/OURB/SHUS"),
        ]:
            strokes = self.stroke_generator.generate(word, word_type)
            assert expected in strokes, f"{word}: {strokes}"

    def test_diphthongs_unaffected(self):
        # eu/au/ei stay single-nucleus chunks.
        assert self.stroke_generator.generate("Baum", "sg")
        assert self.stroke_generator.generate("heute", "adv")
        assert self.stroke_generator.generate("kein", "pron")
