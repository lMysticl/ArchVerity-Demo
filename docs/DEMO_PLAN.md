# ArchVerity Demo: coverage and verification plan

**Target: 7.4.0 Stable.** The [source crosswalk](DEMO_COVERAGE.md) lists 127 registered
entry points across eight audited registration groups and 62 legacy capability labels still present in source.
115 of the registrations have historical lab recipes; 12 have supplemental recipes.
Six entries were observed in 7.4.0, see the
[run record of December 23, 2026](evidence/release-7.4.0-20261223/README.md).
The inventory is not a count of working IDE features, successful tests, Marketplace
coverage or production outcomes.

## Start here

If IDEA is already indexed, aim for a short walkthrough: select base/head,
show the provider route, open the consumer's line, switch to the compatible
control and show why stale evidence is **NOT CHECKED**. A three-minute recording
is a target, not a measured claim. Use the [built-in demo](../README.md#run-the-first-check)
first, then [the pinned caller/provider recipe](../projects/spring-pr-evidence/README.md).
A cold dependency import or license setup can take longer.

| Phase | Work | Current evidence | Done when |
| --- | --- | --- | --- |
| 0 · Source parity | Bind registration crosswalk to exact descriptor/enums/MCP and 62 legacy labels, keep historical screenshots dated | Static source check | New or deleted registrations fail drift check; every row has an input and an explicit proof boundary |
| 1 · Spring | Build the benign two-repo matrix, actually run licensed comparisons, and capture the caller | Breaking and compatible branches observed in 7.4.0; missing, stale and wrong-peer controls exist as synthetic policy receipts | All five controls have exact evidence |
| 2 · Kafka and RabbitMQ | Split provider/consumer checks across independently pinned repos; verify Kafka selected profile, cluster identity, serializer and wire payload; Rabbit vhost, exchange/binding/routing and converter controls | Kafka on Boot 4: removed required field and added optional field observed in 7.4.0; profile cases and history from older versions; Rabbit workspace inputs | Incompatible and compatible controls plus unknown/absent context are recorded; runtime delivery measured separately only when actually run |
| 3 · Agent and CI | Modern MCP simulate → apply an explicit human-approved edit → check actual HEAD → CI receipt; read-only review must not write source | simulate, check, PR description and branch review answered over MCP in 7.4.0 with breaking and compatible controls; no commit receipt or CI run | Stable native modern MCP outputs show both controls and unresolved handling; run legacy local separately without claiming MCP |
| 4 · External surfaces | JDK/IDE compatibility, remote/SSH, Split Mode, debugger, RN/Expo on device, encrypted truststores, settings and evidence export | Some historical inputs/native runs; hardware, external environments and license cases unverified at current stable | One owner-approved environment per supported claim, separately record absent and unsupported paths |
| 5 · Maintain | Review pinned release evidence and new source registrations each release | Static source-bound checker | New classes are mapped, executed results link to run records, capture dates never silently relabelled |

## Spring acceptance matrix to execute

| Control | Trusted input | Expected result, not a measured result |
| --- | --- | --- |
| Breaking | Provider removes POST, pinned caller still sends POST | FAIL with the method/path mismatch and the caller source location, not just a generic tool failure |
| Compatible | Provider retains POST and adds PUT; same peer | PASS only with scope and full comparison verified |
| Missing peer | No imported peer evidence | NOT CHECKED |
| Stale peer | Registry snapshot is expired or not from current approved run | NOT CHECKED |
| Wrong peer | Repository or revision differs from reviewed caller | NOT CHECKED |

Each observed receipt needs a dedicated licensed IDEA profile, exact plugin
ZIP SHA/build, IDE/JDK, provider base/head commits and trees, peer repo/commit/tree,
exported manifest SHA and the same imported manifest bytes in both provider
inputs. Record the same-job run and report identities plus base/head context,
scope and plugin fingerprints. Negative controls must not reuse a saved report.
The portable helper trusts externally verified peer metadata; it does not prove
manifest import or freshness by itself. Keep examples report-only until the
matrix has actual results on the supported runtime.

## Drift check

From the root, run `python -B -X utf8 suite-support/check_stable_coverage.py`.
Pass `--plugin-source PATH` to compare against the pinned canonical source
tree. For verification use the unchanged checkout, not a path containing
uncommitted changes. The portable run validates inputs/rendering only. The old
5.8.2 source-specific checks remain for their historical fixtures. Save observed
runs separately using [RUN_RECORD.md](RUN_RECORD.md).
