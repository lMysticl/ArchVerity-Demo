# ArchVerity Demo

**Reproducible breaking changes in Spring contracts, caught in IntelliJ IDEA before the merge.**

Each project here compiles and still breaks another service: a request field the
caller never sends, a Kafka payload the listener cannot read, a `DROP COLUMN`
while the previous version is running, a Spring Boot 4 upgrade that changes the JSON.
[ArchVerity](https://plugins.jetbrains.com/plugin/34234-archverity--spring-microservice-contract-checker)
diffs the contract against a Git base and names the consumer, the field, the file and the line.

![A long priority field is added to a request DTO, ArchVerity reports the break for order-service, the suggested fix is applied and the check passes](docs/media/7.4.0/breaking-change.gif)

<sub>ArchVerity 7.4.0 in IntelliJ IDEA 2026.3.2, 17 seconds, waiting time cut. [Uncut video, 24 s](docs/media/7.4.0/breaking-change.mp4).</sub>

## Run the first check

**Without cloning.** In IntelliJ IDEA with ArchVerity installed, open
**Check → ⋯ → Open Demo Project**. It generates the project from the recording:
two Gradle modules and a Git baseline. Import it and wait for indexing.
**Check → My Changes** then answers **Breaks a contract used by order-service**.
Choose **Preview Fix → Apply Fix**: `long` becomes a nullable `Long`, a missing value
is `null` instead of a silent `0`, and the answer becomes **No breaking changes found**.

**From this repository.** The command creates a separate project with its own Git history:

```text
git clone https://github.com/lMysticl/ArchVerity-Demo.git
cd ArchVerity-Demo
python -B -X utf8 suite-support/prepare_project.py --project first-result --output ../archverity-first-demo
```

Open `archverity-first-demo` as a Gradle project, then **Problems**. The OpenFeign
client sends `POST /payments/{paymentId}`, the controller maps `PUT`:
**HTTP method mismatch**, rule `AFG-HTTP-001`.
[Steps and repair](projects/first-result/README.md).

You need Git, JDK 21, Python 3.10+ for the scripts, and an active Trial or Pro.
Nothing connects to a server, broker or database.

## Breaking changes by contract

| Contract | Change | Why it breaks | Answer of 7.4.0 |
| --- | --- | --- | --- |
| [HTTP request DTO](#run-the-first-check) | `long priority` added to a `@RequestBody` record | `OrdersClient.java:10` never sends it. Jackson 2 silently reads `0`, Jackson 3.0 rejects the request | Breaking, `AFG-DTO-001` |
| [HTTP method](projects/first-result/README.md) | Provider maps `PUT`, OpenFeign sends `POST` | 405 Method Not Allowed | Breaking, `AFG-HTTP-001` |
| [HTTP in two repositories](projects/spring-pr-evidence/README.md) | Provider drops `POST` on a branch | The `RestClient` in the other repository still sends it | Not safe to merge: 1 break |
| [Both sides moved](projects/hard-cases/README.md) | Client and controller change to `/v2` together | During a rolling deployment one of them is still old | No deploy order is safe |
| [Kafka payload](projects/kafka-boot-lab/README.md) | `tenant` removed from the record on Boot 4 | The `@KafkaListener` still requires it | Breaking. An added optional field passes |
| [Database column](projects/hard-cases/README.md) | Flyway `DROP COLUMN total` | The running version still maps `orders.total` | Breaking |
| [Spring Boot 3 to 4](projects/boot-upgrade/README.md) | Only the Boot version | Jackson 3 writes `"PAID"` as `"Paid"` and `JANUARY` as `1` | 4 wire changes, 4 proven to break |

All answers were observed on December 23, 2026.
[Run record and raw responses](docs/evidence/release-7.4.0-20261223/README.md).

![DROP COLUMN in a Flyway migration while the previous version of the JPA entity still maps the column](docs/media/7.4.0/drop-column.png)

## What a verdict contains

![The contract diff field by field and the call chain from OrdersClient.java to PaymentController.java](docs/media/7.4.0/consumer-field-line.png)

The IDE and a coding agent get the same result. This is the response of the MCP tool
`archverity_check_change` for the change in the recording, shortened:

```json
{
  "decision": "BREAKING",
  "canProceed": false,
  "breaking": [{
    "contract": "demo.payment.CreatePaymentRequest",
    "reason": "The reader needs 'priority'. The sender's schema has no matching field.",
    "consumerService": "order-service",
    "consumerLocation": { "path": "orders-app/src/main/java/demo/order/OrdersClient.java", "line": 10 },
    "fixKind": "MAKE_OPTIONAL",
    "fixFields": ["priority"],
    "trace": { "rules": ["AFG-DTO-001"], "analyzer": "ArchVerity 7.4.0" }
  }]
}
```

[Full response](docs/evidence/release-7.4.0-20261223/check-change-breaking.json) ·
[The same edit with a nullable `Long`, simulated before writing it](docs/evidence/release-7.4.0-20261223/simulate-change-nullable.json) ·
[Generated pull request description](docs/evidence/release-7.4.0-20261223/pr-description.json)

**Breaking** needs both sides resolved from source or declared in `.archflow.yml`.
An inferred link, for example a port taken from `server.port`, gives **Needs review**
with the caller's location. The [two-repository lab](projects/spring-pr-evidence/README.md#proven-link-or-inferred-link)
shows both answers on the same code.

## Other labs

| Lab | Use it to inspect |
| --- | --- |
| [workspace](docs/ARCHITECTURE_WALKTHROUGH_RU.md) | Service map of HTTP, Kafka and RabbitMQ links, 19 isolated contract changes (guide in Russian) |
| [kafka-profile-lab](projects/kafka-profile-lab/README.md) | Spring profiles, cluster scope and serializers: 12 cases, including unresolved evidence |
| [runtime-evidence](projects/runtime-evidence/README.md) | Actuator input and verification reports with explicit provenance |
| [api-lab](projects/api-lab/README.md) | API Client: HTTP, WebSocket, gRPC, assertions and captures |
| [mobile-lab](projects/mobile-lab/README.md) | React Native and Expo tools |

These labs keep the version they were recorded with. They were not repeated in full on 7.4.0.

## Install

**Latest stable: 7.4.0.** Paid plugin with a 14-day trial.

| IntelliJ IDEA | Package | Difference |
| --- | --- | --- |
| 2025.3.6.1–2026.3 | [7.4.0](https://plugins.jetbrains.com/plugin/34234-archverity--spring-microservice-contract-checker/versions/stable/1241116), builds `253.33813.55–263.*` | Everything above |
| 2024.3 | [7.4.0-2024.3](https://plugins.jetbrains.com/plugin/34234-archverity--spring-microservice-contract-checker/versions/stable/1241117), builds `243.21565.193–243.*` | Local analysis, without MCP tools and the IDE commit check |

## Documentation

- [Product documentation](https://archverity.hashnode.dev/page/documentation), including [which HTTP calls are linked](https://archverity.hashnode.dev/page/documentation#which-http-calls-are-linked) and which are not
- [Why Spring contracts break between repositories](https://archverity.hashnode.dev/why-spring-contracts-break-between-repositories-while-everything-still-compiles), the article with a rollout matrix
- [All demo guides](docs/README.md) · [Запуск всех лабораторий на русском](docs/DEMO_RUNBOOK_RU.md)
- [Earlier recordings, renamed tabs and maintainer checks](docs/HISTORY.md)

Report a wrong or missing finding in [Issues](https://github.com/lMysticl/ArchVerity-Demo/issues).
Remove confidential code first. All sources here are synthetic. [License and provenance](NOTICE.md).
