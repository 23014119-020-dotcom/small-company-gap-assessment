# Small Company Gap Assessment

A GRC tool for small companies. Answer 22 plain questions in a spreadsheet and get:

- a **gap report**: what is missing, and what to fix first
- a **risk register**: seven common risks with scores, ready to open in Excel

Every question points to **NIST CSF 2.0** and **ISO/IEC 27001:2022** Annex A, so the answers can be
reused later in a real ISO 27001 project. One Python file, no packages to install.

## The problem

A company with 12 people does not have a security team. NIST CSF 2.0 has 106 subcategories and
ISO 27001 has 93 controls in Annex A, so the owner does not know where to start. This tool asks
the basic questions first and puts the fixes in order.

## Try it

You need Python 3.11 or newer.

```bash
python gap_assessment.py report sample/answers.csv --company "Example Books" --out result
```

`Example Books` is a **made-up** company. Its [answers](sample/answers.csv), its
[report](sample/report.md) and its [risk register](sample/risk-register.csv) are in this repository:

| | Action | Effort | Risk drop | Helps with |
| --- | --- | --- | --- | --- |
| 1 | Remove extra rights, limit admin accounts, and review access every three months. | medium | 12.8 | R2, R3, R5 |
| 2 | Write a one-page plan: who decides, who is called, what is switched off first. | low | 11.5 | R1, R2, R3, R6, R7 |

For your own company:

```bash
python gap_assessment.py new answers.csv
# fill in the "answer" and "note" columns, then:
python gap_assessment.py report answers.csv --company "Your Company"
```

Answers are `yes`, `partly`, `no`, `unknown`, or `not needed`. `not needed` must have a reason.
`unknown` counts as missing, because nobody can rely on a protection that nobody is sure about.

Keep your real answers private: they are a list of your weak points.

## How the score works

1. Each risk starts with a worst case, for example ransomware: likelihood 4 x impact 5 = 20.
2. Some controls make it **less likely** (multi-factor login). Others make it **hurt less** (backups).
   Each control has a weight from 1 to 3.
3. The more of them are in place, the lower the two numbers go, but never below 1.
4. To choose what to fix first, the tool closes each gap one at a time and measures how much the
   total score drops.

The questions, weights and risks are in [data/controls.json](data/controls.json). You can change
them without touching the code.

## Limits

- It is a self-check, not an audit, and it does not lead to an ISO certificate by itself. A real
  ISO 27001 project also needs a scope, a Statement of Applicability, internal audits and more.
- It believes the answers. An auditor would ask for proof.
- The weights and worst cases are my starting judgement, not statistics. Change them for your company.
- Seven risks are not every risk. Add your own.
- The ISO control numbers are references only. The standard itself must be bought from ISO.

## Tests

```bash
pip install pytest
python -m pytest
```

They check a score worked out by hand, that a better answer never raises a risk, that unclear
answers are refused, and that a note in the spreadsheet cannot run as an Excel formula.

## Sources

- [NIST Cybersecurity Framework 2.0](https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.29.pdf)
- [ISO/IEC 27001:2022 Annex A control names, ANSI comparison](https://blog.ansi.org/anab/iso-iec-27001-2013-2022-comparison/)

Matching the questions to the two standards is this project's own work, not an official mapping.

## How it was built

Built with help from an AI assistant (Claude).

## Copyright

Copyright 2026 Muhammad Qasim Imtiaz. All rights reserved.
