# Working on the X4C plan

Run these commands at the kit root first.

~~~sh
python3 scripts/check.py
python3 scripts/queue.py
~~~

Open START.md and the first ready TODO in work/. If assigned a specific order, verify its prerequisites first. Resolve project roots and test commands with docs/commands.md. Use spec/chapters.json and the matching headings in docs/X4C-Travel-Camera-Plan.md for context. Prefer the pinned implementation referenced by the work order. Check actual files and licensing before copying any code.

1. Record your base revisions and affected files. Keep unrelated changes intact.
2. Reproduce the baseline and add a failing test or an explicit measurable bench check for the change.
3. Implement the smallest change that satisfies the order. Reuse existing code before introducing a new abstraction.
4. Run its verification and regression tests. Distinguish tests on host, simulator, development board, actual reader and issuer system. Synthetic data only in the repository.
5. Save a report using records/template.md. In records/status.psv set the evidence path relative to records/ and the actual state. A missing required check is BLOCKED. Only use the stated fallback when it meets the work order's acceptance criteria. Report exclusions.
6. Rerun both commands. Hand off the diff, evidence, remaining risks and next ready order.

W31 covers the independent release. W24 implements Android sync and W32 checks it. Android is optional at runtime. W14 and W15 are optional Wi-Fi experiments only. Use task table order. W33–40 are integrated into the main queue. Keep investigation separate from performing real payments, changing travel documents or flashing any unit. This kit is a plan and grants no external permissions.
