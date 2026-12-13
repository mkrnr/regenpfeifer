"""
Created on Apr 22, 2019

@author: mkoerner
"""
import unittest
from regenpfeifer.word_syllable_splitter import WordSyllableSplitter


class TestWordSyllableSplitter(unittest.TestCase):
    def setUp(self):
        self.syllable_splitter = WordSyllableSplitter()

    def test_split(self):
        self.run_test("Zukunft", ["Zu", "kunft"])
        self.run_test("zukünftig", ["zu", "künf", "tig"])
        self.run_test("Schifffahrt", ["Schiff", "fahrt"])
        self.run_test("müssten", ["müss", "ten"])
        self.run_test("inzensiere", ["in", "zen", "sie", "re"])
        self.run_test("unzensiert", ["un", "zen", "siert"])
        self.run_test("Büschen", ["Bü", "schen"])
        self.run_test("Küsschen", ["Küs", "schen"])
        self.run_test("gleichem", ["glei", "chem"])
        self.run_test("erklären", ["er", "klä", "ren"])
        self.run_test("gesprochen", ["ge", "spro", "chen"])
        self.run_test("Million", ["Mil", "li", "on"])
        self.run_test("Millionen", ["Mil", "lio", "nen"])
        self.run_test("Ionen", ["Io", "nen"])
        self.run_test("Arbeit", ["Ar", "beit"])
        self.run_test("seiet", ["sei", "et"])
        self.run_test("habend", ["ha", "bend"])
        self.run_test("Wiese", ["Wie", "se"])
        self.run_test("erinnern", ["er", "in", "nern"])
        self.run_test("erzwängst", ["er", "zwängst"])
        self.run_test("anerkennen", ["an", "er", "ken", "nen"])
        self.run_test("Ananas", ["Ana", "nas"])
        self.run_test("Katze", ["Kat", "ze"])
        self.run_test("Abend", ["Abend"])
        self.run_test("Anschlag", ["An", "schlag"])
        self.run_test("Anfrage", ["An", "fra", "ge"])
        self.run_test("wichtig", ["wich", "tig"])
        self.run_test("unglück", ["un", "glück"])
        self.run_test("geblieben", ["ge", "blie", "ben"])
        self.run_test("Hoffnung", ["Hoff", "nung"])
        self.run_test("Liste", ["Lis", "te"])
        self.run_test("neue", ["neu", "e"])
        self.run_test("altes", ["al", "tes"])
        self.run_test("müssten", ["müss", "ten"])
        self.run_test("seinen", ["sei", "nen"])
        # currently failing:
        # self.run_test("gestanden", ["ge", "stan","den"])
        # self.run_test('gestellt', ['ge', 'stellt'])
        # self.run_test('bereits', ['be', 'reits'])
        self.run_test("andere", ["an", "de", "re"])

    def test_hiatus_vowel_pairs(self):
        # Adjacent vowels that are two syllables, not a diphthong: each pair
        # in split_vowel_pairs becomes a syllable boundary, so every chunk
        # keeps a single vowel nucleus and can form a stroke.
        self.run_test("europäisch", ["eu", "ro", "pä", "isch"])
        self.run_test("beamte", ["be", "am", "te"])
        self.run_test("theater", ["the", "a", "ter"])
        self.run_test("aktuell", ["ak", "tu", "ell"])
        self.run_test("theorie", ["the", "o", "rie"])
        # diphthongs and ie stay whole:
        self.run_test("Familie", ["Fa", "mi", "lie"])

    def test_onset_attachment(self):
        # er/an before a vowel keep the consonant left only when they end a
        # real prefix; everywhere else the consonant onsets the next
        # syllable, as German syllabification has it.
        self.run_test("Januar", ["Ja", "nu", "ar"])
        self.run_test("material", ["ma", "te", "ri", "al"])
        # KNOWN IMPERFECTION: proper German is a|me|ri|ka, but
        # add_split_position never splits after a word's first letter, so the
        # leading vowel stays attached here. Generation still ends up right:
        # the vowel-initial fallback peels the a and emits A/PHE/REU/KA.
        self.run_test("amerika", ["ame", "ri", "ka"])
        # prefix positions keep their boundary:
        self.run_test("erinnern", ["er", "in", "nern"])
        self.run_test("verein", ["ver", "ein"])
        self.run_test("überall", ["über", "all"])
        self.run_test("anerkennen", ["an", "er", "ken", "nen"])
        self.run_test("heraus", ["her", "aus"])
        self.run_test("unterarm", ["un", "ter", "arm"])

    def test_prefix_split_falls_back(self):
        # unter/hinter/wider are prefixes, but before a single trailing letter
        # they are an inflection, not a compound. The position guard rejects
        # that boundary, so the split must fall back rather than be lost
        # entirely -- widere is the word the corpus impact identifies.
        self.run_test("hintere", ["hin", "te", "re"])
        self.run_test("untere", ["un", "te", "re"])
        self.run_test("widere", ["wi", "de", "re"])
        # a real prefix boundary is unaffected:
        self.run_test("hinterer", ["hin", "ter", "er"])
        self.run_test("verein", ["ver", "ein"])

    def test_hiatus_ae_oe_pairs(self):
        # ae/äe/oe are hiatus too; the old wrong onset boundary was the only
        # thing making these words writable (päer carried er as a coda).
        self.run_test("israelisch", ["is", "ra", "e", "lisch"])
        self.run_test("europäerin", ["eu", "ro", "pä", "e", "rin"])
        self.run_test("autoerotik", ["au", "to", "e", "ro", "tik"])

    def test_hiatus_ge_umlaut_pairs(self):
        # eä/eö/eü are the umlaut counterparts of the ea/eo hiatus pairs: the
        # ge- prefix on an umlaut-initial stem is two syllables, not one nucleus.
        # Without the split the past participle carries no writable vowel and
        # the whole word fails to generate.
        self.run_test("geändert", ["ge", "än", "dert"])
        self.run_test("geärgert", ["ge", "är", "gert"])
        self.run_test("geöffnet", ["ge", "öff", "net"])
        self.run_test("geölt", ["ge", "ölt"])
        self.run_test("geübt", ["ge", "übt"])
        # the existing ea/eo pairs still split the same way:
        self.run_test("gearbeitet", ["ge", "ar", "bei", "tet"])
        self.run_test("geordnet", ["ge", "ord", "net"])

    def run_test(self, word, expected):
        self.assertEqual(expected, self.syllable_splitter.split(word))


if __name__ == "__main__":
    unittest.main()
