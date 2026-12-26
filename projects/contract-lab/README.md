# Contract lab: 50 changes with known answers

One Gradle project with five Spring services, a TypeScript storefront and the API
of an outside provider. Each change is small and realistic, and each has a known
answer. Use the lab to try ArchVerity on a system that is larger than two
classes, or to check a new version of the plugin.

![python lab.py verify makes every change in turn and compares the answers of the running IDE: 50 of 50 match](../../docs/media/7.4.0/figures/contract-lab.png)

```mermaid
flowchart LR
    storefront["storefront<br>TypeScript"] -->|HTTP| payment
    billing["billing-service"] -->|"HTTP, 3 clients"| payment["payment-service"]
    billing -->|HTTP| tax["tax-service<br>OpenAPI file"]
    order["order-service"] -->|HTTP| payment
    order -->|gRPC| inventory["inventory-service"]
    order -->|RabbitMQ| notification["notification-service"]
    payment -->|Kafka| billing
    payment -->|Kafka| notification
    notification -->|"HTTP, service discovery"| payment
```

payment-service owns a PostgreSQL schema with Flyway, inventory-service one with
Liquibase. Nothing is started: no server, broker or database.

## Start

You need Git, JDK 21, Python 3.10+ and an active Trial or Pro. If you read this inside
the prepared project, continue with step 2.

1. Create the project next to your clone of this repository:

   ```text
   python -B -X utf8 suite-support/prepare_project.py --project contract-lab --output ../contract-lab
   ```

2. Build it once, so that all libraries and the gRPC classes are in place:

   ```text
   cd ../contract-lab
   .\gradlew classes
   ```

   On Linux and macOS: `./gradlew classes`. The first build downloads Gradle and about 120 MB of
   libraries.

3. Open the folder in IntelliJ IDEA as a Gradle project and wait until the import
   and indexing finish. **Check → My Changes** says **No edits to check yet**,
   **Problems** says **No problems found**, **Map** shows 7 services.

Do not skip the build. While libraries are missing, ArchVerity does not see the Kafka
and RabbitMQ producers. 7.5.2 then answers **Needs review** and names the library it
could not find; 7.4.0 could call a breaking change harmless.

## Try one change

```text
python lab.py apply breaks/kafka-field-removed
```

Return to IDEA. **Check → My Changes** names the services that break, **Details**
shows both sides in the code and the deploy order. If the window still shows the
previous answer or says that part of the project could not be read, choose
**File → Reload All from Disk**, then **Check Again**.

```text
python lab.py reset
```

`reset` moves your edits to `git stash`, so nothing you tried is lost.
`python lab.py list` prints all changes with the expected answers.

Without Python, Git does the same: `git restore --source breaks/kafka-field-removed -- .`
makes the change, `git stash --include-untracked` takes it back.

## Review a branch

Every change is also a local branch with the same name. Choose **Check → Review a
Branch**, for example `breaks/http-enum-value` into `main`. Your files stay as they are.
Edits that are not committed do not change the answer for a branch.

Since 7.5.2 a branch gets the same answer as the same change under **My Changes**. In 7.4.0
`breaks/client-wrong-path`, `breaks/config-context-path`, `breaks/db-liquibase-rename`,
`breaks/openapi-field` and `breaks/pact-response` needed **My Changes**.

## Check all answers

```text
python lab.py verify
```

The script makes every change in turn, asks the running IDE through its MCP server,
compares the answer and restores the files. 50 changes take about a minute. It needs
the project open in IDEA 2025.3.6.1 or later and **Settings → Tools → MCP Server →
Enable MCP Server**. Pass another port with `--port`, and a part of a name or group to
check fewer: `python lab.py verify kafka`. The exit code is `0` when all answers match.

## Try another reviewer on the same changes

The branch names, this README and `scenarios.json` contain the answers. A reviewer that reads the repository would
find them. `blind.py` makes a copy without them:

```text
python blind.py make ../shop
```

The copy has `main` and `change-01` to `change-50` in a shuffled order. Give each branch to the reviewer as a pull
request into `main`, or as a diff to a colleague, and fill `shop-sheet.csv`, which lies next to the copy:

| Column | What to write |
| --- | --- |
| `says` | `breaks`: another service or the running version stops working. `unsure`: it may, the code does not prove it. `defect`: the contract holds, the change has another problem. `safe`: nothing to say |
| `services` | The services on the other side it names, separated by commas |
| `place`, `minutes` | For you: the file and line it gives, and the time until the answer |

```text
python blind.py score ../shop ../shop-sheet.csv
```

The score counts right, partly right and missed answers, and false alarms on the changes that are safe. We wrote the
lab for ArchVerity, so a high score of ArchVerity here is expected. It shows what kinds of changes a reviewer sees, not
how often they happen in your code. Some hosted reviewers do not allow their customers to publish such results: read
the terms before you share a score.

## The changes

The first part of the name is the expected answer.

| Name | Answer |
| --- | --- |
| `breaks/` | **Breaking**, with the services that stop working |
| `review/` | **Needs review**: the code does not prove the break, and the answer says what is missing |
| `passes/` | No break. 7.4.0 also asked to review services further down the call chain |
| `rollout/` | The new versions match, but no deploy order is safe |
| `look/` | The contract holds. A note under **Problems** names a defect that tests rarely catch |

<!-- changes:start -->

### HTTP

| Change | What is edited | Why it matters | Answer of 7.5.2 |
| --- | --- | --- | --- |
| `breaks/http-route` | `GET /payments/{paymentId}` moves to `/payments/by-id/{paymentId}` | `RestClient` in billing-service and the storefront still call the old path: 404 | **Breaks** billing-service, storefront |
| `breaks/http-method` | `@PostMapping("/{paymentId}/refund")` becomes `@PutMapping` | `RestTemplate.postForObject` in billing-service gets 405 | **Breaks** billing-service |
| `breaks/http-required-param` | `GET /customers/{customerId}/payments` gets a required `@RequestParam String currency` | `WebClient` in billing-service does not send it: 400 | **Breaks** billing-service |
| `breaks/http-request-field` | `CreatePayment` gets `@NotNull String channel` | The OpenFeign caller never sends it and `@Valid` answers 400 | **Breaks** order-service |
| `breaks/http-response-field` | `currency` leaves `PaymentView` | billing-service requires `currency` in `PaymentDetails` | **Breaks** billing-service |
| `breaks/http-json-name` | `@JsonProperty("payment_id")` on `PaymentView.id` | Java still compiles against `id()`, the JSON does not carry `id` any more | **Breaks** storefront |
| `breaks/http-field-type` | `PaymentView.amount` becomes a `String` such as `"10.00 EUR"` | The storefront reads a `number`, billing-service a `BigDecimal` | **Breaks** billing-service, storefront |
| `breaks/http-enum-value` | `PaymentStatus` gets `REFUNDED` | `PaymentResult.Status` in order-service has no such constant: Jackson throws `InvalidFormatException` | **Breaks** order-service |
| `breaks/http-empty-body` | `refund` returns `ResponseEntity<Void>` | billing-service reads `Refund` from an empty body and gets `null` | **Breaks** billing-service |
| `breaks/client-wrong-path` | The caller changes: OpenFeign path `/payment` instead of `/payments` | No controller maps the new path: 404 | **Breaks** payment-service |
| `passes/http-optional-field` | `CreatePayment` gets a nullable `String note` | An old caller omits it, the value is `null` | No break |
| `passes/http-response-field-added` | `PaymentView` gets `Instant createdAt` | The readers declare `@JsonIgnoreProperties(ignoreUnknown = true)` | No break |
| `passes/http-route-expand` | `find` answers on the old and on the new path | The expand step: callers can move one by one | No break |
| `passes/http-new-endpoint` | A new `GET /payments/{paymentId}/history` | Nobody calls it yet | No break |
| `passes/java-rename` | `PaymentView.amount` is renamed to `total` with `@JsonProperty("amount")` | The JSON stays the same | No break |
| `breaks/discovery-name` | `GET /payments/{paymentId}/receipt` moves to `/payments/receipts/{paymentId}` | The client names the service, and that service is in the project | **Breaks** notification-service |
| `review/validation-narrowed` | `@Size(max = 64)` on `customerId` becomes `@Size(max = 36)` | Values the previous version accepted can now be rejected; whether callers send them is not in the code | **Needs review** for order-service |
| `review/collection-element` | `PaymentSummary.amount` becomes `total`, an element of `List<PaymentSummary>` | The link to the caller is proven, which element properties it reads is not | **Needs review** for billing-service |

### Configuration

| Change | What is edited | Why it matters | Answer of 7.5.2 |
| --- | --- | --- | --- |
| `review/config-naming-strategy` | One line of YAML: `spring.jackson.property-naming-strategy: SNAKE_CASE` | Every multi-word JSON name of the service changes, no Java file does | **Needs review** for billing-service, notification-service, order-service, storefront |
| `breaks/config-context-path` | One line of YAML: `server.servlet.context-path: /api` | Every route moves under `/api`. The consumer Pact proves the break, the other callers need review | **Breaks** billing-service |

### Rollout

| Change | What is edited | Why it matters | Answer of 7.5.2 |
| --- | --- | --- | --- |
| `rollout/both-sides-moved` | `GET /payments/{paymentId}` moves to `/payments/by-id/{paymentId}` in the controller and in both callers | The new versions match. During a rolling deployment one side is still old | No break, **no deploy order is safe** |

### Kafka

| Change | What is edited | Why it matters | Answer of 7.5.2 |
| --- | --- | --- | --- |
| `breaks/kafka-topic` | The producer sends to `payments.completed.v2` | Both listeners keep reading `payments.completed` | **Breaks** billing-service, notification-service |
| `breaks/kafka-field-removed` | `orderId` leaves `PaymentCompleted` | `orderId` is `required = true` in both listeners | **Breaks** billing-service, notification-service |
| `breaks/kafka-listener-stricter` | The listener requires a new `invoiceId` | Neither the current producer nor the records already in the topic carry it | **Breaks** payment-service |
| `passes/kafka-optional-field` | `PaymentCompleted` gets a nullable `String channel` | Listeners ignore or default it | No break |
| `review/kafka-group` | `groupId = "billing"` becomes `"billing-v2"` | The new group starts at `auto.offset.reset`: records are skipped or read again | **Needs review** for payment-service |
| `look/kafka-key` | The record key changes from `orderId` to `paymentId` | Events of one order can land on different partitions and lose their order | Note `AFG-KAFKA-020` |

### RabbitMQ

| Change | What is edited | Why it matters | Answer of 7.5.2 |
| --- | --- | --- | --- |
| `breaks/rabbit-field` | `customerEmail` leaves `OrderPlaced` | `OrderNotice.customerEmail` is `required = true` | **Breaks** notification-service |
| `review/rabbit-routing-key` | The routing key becomes `orders.placed` | No declared binding matches it. A binding made on the broker is not visible in the code | **Needs review** for notification-service |

### gRPC

| Change | What is edited | Why it matters | Answer of 7.5.2 |
| --- | --- | --- | --- |
| `breaks/grpc-field-type` | `ReserveRequest.quantity` changes from `int32` to `string` | Another wire type under the same field number | **Breaks** inventory-service, order-service |
| `breaks/grpc-unimplemented` | `StockEndpoint` no longer overrides `reserve` | The code compiles, the generated base class answers `UNIMPLEMENTED` | **Breaks** order-service |
| `breaks/grpc-streaming` | `Reserve` returns `stream ReserveReply` | The deployed unary stub accepts exactly one message and fails on the second | **Breaks** order-service |
| `passes/grpc-new-field` | `ReserveRequest` gets `string warehouse = 3` | Unknown and missing fields are part of proto3 | No break |

### Database

| Change | What is edited | Why it matters | Answer of 7.5.2 |
| --- | --- | --- | --- |
| `breaks/db-drop-column` | Flyway `DROP COLUMN currency`, the field leaves the entity too | The version being replaced still selects and inserts `currency` | **Breaks** payment-service |
| `breaks/db-not-null` | Flyway adds `channel VARCHAR(16) NOT NULL` without a default | `INSERT` of the running version does not name the column | **Breaks** payment-service |
| `breaks/db-enum-order` | `BACKORDERED` is inserted before `RESERVED` in `StockState` | `@Enumerated` stores positions: saved `1` now reads as `BACKORDERED` | **Breaks** inventory-service |
| `breaks/db-liquibase-rename` | Liquibase renames `quantity` to `on_hand` | The running inventory-service still reads `quantity` | **Breaks** inventory-service |
| `passes/db-nullable-column` | Flyway adds a nullable `note` column | The running version neither reads nor needs it | No break |
| `look/db-index-lock` | `CREATE INDEX` without `CONCURRENTLY` on `payments` | PostgreSQL blocks writes to the table until the index is built | Note `AFG-DB-001` |

### Outside contracts

| Change | What is edited | Why it matters | Answer of 7.5.2 |
| --- | --- | --- | --- |
| `breaks/openapi-field` | `rate` is renamed to `percentage` in the OpenAPI file of an outside service | `TaxClient.TaxRate` requires `rate` | **Breaks** billing-service |
| `breaks/pact-response` | `refundId` leaves `RefundView` | The consumer Pact of billing-service expects it. `RefundGatewayTest` stays green: its stub still answers with `refundId` | **Breaks** billing-service |
| `breaks/typescript-field` | `PaymentView.status` becomes `state` | `payments.ts` in the storefront reads `status` | **Breaks** storefront |

### Hidden defects

| Change | What is edited | Why it matters | Answer of 7.5.2 |
| --- | --- | --- | --- |
| `look/self-invocation` | `createAll` calls `create` of its own class | The call bypasses the Spring proxy, `@Transactional` on `create` does not apply | Note `AFG-TX-002` |
| `look/event-in-transaction` | `PaymentEvents.completed` becomes `@Transactional` | The send does not roll back with the database: an event about a payment that does not exist stays in the topic | Note `AFG-TX-001` |
| `look/async-not-enabled` | `@Async` without `@EnableAsync` | The method runs on the caller's thread | Note `AFG-ENABLE-001` |
| `look/scheduled-write` | A `@Scheduled` job that writes, without a distributed lock | Every replica runs it at the same time | Note `AFG-SCHEDULE-001` |
| `look/no-read-timeout` | order-service loses `read-timeout` for OpenFeign | A slow payment-service holds the threads of order-service | Note `AFG-RESILIENCE-004` |
| `look/kafka-no-error-handler` | `KafkaErrorHandling` is deleted in billing-service | The default handler skips a failing record after 10 attempts | Note `AFG-KAFKA-019` |
| `look/unbounded-result` | A new `GET /payments/all` answers with `findAll()` | The answer grows with the table | Note `AFG-RESILIENCE-005` |
| `look/liveness-db` | The liveness group includes the database | One database outage restarts every instance | Note `AFG-OPS-001` |

<!-- changes:end -->

## What else to look at here

| Where | What you see |
| --- | --- |
| **Map → Graph** | The system from the diagram above, read from the code |
| `PaymentController.java`, above `find` | The callers of the endpoint, billing-service and storefront |
| **Check → What Breaks?** on a clean project | Who breaks if `GET /payments/{paymentId}` changes, before any edit |
| **Copy PR Description** after `apply` | Affected services, deploy order and migration steps as Markdown |
| `RefundGatewayTest` on the branch `breaks/pact-response` | The test is green while the provider no longer sends `refundId` |

## Limits

- All sources are synthetic. With ArchVerity 7.4.0 in IntelliJ IDEA 2026.3.2 on Linux all 50 answers of that
  version matched, [see the record](../../docs/evidence/release-7.4.0-20261223/README.md#contract-lab). The picture
  above shows that run.
- A build of the 7.5.2 sources in IDEA 2025.3.6.1 on Linux matched 45 of 50 on December 24, 2026. The other five
  name the TypeScript storefront, and that IDE ran without the JavaScript plugin.
- The TypeScript client is read only with the bundled JavaScript plugin.
- An answer describes the source code. It does not observe a running system.

Report a different answer in [Issues](https://github.com/lMysticl/ArchVerity-Demo/issues)
with the name of the change and the versions of IDEA and ArchVerity.
