# ArchVerity Demo: coverage and verification plan

**Target: 7.3.2 Stable.** [Source crosswalk](DEMO_COVERAGE.md) lists 127 registered
entry points across eight audited registration groups and 62 legacy capability labels still present in source. 115 of
the registrations have historical lab recipes; 12 now have scoped stable
supplemental recipes. This is inventory coverage. It is not a count of working
IDE features, successful tests, Marketplace coverage or production outcomes.

## Start here

If IDEA is already indexed, aim for a short walkthrough: select base/head,
show the provider route, open the consumer's line, switch to the compatible
control and show why stale evidence is **NOT CHECKED**. A three-minute recording
is a target, not a measured claim. Use the [built-in demo](../README.md#start-with-the-built-in-idea-demo)
first, then [the pinned caller/provider recipe](../projects/spring-pr-evidence/README.md).
A cold dependency import or license setup can take longer.

| Phase | Work | Current evidence | Done when |
| --- | --- | --- | --- |
| 0 · Source parity | Bind registration crosswalk to exact descriptor/enums/MCP and 62 legacy labels, keep historical screenshots dated | Static source check | New or deleted registrations fail drift check; every row has an input and an explicit proof boundary |
| 1 · Spring | Build the benign two-repo matrix, actually run licensed comparisons, and capture the caller | Git fixture and synthetic policy receipts, no fresh IDEA run | Breaking, compatible, missing, stale and wrong-peer controls have exact evidence |
| 2 · Kafka and RabbitMQ | Split provider/consumer checks across independently pinned repos; verify Kafka selected profile, cluster identity, serializer and wire payload; Rabbit vhost, exchange/binding/routing and converter controls | Kafka profile/Boot fixture and historical native evidence; Rabbit workspace inputs | Incompatible and compatible controls plus unknown/absent context are recorded; runtime delivery measured separately only when actually run |
| 3 · Agent and CI | Modern MCP simulate → apply an explicit human-approved edit → check actual HEAD → CI receipt; read-only review must not write source | Historical MCP tours and synthetic receipts | Stable native modern MCP outputs show both controls and unresolved handling; run legacy local separately without claiming MCP |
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
