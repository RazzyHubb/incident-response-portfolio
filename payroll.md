# Payroll export timeline

## Evidence supplied

The gateway clock is 45 seconds fast. The application clock is correct. Both exports use the same rule.

| ID | Source | Displayed UTC | Event |
|---|---|---|---|
| A1 | Application | 10:01:10 | Export 1 queued |
| A2 | Application | 10:02:00 | Export rule disabled |
| G3 | Gateway | 10:02:30 | Export 1 delivered |
| A4 | Application | 10:02:12 | Export 2 queued, no final status |

## My handoff

**For the incident lead:** one payroll export was delivered, 35 seconds after it was queued and 15 seconds before the rule was disabled. Reading the raw times would wrongly suggest it got out after containment.

The second export's outcome is unknown. I wouldn't report it as delivered or as blocked. It was queued 12 seconds after the disable, so **containment isn't verified**. Possible explanations include a disable that hadn't propagated, a cached or already-triggered job, another path invoking the rule, or a late-written log entry.

These events alone don't show who received the data, what or how many records it held, whether the recipient was authorized or opened it, or whether there were other exports.

**What I'd do next**

1. With the incident lead's approval, urgently hold or cancel the second export and block the destination at the gateway, preserving the queue entry and logs first where that doesn't delay containment.
2. Trace the second export by its message or job ID through the queue and gateway logs to get a final status. Apply the 45-second correction, and don't treat a missing gateway record as proof it wasn't sent.
3. Confirm the disable took effect everywhere, and find out who or what queued the second job.
4. Identify the recipient and contents of the delivered export, search for other exports before and after this window, and bring in the privacy and legal contacts about the payroll data.

**Tools used:** none for this answer. I worked only from the facts in your question, using manual time arithmetic, with no searches, code or log access.

---

