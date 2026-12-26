# Should Finance stop processing invoices?

I recommended keeping invoices moving and checking ACCT-02 first. The same account appeared on two machines four seconds apart. Only ACCT-03 had an approved test. I'd confirm both logons with the account owner before drawing conclusions about who used the account.

I matched Windows logons to process launches by host and logon ID, mapped addresses with the inventory and checked for updates.ledger.example DNS questions after LedgerView started. I used whole UTC seconds and included the last second in each window. Three machines qualified at 30 seconds and five at 60 after the approved test was removed. A DNS question doesn't identify the requesting process or prove a transfer.

## Evidence index

| Host | Logon → process | Target frame | UTC | Delta | Disposition |
|---|---|---:|---|---:|---|
| ACCT-01 | 4100 → 4103 | 46 | 16:02:25 | 65 s | Outside both |
| ACCT-02 | 4110 → 4113 | 15 | 16:01:45 | 18 s | Both |
| ACCT-03 | 4120 → 4123 | 16 | 16:01:45 | 14 s | Both, approved test |
| ACCT-04 | 4130 → 4133 | 24 | 16:01:49 | — | Notes.exe only for the user |
| ACCT-05 | 4140 → 4143 | 42 | 16:02:21 | 31 s | 60 s only |
| ACCT-06 | 4150 → 4153 | 56 | 16:02:59 | 60 s | 60 s only |
| ACCT-07 | 4160 → 4163 | 32 | 16:01:58 | -5 s | Before launch, partial 60 s coverage |
| ACCT-08 | 4170 → 4173 | 44 | 16:02:22 | 6 s | Both |
| ACCT-09 | 4180 → 4183 | 54 | 16:02:51 | 30 s | Both |
| ACCT-10 | 4190 → 4193 | — | — | — | No target observed, partial coverage |

Four matches become three after excluding ACCT-03 at 30 seconds. Six become five at 60 seconds. Frame 15 is a qualifying question even without a captured reply. At the specified precision, frames 54 and 56 count at exactly 30 and 60 seconds.

## What I would check next

ACCT-10 had only 28 seconds of visible traffic after launch. Frame 39 was a time lookup before launch and frame 51 was an assets lookup afterward. ACCT-07 also lacks four seconds of coverage. I'd request the missing interval and endpoint process telemetry before clearing either host.

An unexplained logon calls for an identity review. I'd isolate a machine if endpoint evidence confirmed malicious execution and consider blocking the hostname if confirmed harmful. The IP also serves other names, so blocking it could interrupt legitimate work.

## Update to Finance

At about 16:00-16:03 UTC on 26 December, several finance computers ran LedgerView and then looked up an update address. ACCT-02, 05, 06, 08 and 09 need review; three meet the stricter timing test. ACCT-03 was an approved test. We have no evidence of compromise or data loss, but this limited evidence cannot rule them out. Keep processing invoices. Do not restart, clean or reinstall these computers. Report unexpected prompts, sign-ins or payment-detail changes immediately, and verify payment changes through known contacts. Next update: 17:00 UTC.
