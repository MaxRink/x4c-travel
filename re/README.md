# App reverse-engineering workspace

This directory is for redacted, per-target reports only. APK/AAB binaries,
extracted trees and raw runtime captures are kept outside git and ignored by
`.gitignore`.

Start with [`../docs/REVERSE_ENGINEERING.md`](../docs/REVERSE_ENGINEERING.md).
Static reports exist for DB Navigator, Rail Planner and BahnBonus; other
targets are still unanalyzed. Dynamic findings require a sacrificial account
and are marked `[U]`, never inferred from static code.

Expected report shape:

```text
re/<target>/
  REPORT.md      # scope, artifact hash/version, observed/static/inferred, gate impact
  facts.json     # machine-readable summary, no identifiers, codes or secrets
```

Use `tools/apk_inventory.sh` on a copy outside the repository. Never run a
payment, inspection, login or booking flow from this workspace.
