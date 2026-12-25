#!/usr/bin/env python3
"""Security gap assessment and risk register for a small company.

The program works in three steps:
  1. read    - load the questions (data/controls.json) and the company's answers
  2. assess  - find the gaps, score the risks, and work out what to fix first
  3. write   - make a Markdown report and a risk register that opens in Excel

It is a first self-check. It is not an audit and does not give a certificate.
"""

import argparse
import csv
import io
import json
import sys
from dataclasses import dataclass
from datetime import date
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data" / "controls.json"

# ----------------------------------------------------------------- 1. read

# How much of the control is missing. "unknown" counts as missing, because
# nobody can rely on a protection that nobody is sure about.
MISSING = {"yes": 0.0, "partly": 0.5, "no": 1.0, "unknown": 1.0}
NOT_NEEDED = "not needed"
FUNCTIONS = {"GV": "Govern", "ID": "Identify", "PR": "Protect",
             "DE": "Detect", "RS": "Respond", "RC": "Recover"}
EFFORTS = ["low", "medium", "high"]


class InputError(Exception):
    """Something is wrong in a file that the user gave us."""


@dataclass
class Answer:
    value: str
    note: str = ""


def load_data(path=DATA):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def read_answers(text, controls):
    """Read the filled-in CSV. Every question must have a clear answer."""
    first_line = text.split("\n", 1)[0]
    # Excel uses ";" instead of "," in some countries.
    rows = csv.DictReader(io.StringIO(text), delimiter=";" if first_line.count(";") > first_line.count(",") else ",")
    if not {"id", "answer"} <= set(rows.fieldnames or []):
        raise InputError('The first line must have the columns "id" and "answer".')
    known, answers, problems = {c["id"] for c in controls}, {}, []
    for row in rows:
        key = (row["id"] or "").strip().upper()
        value = " ".join((row["answer"] or "").lower().split())
        note = (row.get("note") or "").strip()
        if not key and not value:
            continue
        if key not in known:
            problems.append(f"{key or 'empty id'}: there is no such question")
        elif key in answers:
            problems.append(f"{key}: answered twice")
        elif value not in MISSING and value != NOT_NEEDED:
            problems.append(f'{key}: the answer is "{value}", use {", ".join(MISSING)} or {NOT_NEEDED}')
        elif value == NOT_NEEDED and not note:
            problems.append(f'{key}: "{NOT_NEEDED}" must have a reason in the note')
        if key in known:
            answers.setdefault(key, Answer(value, note))
    problems += [f"{key}: no answer" for key in sorted(known - set(answers))]
    if problems:
        raise InputError("Please fix the answers file:\n  " + "\n  ".join(problems))
    return answers


# --------------------------------------------------------------- 2. assess


def missing_share(weights, answers):
    """0.0 = everything in place, 1.0 = nothing in place. `weights` says how much
    each control matters, for example {"Q09": 3, "Q12": 1}."""
    used = {i: weight for i, weight in weights.items() if answers[i].value != NOT_NEEDED}
    if not used:
        return 0.0
    return sum(MISSING[answers[i].value] * weight for i, weight in used.items()) / sum(used.values())


def scale(worst, share):
    """Move a 1 to 5 score down from its worst value as controls are added.
    It never goes below 1, because no control removes a risk completely."""
    return 1 + (worst - 1) * share


def level(score):
    return "high" if score >= 15 else "medium" if score >= 8 else "low"


def score_risk(risk, answers):
    """Risk = likelihood x impact. Some controls make a problem less likely
    (prevented_by), others make it hurt less (limited_by)."""
    likelihood = scale(risk["likelihood"], missing_share(risk["prevented_by"], answers))
    impact = scale(risk["impact"], missing_share(risk["limited_by"], answers))
    return likelihood, impact, likelihood * impact


def total_risk(risks, answers):
    return sum(score_risk(risk, answers)[2] for risk in risks)


def assess(data, answers):
    controls, risks = data["controls"], data["risks"]
    now = total_risk(risks, answers)

    gaps = []
    for control in controls:
        if not MISSING.get(answers[control["id"]].value):
            continue
        # What if only this one gap were closed? The drop shows what it is worth.
        fixed = total_risk(risks, {**answers, control["id"]: Answer("yes")})
        gaps.append({**control, "answer": answers[control["id"]], "drop": now - fixed,
                     "risks": [r["id"] for r in risks if control["id"] in {**r["prevented_by"], **r["limited_by"]}]})
    gaps.sort(key=lambda g: (-round(g["drop"], 6), EFFORTS.index(g["effort"]), g["id"]))

    register = []
    for risk in risks:
        likelihood, impact, score = score_risk(risk, answers)
        register.append({**risk, "likelihood_now": likelihood, "impact_now": impact, "score": score,
                         "level": level(score), "worst_score": risk["likelihood"] * risk["impact"],
                         "actions": [g for g in gaps if risk["id"] in g["risks"]]})
    register.sort(key=lambda r: (-round(r["score"], 6), r["id"]))

    coverage = {}
    for code, name in FUNCTIONS.items():
        ids = [c["id"] for c in controls if any(x.startswith(code + ".") for x in c["csf"])
               and answers[c["id"]].value != NOT_NEEDED]
        coverage[name] = (1 - missing_share(dict.fromkeys(ids, 1), answers), len(ids)) if ids else (None, 0)
    return {"gaps": gaps, "register": register, "coverage": coverage}


# ---------------------------------------------------------------- 3. write


def cell(text):
    """Make text safe inside a Markdown table: no new columns, lines or HTML."""
    return " ".join(str(text).split()).replace("&", "&amp;").replace("<", "&lt;").replace("|", "\\|")


def table(header, rows):
    lines = ["| " + " | ".join(header) + " |", "| " + " | ".join("---" for _ in header) + " |"]
    return lines + ["| " + " | ".join(cell(value) for value in row) + " |" for row in rows]


def report(company, day, data, answers, result):
    gaps, register = result["gaps"], result["register"]
    counts = {name: sum(r["level"] == name for r in register) for name in ("high", "medium", "low")}
    unknown = [c["id"] for c in data["controls"] if answers[c["id"]].value == "unknown"]
    skipped = [c for c in data["controls"] if answers[c["id"]].value == NOT_NEEDED]

    lines = [f"# Security gap assessment: {cell(company)}", "", f"Date: {day}", "",
             f"**{len(gaps)} of {len(data['controls'])} controls have a gap.** Risks: {counts['high']} high, "
             f"{counts['medium']} medium, {counts['low']} low."]
    if gaps:
        lines += ["", "## Fix these first", "",
                  "Ordered by how much the total risk score drops if only that gap is closed.", ""]
        lines += table(["", "Action", "Effort", "Risk drop", "Helps with"],
                       [(n, g["fix"], g["effort"], f"{g['drop']:.1f}", ", ".join(g["risks"]))
                        for n, g in enumerate(gaps[:5], 1)])
    lines += ["", "## Risks", "",
              "Score = likelihood x impact, each from 1 to 5. High is 15 or more, medium is 8 or more.", ""]
    lines += table(["Risk", "", "Likelihood", "Impact", "Score", "Level"],
                   [(r["id"], r["title"], f"{r['likelihood_now']:.1f}", f"{r['impact_now']:.1f}",
                     f"{r['score']:.1f}", r["level"]) for r in register])
    lines += ["", "## Coverage by NIST CSF 2.0 function", "",
              "Share of the questions here that are in place. It is not a score for the whole framework.", ""]
    lines += table(["Function", "In place", "Questions"],
                   [(name, "not asked" if share is None else f"{share:.0%}", count)
                    for name, (share, count) in result["coverage"].items()])
    lines += ["", "## All gaps", ""]
    lines += table(["", "Question", "Answer", "Note", "NIST CSF 2.0", "ISO 27001:2022"],
                   [(g["id"], g["question"], g["answer"].value, g["answer"].note, ", ".join(g["csf"]),
                     ", ".join(g["iso"])) for g in sorted(gaps, key=lambda g: g["id"])]) if gaps else ["None."]
    if unknown:
        lines += ["", f"Answered \"unknown\" and counted as missing: {', '.join(unknown)}. Find out first."]
    if skipped:
        lines += ["", "## Marked as not needed", ""]
        lines += table(["", "Question", "Reason"],
                       [(c["id"], c["question"], answers[c["id"]].note) for c in skipped])
    lines += ["", "This is a self-check based on the company's own answers. It is not an audit."]
    return "\n".join(lines) + "\n"


def csv_cell(text):
    """Excel runs a cell that starts with one of these as a formula."""
    text = str(text)
    return "'" + text if text.startswith(("=", "+", "-", "@", "\t", "\r")) else text


def write_csv(header, rows):
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(header)
    writer.writerows([csv_cell(value) for value in row] for row in rows)
    return out.getvalue()


def register_csv(result):
    """The last three columns are for people to decide, so the tool leaves them open."""
    return write_csv(
        ["risk", "title", "likelihood", "impact", "score", "level", "score with no controls",
         "treatment", "actions", "owner", "due date", "status"],
        [(r["id"], r["title"], f"{r['likelihood_now']:.1f}", f"{r['impact_now']:.1f}", f"{r['score']:.1f}",
          r["level"], r["worst_score"], "reduce" if r["level"] != "low" else "accept and review",
          " ".join(f"{g['id']}: {g['fix']}" for g in r["actions"]), "", "", "open") for r in result["register"]])


def template_csv(controls):
    return write_csv(["id", "question", "answer", "note"], [(c["id"], c["question"], "", "") for c in controls])


def main(argv=None):
    cli = argparse.ArgumentParser(description="Security gap assessment for a small company.")
    commands = cli.add_subparsers(dest="command", required=True)
    new = commands.add_parser("new", help="make an empty answers file")
    new.add_argument("answers", type=Path)
    run = commands.add_parser("report", help="read the answers and write the report and risk register")
    run.add_argument("answers", type=Path)
    run.add_argument("--company", required=True)
    run.add_argument("--out", type=Path, default=Path("."), help="folder for the two result files")
    run.add_argument("--date", type=date.fromisoformat, default=None, help="default: today")
    args = cli.parse_args(argv)

    data = load_data()
    try:
        if args.command == "new":
            with args.answers.open("x", encoding="utf-8-sig", newline="") as file:  # "x" never overwrites
                file.write(template_csv(data["controls"]))
            print(f"Fill in {args.answers}. Answers: {', '.join(MISSING)} or {NOT_NEEDED}.")
            return 0
        answers = read_answers(args.answers.read_text(encoding="utf-8-sig"), data["controls"])
        result = assess(data, answers)
        args.out.mkdir(parents=True, exist_ok=True)
        text = report(args.company, args.date or date.today(), data, answers, result)
        (args.out / "report.md").write_text(text, encoding="utf-8")
        # utf-8-sig tells Excel the file is UTF-8.
        (args.out / "risk-register.csv").write_text(register_csv(result), encoding="utf-8-sig", newline="")
    except FileExistsError:
        print(f"{args.answers} already exists, so nothing was changed.", file=sys.stderr)
        return 2
    except UnicodeDecodeError:
        print(f'{args.answers} is not UTF-8. In Excel, save it as "CSV UTF-8".', file=sys.stderr)
        return 2
    except (InputError, OSError) as error:
        print(error, file=sys.stderr)
        return 2
    print(f"Wrote report.md and risk-register.csv in {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
