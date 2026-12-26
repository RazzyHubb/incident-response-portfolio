# Incident response investigations

**Jerry Esebanme · Incident Response Analyst · December 26, 2026**

A payroll file appeared to leave 30 seconds after someone disabled an export rule. When I corrected the gateway clock, the delivery moved to 15 seconds before the change. The part that still concerned me was a second job in the queue.

| Case | Decision | Evidence to check |
|---|---|---|
| [Payroll export](payroll.md) | Trace the second job before declaring containment | Four timestamps and my incident handoff |
| [Finance workstations](finance.md) | Keep invoice processing running while reviewing five machines | Windows events, DNS capture and frame references |
| [Restricted document exports](detection.md) | Run the rule silently before paging analysts | SQLite query, Python comparison, 24 tests and eight deliberately broken query variants |

[Download all three cases and the original folder structure](Incident-Response-Portfolio.zip). Extract the ZIP before running the scripts. The individual files here are also available for inspection.

For a quick technical review, [run the detection](detection.md). Look at E67634 and E93075. Four seconds separate the exports, and the same three reads support both. An approval expires between them.

## How I use AI in incident response

In these exercises I submitted my findings before AI review. One useful check was whether my wording went further than the evidence. Two logons under staff81 raised an identity question. They couldn't tell me how many people were behind the keyboard. Another check was replaying the SQL and comparing every field against a separate calculation.

These are synthetic, unproctored exercises. AI helped prepare the scenarios, review the submissions and edit this portfolio. The detection folder includes my submitted code and outputs. The finance case includes the source evidence and a summary of my findings. No employer data is included.
