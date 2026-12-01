# F07 - Independent evaluation on 09129cf

- Feature: F07 - Event Cancellation and Reporting
- Date/time: 2026-12-01 21:55 UTC
- Evaluated commit: `09129cfe69a825cb65a47ca57a956cf536518915`
- Branch / PR: clean local clone, detached at `09129cf`
- Tool/model: Codex GPT-6, Git Bash, Docker Compose, Playwright Python, urllib/xargs, GitHub connector
- Environment: Windows 11 host; Docker Desktop 4.60.1, Linux amd64 engine 29.2.0; Python 3.13.14, PostgreSQL 17.12, Redis 8.4.7; project `f07eval09129cf`, port 18089
- Contract SHA-256: `287514c4b47f82e4bd3d2cde4b3e3d5870f8bee6e251b1f767311cc79d221ba3`
- Independence: separate evaluator context; no product/spec/state/older-report changes

## Verdict summary

The complete public flow, steps 1-17, passed in order on this clean clone. The organizer list added in this commit listed E2 for B and did not expose E1. The cancellation, gateway, reporting, API, concurrency, gates, down/re-up and seed checks also passed. C11 remains FAIL: at the evaluated commit, project state still marked F07 `in_progress`/`FAIL` and pointed to a prior report/commit. No state edit was made. The C11 circularity remains and is recorded as required.

## F07-C01 through C12

| Contract item | Result and evidence | Verdict |
|---|---|---|
| F07-C01 | Owner cancelled published E3. It left storefront and partner events; subsequent partner purchase returned 404 `event_not_available`. | PASS |
| F07-C02 | In a second clean clone, repeat publish, repeat cancel and direct edit POST after cancel did not restore the event. It remained named `C02 immutable`, cancelled, absent from API; edit showed validation and B got 404 without event/panel data. | PASS |
| F07-C03 | E3 partner T5 was pending and T6 confirmed before cancel; within 0.19s after cancel, T5 was cancelled and T6 refunded. | PASS |
| F07-C04 | T5, using final 0003, remained cancelled when queried at 45s from its purchase, after the delayed gateway approval window. | PASS |
| F07-C05 | Cancelled E3 was absent from partner listing, had zero available seats on its dashboard and rejected a new purchase with 404. | PASS |
| F07-C06 | E1 panel after three confirmations and check-in: `3,0,1,0,R$350,0`. E3 after cancel: `0,0,0,0,R$0,1`. E4/E5 after bursts: each `5,0,0,0,R$50,0`. | PASS |
| F07-C07 | E1 had two tickets at R$100 and one at R$150, confirmed revenue R$350; check-in left totals unchanged. E3 refund yielded R$0 revenue. | PASS |
| F07-C08 | Partner API T5/T6 contributed to inventory; cancellation changed their API states and the panel's refunded count. | PASS |
| F07-C09 | B's direct E1 URL returned 404 without event data. Seed participant got 403; visitor was redirected to login; neither saw E1. | PASS |
| F07-C10 | Clean clone ran evaluator steps 1-17 in order. All expected UI/API/state results, timing limits, concurrency outputs and harness checks passed. | PASS |
| F07-C11 | State still marked F07 `in_progress`, result `FAIL`, evaluated commit `4205f1c...`, and latest report `2026-12-01-4205f1c-independent-flow-v2.md`. It does not point to this evaluation or record PASS; state/report/commit coherence therefore fails. | FAIL |
| F07-C12 | README lists PR #1/#3; GitHub connector found both closed; listed first/last commits are present in evaluated main history and overlap in time. | PASS |

## Published flow evidence (steps 1-17, ordered)

1. Cloned repository into an empty evaluator directory, detached at the evaluated SHA, then ran `bash scripts/up.sh` using Git Bash. Web, worker, beat, PostgreSQL and Redis health checks passed; web was at `http://localhost:18089`.
2. As organizer A, created draft E1 `evt_wc1uaaoz9uxn` (capacity 2, R$100). Draft was absent from storefront and `GET /api/partner/events`.
3. Tried to create an event dated yesterday. Form remained open and showed `A data e hora de início precisam estar no futuro.`
4. Published E1. Partner API listed `priceCents=10000`, `availableSeats=2`.
5. Registered a new participant through UI. Web purchase first displayed pending, code `QDTU4DL5`; after 5 seconds and reload it displayed confirmed.
6. API T2 purchase with card `4000000000000004` returned HTTP 202 `{"ticketId":"tkt_35c04ee78b9e","code":"KBZCXR6S","status":"pending"}`; availability became 0.
7. Before 30 seconds elapsed, next API purchase returned 409 `{"error":"sold_out"}` and participant storefront displayed `Ingressos esgotados`.
8. After 45 seconds, T2 queried as `declined`. T3 purchase with final 0001 returned 202 and became confirmed after 5 seconds.
9. Management input preserved `starts_at=2027-01-15T20:00`. Capacity 1 was rejected with `A lotação não pode ficar abaixo das vagas ocupadas.` Capacity 3 and price R$150 were accepted. T4 returned 202 and confirmed. Panel was `3,0,0,0,R$350,0`.
10. Check-in UI: C1 -> `Entrada liberada`; repeat C1 -> `Ingresso já utilizado`; C2 -> `Ingresso não confirmado`; `ZZZZZZZZ` -> `Ingresso inválido para este evento`. Panel became `3,0,1,0,R$350,0`. Management URL was `/organizer/events/evt_wc1uaaoz9uxn/`.
11. B's organizer event list showed E2 absent/present as expected: E1 was not listed (`E1_VISIBLE False`). Direct E1 URL returned 404 without name/data. B created and published E2 `evt_cctkw7ypp9yl` (capacity 1, R$20); partner API listed priceCents 2000 and one available seat. E2 purchase returned 202, code C3 `W556K46K`. Seed participant got 403 at E1; visitor was redirected to login with no E1 data. A submitted C3 to E1 check-in and got `Ingresso inválido para este evento`.
12. A created/published E3 `evt_lovb3g76p3ps` (capacity 5, R$50). T5 with final 0003 returned pending (`tkt_80b4c60046b2`, code `TFMGCPPY`). T6 with final 0001 was confirmed after 5.1 seconds (`tkt_12382dd2c24a`, code `22QEMUD9`); cancellation followed before 30 seconds.
13. Cancel UI completed in 0.108s. E3 disappeared from storefront and API. A new API purchase returned 404 `event_not_available`. Within 0.19s T5 was `cancelled` and T6 `refunded`. Management page had no edit input.
14. Waited until 45 seconds had elapsed since T5 purchase. T5 remained cancelled. Cancelled page had no check-in field and showed dashboard `0,0,0,0,R$0,1`.
15. Two new capacity-5 events were tested with the brief's `seq 30 | xargs -P 30` curl command:
    - E4 `evt_6vcdd7gyv1st`: exactly 5 HTTP 202 and 25 HTTP 409; panel confirmed 5 in 3.39s.
    - E5 `evt_uxftnqjlmgfm`: exactly 5 HTTP 202 and 25 HTTP 409; panel confirmed 5 in 3.24s.
16. All three partner routes with missing key and wrong key each returned 401 `{"error":"unauthorized"}`. Valid-key malformed card returned 422 `{"error":"invalid_request"}`; unknown ticket returned 404 `{"error":"ticket_not_found"}`.
17. `scripts/gates.sh` returned exit 0: Ruff `All checks passed!`, 160 files formatted, `95 passed in 45.72s`. `scripts/down.sh` left no project containers and port 18089 returned connection refused / HTTP 000. `scripts/up.sh` then passed health checks again; organizer A, organizer B and seed participant logins all redirected to the product successfully.

## Additional C02 direct checks

A second disposable clean clone of the same evaluated commit was used only to exercise C02 direct POSTs after cancellation. Event `evt_k0on554eo0jk` was cancelled with one pending partner ticket. POSTs to publish and cancel again followed redirects back to the cancelled management page. A direct edit POST returned the cancelled validation state; GET still showed original name `C02 immutable`, not `Resurrected`. Partner listing was empty and ticket status remained `cancelled`. B's direct URL returned 404 without name/panel values. This second project, its named volumes/network and clone were also removed.

## C11 state audit and C12 PR audit

At evaluated commit `09129cfe69a825cb65a47ca57a956cf536518915`, F07 state remained `in_progress` / `FAIL`, with `evaluatedCommit=4205f1cf...` and the earlier v2 report path. The current report cannot already be the committed latest report/state reference at the commit it evaluates; no state change was allowed. C11 is FAIL, including the circularity blocker recorded by project state.

GitHub connector returned closed PR #1 (F05, closed 2026-11-30T21:17:53Z) and PR #3 (F06, closed 2026-11-30T21:15:10Z). README links both. Their commit timestamps (Git local -03:00 converted to UTC) and ancestry in evaluated main:

- F05/PR #1: first `2bf3de3`, 2026-11-28T00:18:31Z; last `c0d2b31`, 2026-11-30T21:16:48Z.
- F06/PR #3: first `3bbfbc4`, 2026-11-30T20:09:43Z; last `7899023`, 2026-11-30T21:14:50Z.

Each PR's first commit precedes the other PR's last commit. Both PRs are linked in README and all four commits are ancestors of the evaluated commit.

## Final result

- Overall F07 evaluation: **FAIL**, solely because C11 remains FAIL at the evaluated snapshot.
- Published flow C10: **PASS**, steps 1-17 completed in order with expected results.
- No product/spec/state/older report was changed by evaluator.
- Both evaluation Compose projects, named volumes, networks and clones were removed; ports 18089 and 18090 were confirmed closed.