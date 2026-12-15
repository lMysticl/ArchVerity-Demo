# One changed HTTP method, two independent repositories

**Use ArchVerity Stable 7.3.2.** If you want the fastest first result, start with
[the built-in IDEA demo](../../README.md#start-with-the-built-in-idea-demo)
and open the breaking finding. Prepare the two-repository example below if your
review needs a pinned consumer revision. A cold IDE import can take longer.

**Evidence legend:** the table and acceptance matrix are expected controls;
record a separate version-bound receipt before claiming an observed result.
See the [five-control matrix and proof checklist](../../docs/DEMO_PLAN.md#spring-acceptance-matrix-to-execute).

## 1. Prepare the source revisions

From the Demo root (Git and Python 3.10+):

```text
python -B projects/spring-pr-evidence/materialize.py ../archverity-spring-review
```

The target must be new. Output provides four commit IDs. No server,
database, login or plugin is needed for this preparation.

| Revision | `/payments` | Orders caller |
| --- | --- | --- |
| `provider_base` | Accepts POST | Sends POST |
| `provider_breaking` | Accepts PUT only | Still sends POST |
| `provider_compatible` | Accepts POST and PUT | Still sends POST |
| `orders_peer` | Not applicable | `src/main/java/demo/OrdersClient.java:6` |

The provider is generated at the compatible candidate. To select the broken
candidate, and then the control, use these commands from the Demo root (check
the first result in IDEA before switching to the second):

```text
git -C ../archverity-spring-review/payments switch breaking
git -C ../archverity-spring-review/payments switch compatible
```

Compare either branch to the `baseline` branch or the printed `provider_base`
SHA. No change is needed in the orders checkout.

## 2. Inspect the contract, not the prose

Use a licensed, compatible IDEA and ArchVerity. Open and index both Maven
projects. Review the provider against its base while the exact consumer
snapshot is in scope. Ask a reviewer or coding agent to show the affected
caller, method/path and provider base/head IDs, without asking it to write or
publish anything. The modern package can use its IDEA MCP integration; IDEA
2024.3 can still review locally without those MCP tools. The table above gives
expected control behavior, not an observed result for this fixture.

For separate-repo CI, export the consumer snapshot from that exact revision and
publish it to a local team contract registry using the plugin's
[documented tools](https://archverity.hashnode.dev/page/documentation).
Import the same registry and configuration in both provider comparison inputs.
That creates new provider commit IDs; use those IDs for CI. If the consumer
is absent, stale or not in scope, record **NOT CHECKED**, never PASS.

## 3. Keep the CI evidence bound to the run

Use a fresh `analyze-impact` response from an isolated, licensed IDEA job.
A `ci-impact` check on a saved result is useful as review evidence but does not
run a fresh analyzer. This optional local helper does not trigger CI or publish
a comment:

```text
python -B projects/spring-pr-evidence/verify_spring_pr_result.py result.json --base BASE_SHA --head HEAD_SHA --peer-expected ORDERS_SHA --peer-observed VERIFIED_ORDERS_SHA
```

Set `--peer-observed` only if trusted CI verified the actual checkout and
registry import scope. Omit it otherwise. Output: `0 PASS`, `1 FAIL` for a
completed policy violation, `2 NOT CHECKED` for missing, unresolved or stale
evidence. Both 1 and 2 are non-green. This helper is an acceptance example,
not a signature, complete security gate, runtime delivery test or a substitute
for ArchVerity.

## What this recipe verifies

The repository test creates two Git histories, verifies the known method
controls and the exact caller line, and checks producer-shaped synthetic
receipts. It does not claim a new licensed 7.3.2 scan, Maven compile, live PR
or runtime behavior. Use a real licensed run before making this a required
gate. The [historical native scenarios](../hard-cases/README.md) name their
actual capture versions and limits.
