import csv
import io
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import gap_assessment as ga  # noqa: E402

DATA = ga.load_data()
IDS = [c["id"] for c in DATA["controls"]]
SAMPLE = ROOT / "sample" / "answers.csv"


def answers(default="yes", **changes):
    return {i: ga.Answer(changes.get(i, default), "reason") for i in IDS}


def text_of(rows, header="id,answer,note", sep=","):
    return "\n".join([header.replace(",", sep)] + [sep.join(row) for row in rows])


def full(**changes):
    return [(i, changes.get(i, "yes"), "") for i in IDS]


# --- the question data

def test_every_control_is_complete_and_used_by_a_risk():
    used = {i for r in DATA["risks"] for i in {**r["prevented_by"], **r["limited_by"]}}
    assert used == set(IDS) and len(IDS) == len(set(IDS))
    for control in DATA["controls"]:
        assert control["effort"] in ga.EFFORTS
        assert all(re.fullmatch(r"(GV|ID|PR|DE|RS|RC)\.[A-Z]{2}-\d\d", x) for x in control["csf"])
        for ref in control["iso"]:
            theme, number = map(int, ref.removeprefix("A.").split("."))
            assert 1 <= number <= {5: 37, 6: 8, 7: 14, 8: 34}[theme]


# --- reading answers

def test_reads_answers_in_any_letter_case_and_with_semicolons():
    rows = [(i.lower(), " Partly ", "x") for i in IDS]
    for sep in (",", ";"):
        read = ga.read_answers(text_of(rows, sep=sep), DATA["controls"])
        assert set(read) == set(IDS) and read["Q01"] == ga.Answer("partly", "x")


@pytest.mark.parametrize("rows, message", [
    (full()[1:], "Q01: no answer"),
    (full(Q02="maybe"), 'Q02: the answer is "maybe"'),
    (full(Q03=""), 'Q03: the answer is ""'),
    (full() + [("Q99", "yes", "")], "Q99: there is no such question"),
    (full() + [("Q01", "no", "")], "Q01: answered twice"),
    (full(Q04="not needed"), "must have a reason"),
])
def test_unclear_answers_are_refused(rows, message):
    with pytest.raises(ga.InputError, match=re.escape(message)):
        ga.read_answers(text_of(rows), DATA["controls"])


def test_wrong_columns():
    with pytest.raises(ga.InputError, match="columns"):
        ga.read_answers("a,b\n1,2", DATA["controls"])


# --- scoring

def test_nothing_in_place_gives_the_worst_score_and_everything_gives_the_lowest():
    for risk in DATA["risks"]:
        assert ga.score_risk(risk, answers("no"))[2] == risk["likelihood"] * risk["impact"]
        assert ga.score_risk(risk, answers("yes"))[2] == 1


def test_score_worked_out_by_hand():
    risk = {"likelihood": 5, "impact": 4, "prevented_by": {"Q01": 3, "Q02": 1}, "limited_by": {"Q03": 1}}
    # Likelihood: 3 of 4 points missing, so 1 + 4 x 0.75 = 4. Impact: half missing, 1 + 3 x 0.5 = 2.5.
    assert ga.score_risk(risk, answers(Q01="no", Q03="partly")) == (4, 2.5, 10)


def test_better_answers_never_raise_a_risk():
    for control in IDS:
        scores = [ga.total_risk(DATA["risks"], answers("partly", **{control: v})) for v in ("no", "partly", "yes")]
        assert scores[0] > scores[1] > scores[2]


def test_unknown_counts_as_no_and_not_needed_is_left_out():
    risks = DATA["risks"]
    assert ga.total_risk(risks, answers(Q09="unknown")) == ga.total_risk(risks, answers(Q09="no"))
    result = ga.assess(DATA, answers("no", Q20="not needed"))
    assert "Q20" not in [g["id"] for g in result["gaps"]]


@pytest.mark.parametrize("score, name", [(15, "high"), (14.9, "medium"), (8, "medium"), (7.9, "low")])
def test_levels(score, name):
    assert ga.level(score) == name


def test_first_action_really_lowers_the_risk_the_most():
    given = ga.read_answers(SAMPLE.read_text(encoding="utf-8"), DATA["controls"])
    gaps = ga.assess(DATA, given)["gaps"]
    left = {g["id"]: ga.total_risk(DATA["risks"], {**given, g["id"]: ga.Answer("yes")}) for g in gaps}
    assert min(left, key=left.get) == gaps[0]["id"]


# --- files

def test_sample_files_are_up_to_date(tmp_path):
    company = "Example Books (made-up online shop, 12 people)"
    assert ga.main(["report", str(SAMPLE), "--company", company, "--out", str(tmp_path), "--date", "2026-12-25"]) == 0
    for name in ("report.md", "risk-register.csv"):
        assert (tmp_path / name).read_text(encoding="utf-8") == (ROOT / "sample" / name).read_text(encoding="utf-8")


def test_new_file_can_be_filled_in_and_is_never_overwritten(tmp_path, capsys):
    path = tmp_path / "answers.csv"
    assert ga.main(["new", str(path)]) == 0
    rows = list(csv.DictReader(io.StringIO(path.read_text(encoding="utf-8-sig"))))
    assert [r["id"] for r in rows] == IDS
    path.write_text("my work", encoding="utf-8")
    assert ga.main(["new", str(path)]) == 2
    assert path.read_text(encoding="utf-8") == "my work"


def test_no_gaps_and_all_gaps_both_give_a_report():
    for value in ("yes", "no"):
        result = ga.assess(DATA, answers(value))
        text = ga.report("X", "2026-01-01", DATA, answers(value), result)
        assert ("Fix these first" in text) == (value == "no")


def test_notes_cannot_break_the_report_or_run_in_excel():
    given = answers("no")
    given["Q01"] = ga.Answer("no", "a | b\n<img src=x>")
    text = ga.report("X", "2026-01-01", DATA, given, ga.assess(DATA, given))
    assert "a \\| b &lt;img" in text
    assert ga.csv_cell("=HYPERLINK(1)") == "'=HYPERLINK(1)"
