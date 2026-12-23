# Two repositories: a provider drops `POST`, a consumer still sends it

`payments` and `orders` are independent Git repositories. The provider replaces
`@PostMapping("/payments")` with `@PutMapping`. The consumer calls
`payments.post().uri("/payments")` through `RestClient`. Each repository builds
on its own, and the call answers 405.

## Prepare

From the root of this repository, with Git and Python 3.10+:

```text
python -B projects/spring-pr-evidence/materialize.py ../archverity-spring-review
```

The target folder must not exist. It gets both repositories, an aggregator
`pom.xml` and an `.archflow.yml`. The command prints four commit IDs.

| Branch of `payments` | `/payments` accepts | `orders` sends |
| --- | --- | --- |
| `baseline` | `POST` | `POST` |
| `breaking` | `PUT` | `POST` |
| `compatible` | `POST` and `PUT` | `POST` |

## Review the branch

1. Open `archverity-spring-review` in IntelliJ IDEA as a Maven project and wait
   for the import. ArchVerity needs an active Trial or Pro.
2. Run `git -C payments switch breaking`.
3. Open **ArchVerity → Check → Review a Branch**. Choose `breaking`, set
   **into** to `baseline` and choose **Check Branch**.

**Observed with ArchVerity 7.4.0 in IntelliJ IDEA 2026.3.2**, through the MCP tool
`archverity_review_pr`, which runs the same review:

| Branch | Answer | Location |
| --- | --- | --- |
| `breaking` | **Not safe to merge: 1 break.** HTTP method mismatch for `order-service` | Provider `PaymentController.java:6`, consumer `OrdersClient.java:6` |
| `compatible` | **Needs review** with an empty list: "Nothing in this change needs a closer look" | |

Recorded responses:
[breaking](../../docs/evidence/release-7.4.0-20261223/review-two-repositories-breaking.json),
[compatible](../../docs/evidence/release-7.4.0-20261223/review-two-repositories-compatible.json).

## Proven link or inferred link

The consumer names the provider only by address: `http://localhost:18080`.
ArchVerity can connect the two in two ways, and the verdict depends on which one
it has:

| Evidence | Link | Verdict for `breaking` |
| --- | --- | --- |
| `server.port=18080` in the provider's `application.properties` | Inferred: a port can differ per profile | **Needs review**, with the caller's file and line |
| The alias `localhost:18080` of `payment-service` in `.archflow.yml` | Declared by the team | **Breaking** |

Remove `.archflow.yml` and review again to see the difference.

## Use the verdict in CI

`verify_spring_pr_result.py` shows how to accept a saved `analyze-impact` report
only when it belongs to the commits under review:

```text
python -B projects/spring-pr-evidence/verify_spring_pr_result.py result.json --base BASE_SHA --head HEAD_SHA --peer-expected ORDERS_SHA --peer-observed VERIFIED_ORDERS_SHA
```

It exits with `0` for PASS, `1` for a proven violation and `2` for NOT CHECKED:
missing, stale or unbound evidence. Treat `1` and `2` as red. Set
`--peer-observed` only after CI has verified the consumer checkout. The script
is an example of the acceptance rule. It runs no analysis and does not replace
runtime tests.
[Acceptance matrix](../../docs/DEMO_PLAN.md#spring-acceptance-matrix-to-execute).
