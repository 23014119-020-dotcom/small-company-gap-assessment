# Security gap assessment: Example Books (made-up online shop, 12 people)

Date: 2026-12-25

**17 of 22 controls have a gap.** Risks: 1 high, 4 medium, 2 low.

## Fix these first

Ordered by how much the total risk score drops if only that gap is closed.

|  | Action | Effort | Risk drop | Helps with |
| --- | --- | --- | --- | --- |
| 1 | Remove extra rights, limit admin accounts, and review access every three months. | medium | 12.8 | R2, R3, R5 |
| 2 | Write a one-page plan: who decides, who is called, what is switched off first. | low | 11.5 | R1, R2, R3, R6, R7 |
| 3 | Keep logs for at least 90 days and check the alerts every week. | medium | 8.9 | R2, R3, R5 |
| 4 | List the laws and contract terms that apply, and who checks each of them. | medium | 8.5 | R3, R7 |
| 5 | Replace shared logins with one account for each person. | low | 8.3 | R2, R5 |

## Risks

Score = likelihood x impact, each from 1 to 5. High is 15 or more, medium is 8 or more.

| Risk |  | Likelihood | Impact | Score | Level |
| --- | --- | --- | --- | --- | --- |
| R2 | Someone takes over an email or admin account | 4.0 | 4.0 | 16.0 | high |
| R3 | Customer or staff data is leaked | 2.9 | 5.0 | 14.4 | medium |
| R7 | A law or customer contract is broken | 2.7 | 4.0 | 10.7 | medium |
| R5 | A former employee still has access | 3.0 | 3.0 | 9.0 | medium |
| R1 | Ransomware stops the business | 2.2 | 4.0 | 8.7 | medium |
| R6 | A supplier has a breach or stops working | 2.0 | 2.9 | 5.8 | low |
| R4 | A laptop or phone is lost or stolen | 3.2 | 1.4 | 4.5 | low |

## Coverage by NIST CSF 2.0 function

Share of the questions here that are in place. It is not a score for the whole framework.

| Function | In place | Questions |
| --- | --- | --- |
| Govern | 30% | 5 |
| Identify | 25% | 4 |
| Protect | 41% | 11 |
| Detect | 50% | 2 |
| Respond | 0% | 2 |
| Recover | 0% | 1 |

## All gaps

|  | Question | Answer | Note | NIST CSF 2.0 | ISO 27001:2022 |
| --- | --- | --- | --- | --- | --- |
| Q01 | Is one named person responsible for security? | partly | The owner decides, but nothing is written down | GV.RR-02 | A.5.2 |
| Q02 | Is there a short written security policy that staff have read? | no |  | GV.PO-01 | A.5.1 |
| Q03 | Do you know which privacy laws and customer contracts apply to your data? | unknown | Nobody has checked | GV.OC-03 | A.5.31, A.5.34 |
| Q04 | Do you have a list of suppliers that hold your data, and does each contract cover security? | partly | There is a list, but contracts do not mention security | GV.SC-04, GV.SC-05 | A.5.19, A.5.20 |
| Q05 | Is there an up-to-date list of laptops, phones, servers and software? | partly | Laptops are listed, software is not | ID.AM-01, ID.AM-02 | A.5.9 |
| Q06 | Do you know where customer and staff data is kept? | partly | Orders are in the shop system, old exports are on laptops | ID.AM-07 | A.5.9, A.5.12 |
| Q07 | Do you check for known security holes at least once a month? | no |  | ID.RA-01 | A.8.8 |
| Q08 | Does each person have their own account, with no shared logins? | no | The support team shares one login | PR.AA-01 | A.5.16 |
| Q09 | Is multi-factor login on for email, admin accounts and remote access? | partly | On for the shop admin, off for email | PR.AA-03 | A.8.5 |
| Q10 | Do people have only the access they need, and is it reviewed? | no | Eight of twelve people are admins | PR.AA-05 | A.5.15, A.5.18, A.8.2 |
| Q11 | Is access removed on the day someone leaves? | partly | Done, but often some days late | PR.AA-05, GV.RR-04 | A.5.18, A.6.5 |
| Q12 | Do staff get security training every year, including fake emails (phishing)? | no |  | PR.AT-01 | A.6.3 |
| Q15 | Is important data backed up, with one copy that an attacker cannot delete? | partly | Daily backup, but on the same account | PR.DS-11 | A.8.13 |
| Q16 | Have you restored a backup as a test in the last six months? | no | Never tried | PR.DS-11, RC.RP-03 | A.8.13, A.5.30 |
| Q19 | Are logins and admin actions logged, and does someone look at them? | no |  | PR.PS-04, DE.AE-02 | A.8.15, A.8.16 |
| Q21 | Is there a written plan for a security incident, with names and phone numbers? | no |  | ID.IM-04, RS.MA-01 | A.5.24, A.5.26 |
| Q22 | Does staff know how to report a problem, and do you know whom you must tell after a breach? | no |  | RS.CO-02 | A.6.8, A.5.24 |

Answered "unknown" and counted as missing: Q03. Find out first.

## Marked as not needed

|  | Question | Reason |
| --- | --- | --- |
| Q20 | Is the network protected by a firewall, with guest Wi-Fi kept separate? | No office network. Everyone works from home with cloud services |

This is a self-check based on the company's own answers. It is not an audit.
