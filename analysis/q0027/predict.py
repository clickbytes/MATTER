"""Q-0027: the prediction, frozen before run.py exists. Writes analysis/q0027/manifest.json. Shares no code with run.py.

One field, six situations, two domains, four methods; what each method makes explicit is measured by the pairs of situations whose native
outputs are equal (15 pairs), by the conventions the case author adds, and by the host's work. The core extends the encoding of Q-0005 by
one concept (a search record) and uses no new operation if the six situations are kept apart by a program of the six instructions.
"""

import itertools
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))

SITUATIONS = {
    "known": "a value is known (origins: the length of a chain that was found; astro: the magnitude of a source that was found)",
    "searched_not_found": "searched within a stated scope on a stated date and nothing was found, by a search with no stated sensitivity (origins: 41 dated literature queries; astro: a novelty search of a catalogue)",
    "not_searched": "no search was made",
    "measured_negative": "a search designed to detect, with a stated sensitivity, found nothing (origins: an assay with a detection limit; astro: a survey with a limiting depth)",
    "inapplicable": "the field is not defined for the object (origins: a chain length of a non-polymer; astro: a redshift of a laboratory source)",
    "absent": "no statement about the object mentions the field",
}
PAIRS = ["%s~%s" % p for p in itertools.combinations(sorted(SITUATIONS), 2)]

DOMAINS = {
    "origins": "the same six situations for the field 'a chain is found' of one object, as in claim 78 of fate-of-carbon (a register of 41 dated queries) and the supplement of recurrent-abiogenesis",
    "astro": "the same six situations for the field 'the object is new' of one source, with a survey that has a scope, a depth and a date (vocabularies/astro.toml)",
}

METHODS = {
    "SQL-record": "sqlite3; one row obj(value), the value NULL unless known; a measured negative is recorded as the measured value 0 (the one convention); the answer is SELECT value FROM obj; an absent field has no column",
    "PY-dict": "a dict {'value': None}; a measured negative is recorded as the measured value 0 (the one convention); the answer is d['value']; an absent field has no key",
    "SQL-searches": "sqlite3; a table objects(id, value, applicable) and a table searches(object, scope, date, sensitivity); the answer is one SELECT with a CASE that returns one of six class names, the order of the tests being the reader's; an absent object has no row in objects",
    "CORE": "the pinned core; an object entity with label 0 to the value, label 1 to a search record, label 2 to a marker of inapplicability; a search record entity with label 0 to the scope, 1 to the date, 2 to the sensitivity (null if none), 3 to a hit (null if none); one program of the six instructions reads the object and leaves a class token in register 14; the same program for both domains",
}

PREDICTED_OUTPUTS = {
    "SQL-record": {"known": "[12]", "searched_not_found": "[None]", "not_searched": "[None]", "measured_negative": "[0]", "inapplicable": "[None]", "absent": "ERR:OperationalError"},
    "PY-dict": {"known": "12", "searched_not_found": "None", "not_searched": "None", "measured_negative": "0", "inapplicable": "None", "absent": "ERR:KeyError"},
    "SQL-searches": {s: s for s in SITUATIONS},
    "CORE": {s: s for s in SITUATIONS},
}
PREDICTED_COLLAPSED_PAIRS = {"SQL-record": 3, "PY-dict": 3, "SQL-searches": 0, "CORE": 0}
PREDICTED_COLLAPSED_WHICH = ["inapplicable~not_searched", "inapplicable~searched_not_found", "not_searched~searched_not_found"]
CONVENTIONS = {
    "SQL-record": "1: a measured negative recorded as the value 0",
    "PY-dict": "1: a measured negative recorded as the value 0",
    "SQL-searches": "3: the layout of objects (value, applicable), the layout of searches (scope, date, sensitivity), the order of the tests in the CASE",
    "CORE": "3: the layout of the object entity (value, search record, inapplicable marker), the layout of the search record entity (scope, date, sensitivity, hit), the order of the tests in the reader's program",
}

LIMITS = {
    "register_as_entities": "a scope held as a chain of its queries, one entity per query, with the object and the search record: 30 queries halt (32 entities), 31 and 41 end in out of memory at entity 32; SQL-searches holds 41 rows",
    "chain_30": "HALTED", "chain_31": "FAILED/OOM", "chain_41": "FAILED/OOM",
}

RULE = ("Written here, before any baseline or core run. Nothing is gained on a distinction if some baseline collapses no pair of the 15 with no more conventions than the core needed "
        "(the rule of I-0027). Nothing is gained on the whole case if that holds and the core needs no new operation. If the core needs a new operation to hold the scope, "
        "or the search record needs different programs in the two domains, that counts against part 2 and is recorded as a result (D-0009). "
        "If every baseline collapses a pair that the core does not, with a convention that the baseline would need and the core did not, that distinction is the part the form adds.")

PREDICTED_VERDICT = {
    "distinctions": "nothing gained: SQL-searches collapses 0 of 15 pairs with 3 conventions, the core 0 of 15 with 3",
    "part_2": "no new operation is needed for the six situations; the same program serves both domains",
    "limit": "the register of 41 queries does not fit on the core as entities; the core holds a scope as one entity and the register stays with the host (D-0007)",
}


def main():
    manifest = {
        "format": "matter-case-manifest/1", "case": "CTX-F, searched within a scope and not found", "question": "Q-0027",
        "frozen": "2026-12-09, before run.py exists and before any baseline or core run of this case",
        "core": {"revision": "5e6eeb9bd3b2f26028be299f1eb59fb1355a8975", "entity_limit": 32, "labels_per_entity": 4, "registers": 16},
        "situations": SITUATIONS, "pairs": PAIRS, "domains": DOMAINS, "methods": METHODS,
        "expected": {"outputs": PREDICTED_OUTPUTS, "collapsed_pairs": PREDICTED_COLLAPSED_PAIRS, "collapsed_which_for_the_record_and_the_dict": PREDICTED_COLLAPSED_WHICH,
                     "conventions": CONVENTIONS, "limits": LIMITS,
                     "core_runs": {"programs": 6, "runs": 12, "all_halt": True, "same_program_text_in_both_domains": True, "opcodes_beyond_the_six": 0}},
        "rule": RULE, "predicted_verdict": PREDICTED_VERDICT,
        "not_predicted": ["instructions executed and entities used by the core per situation (reported)", "the host's work by kind (reported)"],
        "not_tested": ["a real search register read from fate-of-carbon (a stated scope is one entity here)", "the sensitivity as a number (an entity stands for it)",
                       "more than one search of one object", "a units library or a named provenance tool as a baseline"],
        "seed": "none: nothing is random",
    }
    with open(os.path.join(HERE, "manifest.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, indent=1, sort_keys=True)
        f.write("\n")
    print("wrote analysis/q0027/manifest.json")


if __name__ == "__main__":
    main()
