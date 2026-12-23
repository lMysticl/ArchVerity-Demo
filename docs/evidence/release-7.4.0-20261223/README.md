# ArchVerity 7.4.0 on the demo projects, December 23, 2026

| Environment | Value |
| --- | --- |
| IDE | IntelliJ IDEA 2026.3.2, build `IU-263.9005.84`, Linux, without an Ultimate subscription |
| Plugin | 7.4.0, an unsigned build of the release source `v7.4.0`. The capture environment supplied a test Trial state |
| Project import | Gradle 9.6.1 and Maven, JDK 21 |
| Runtime | No server, broker or database |

The signed package from JetBrains Marketplace was not installed for this run.

## Results

| Lab | Action | Observed answer | Control |
| --- | --- | --- | --- |
| Built-in demo | Check → My Changes | Breaks a contract used by order-service. Details: Not safe to merge, deploy `order-service` first | Apply Fix (`long` to `Long`): No breaking changes found |
| Built-in demo, typed edit | Type `long priority,` into the record | The break appeared 1.2 s after the last keystroke, before the file was saved | Same project |
| Built-in demo, branch | Review a Branch, `feature/payment-priority` into `main` | Not safe to merge: 1 break. Working tree stayed on `main` | |
| [first-result](../../../projects/first-result/README.md) | Problems | HTTP method mismatch, `PaymentClient.java:11` | `@PutMapping` in the client: the mismatch is gone, a read-timeout note remains |
| [spring-pr-evidence](../../../projects/spring-pr-evidence/README.md) | `archverity_review_pr`, `breaking` into `baseline` | BREAKING, 1 place | `compatible`: REVIEW REQUIRED, 0 places |
| [hard-cases, rollout-cycle](../../../projects/hard-cases/README.md) | `archverity_check_change` | "As written, no deploy order is safe: ship one side backward compatible first." | |
| [hard-cases, migration-old-reader](../../../projects/hard-cases/README.md) | Check → My Changes | Breaks a contract used by payment-service: `V2__drop_total.sql` drops `orders.total` | Without V2 the database break is gone. Two HTTP contracts still need review |
| [kafka-boot-lab, Boot 4, remove-required](../../../projects/kafka-boot-lab/README.md) | Check → My Changes | Breaks a contract used by consumer: removed `tenant` from `Event` | `add-optional`: NO PROVEN BREAKING CHANGE, any deploy order |
| [kafka-boot-lab, Boot 4, historical-reader](../../../projects/kafka-boot-lab/README.md) | Check → My Changes | Breaks 2 contracts used by 2 services: old records from the Git-base producer have no `tenant` | `required = false` in the consumer: NO PROVEN BREAKING CHANGE. `required = true` again: BREAKING |
| [boot-upgrade](../../../projects/boot-upgrade/README.md) | Problems → Check Spring Boot 4 Upgrade | 4 wire changes, 4 proven to break | Real mappers: [Boot 3.5.15](wire-boot3.json), [Boot 4.1.1](wire-boot4.json) |

Not run: `kafka-profile-lab`, `api-lab`, `runtime-evidence`, `mobile-lab`, the
Kafka cases on Boot 3.5 and the `customizer-control` case. `workspace` was imported and mapped (5 services, 25 links); its 19
mutations were not repeated.

## What the libraries do

The answers above come from source. The same payloads were read with the real
libraries on JDK 21, without ArchVerity:

| Payload | Jackson 2.19.2 | Jackson 3.0.2 |
| --- | --- | --- |
| `CreatePaymentRequest` with `long priority`, key absent | Accepted, `priority` is `0`. The same with the mapper of Spring 6.2.19 | `MismatchedInputException`: cannot map `null` into type `long` |
| `Event` with `@JsonProperty(value = "tenant", required = true)`, key absent | `MismatchedInputException`: missing required creator property `tenant` | The same |

So the built-in demo is a silent data error on Jackson 2 and a rejected request on
Jackson 3.0. ArchVerity reports the first one as Breaking too.

## Raw responses

Collected from IntelliJ IDEA's MCP Server, which listed 23 `archverity_*` tools.
The local project path is replaced with `<project>`; nothing else is changed.

- [archverity_check_change, breaking edit](check-change-breaking.json)
- [archverity_simulate_change, nullable `Long`](simulate-change-nullable.json)
- [archverity_check_change, Kafka historical reader](check-change-kafka-history.json)
- [archverity_pr_description](pr-description.json)
- [archverity_review_pr, breaking branch in two repositories](review-two-repositories-breaking.json)
- [archverity_review_pr, compatible branch](review-two-repositories-compatible.json)

## Media

The files in [docs/media/7.4.0](../../media/7.4.0) come from this run. Interface
fragments are screen captures, some of them cropped. Headlines, the coverage table, the deploy-order
diagram and the formatted code next to them were added in layout. The recording
shows real time in the MP4; the GIF leaves out waiting.
