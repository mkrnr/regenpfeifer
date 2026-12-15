"""Extra word lists only add entries: a build with them contains every entry of
the build without them, unchanged."""

import json
import os

from regenpfeifer import dictionary_generator

MAIN_WORDS = [
    ("klein", "pred"),
    ("Haus", "sg"),
    ("Boot", "sg"),
    ("Hausboot", "sg"),
    ("unterhalten", "inf"),
]

NAMED_ENTITIES = os.path.join(
    os.path.dirname(os.path.abspath(dictionary_generator.__file__)),
    "assets",
    "word_lists",
    "named_entities.csv",
)


def _write(path, words):
    with open(path, "w", encoding="utf8") as f:
        for word, word_type in words:
            f.write(f"{word},{word_type}\n")
    return str(path)


def _build(tmp_path, name, main, extras=()):
    output = tmp_path / name
    dictionary_generator.generate(
        main, str(output), workers=1, extra_word_list_paths=extras
    )
    with open(output, encoding="utf8") as f:
        return json.load(f)


class TestExtraWordLists:
    def test_extra_words_only_add_entries(self, tmp_path):
        main = _write(tmp_path / "main.csv", MAIN_WORDS)
        extra = _write(tmp_path / "extra.csv", [("Berlin", "sg"), ("Klein", "sg")])

        without = _build(tmp_path, "without.json", main)
        with_extra = _build(tmp_path, "with.json", main, [extra])

        for outline, word in without.items():
            assert with_extra[outline] == word
        added = {o: w for o, w in with_extra.items() if o not in without}
        assert added == {"PWER/HREUPB": "Berlin"}

    def test_extra_word_does_not_take_a_claimed_outline(self, tmp_path):
        # "Klein" generates the same outline as "klein", which the main list
        # already claimed, so the name stays without an outline.
        main = _write(tmp_path / "main.csv", MAIN_WORDS)
        extra = _write(tmp_path / "extra.csv", [("Klein", "sg")])

        with_extra = _build(tmp_path, "with.json", main, [extra])

        assert with_extra["KHRAEUPB"] == "klein"
        assert "Klein" not in with_extra.values()

    def test_repeated_word_keeps_main_position_and_type(self, tmp_path):
        extra = _write(tmp_path / "extra.csv", [("Haus", "pl"), ("Berlin", "sg")])

        words = dictionary_generator._append_extra_words(
            [("Haus", "sg"), ("klein", "pred")], [extra]
        )

        assert words == [("Haus", "sg"), ("klein", "pred"), ("Berlin", "sg")]

    def test_limit_applies_to_the_main_list_only(self, tmp_path):
        main = _write(tmp_path / "main.csv", MAIN_WORDS)
        extra = _write(tmp_path / "extra.csv", [("Berlin", "sg")])
        output = tmp_path / "out.json"

        dictionary_generator.generate(
            main, str(output), workers=1, limit=1, extra_word_list_paths=[extra]
        )

        with open(output, encoding="utf8") as f:
            words = set(json.load(f).values())
        assert "klein" in words and "Berlin" in words and "Haus" not in words


class TestNamedEntitiesFile:
    def test_rows_are_word_and_type_without_repeats(self):
        with open(NAMED_ENTITIES, encoding="utf8") as f:
            rows = [line.rstrip("\n").split(",") for line in f]
        assert all(len(row) == 2 and all(row) for row in rows)
        words = [word for word, _ in rows]
        assert len(words) == len(set(words))
