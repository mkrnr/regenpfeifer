# regenpfeifer

This repo contains code for creating the Regenpfeifer dictionary for German real-time stenography.

The latest Regenpfeifer dictionary is included in the [plover_regenpfeifer](https://pypi.org/project/plover-regenpfeifer/) plugin that can be installed via the [Plover Plugins Manager](https://plover.readthedocs.io/en/latest/plugins.html).


## Usage

The main entry point for creating the dictionary is [dictionary_generator.py](regenpfeifer/dictionary_generator.py).
It takes a file containing words and their grammatical form such as [wortformliste.csv](https://github.com/mkrnr/wortformliste/blob/master/wortformliste.csv) and generates the dictionary in parallel across all cores (~30 minutes on a 12-core machine; the output is deterministic and independent of worker count).
To run the program, the dependencies listed in [requirements.txt](requirements.txt) need to be installed.

From the repository root:

```sh
python -m regenpfeifer.dictionary_generator wortformliste.csv out.json
```

Optional flags: `--log unmatched.log` writes unmatched words and outline
collisions, `--workers N` limits the process count, `--limit N` generates only
the first N words of the main list (see `--help`).

### Extra word lists

`--extra-words more.csv` (repeatable) generates the words of another list in
the same `word,type` format after the main list. They only fill outlines the
main list left free and are not used for compound splitting, so every entry of
a build without them stays the same. A word that is also in the main list is
ignored.

[named_entities.csv](regenpfeifer/assets/word_lists/named_entities.csv) is a
small list of countries, cities and surnames that are missing from
wortformliste.csv:

```sh
python -m regenpfeifer.dictionary_generator wortformliste.csv out.json \
    --extra-words regenpfeifer/assets/word_lists/named_entities.csv
```



## Development

### Setup

The best way to set up the python environment is using a python virtual environment such as [venv](https://docs.python.org/3/library/venv.html).
Once the environment is activated, you can install the required liraries with:
```commandline
pip install -r requirements.txt
```

### Tests

There are a number of unittests that also give a good idea on how the individual classes word.
They can be run with:
```commandline
pytest
```

### Formatting

Code formatting is done with `black`:
```commandline
black .
```

We also use `flake8`:
```commandline
flake8 --exclude venv
```

And `mypy`:
```commandline
mypy --ignore-missing-imports --exclude venv .
```
Missing imports are ignored because of `marisa_trie`.

The checks can also be executed at once with `soucre run_checks.sh`.
