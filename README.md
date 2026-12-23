# ArchVerity Demo

**Catch Spring contract drift before merge.**

The provider can switch from POST to PUT while its caller still sends POST.
ArchVerity compares supported Spring contracts with a Git base in IntelliJ IDEA.
Use local analysis to inspect the affected consumer and both source locations,
or let your coding agent ask ArchVerity for that evidence through IntelliJ IDEA’s
MCP server on the modern package. Unresolved findings still need review; keep
your runtime tests.

The original **ArchVerity 5.8.2** labs use synthetic Java/Spring services.
The picture guide covers 6.1.3 and includes examples captured
with 6.1.0. You can try the static contract scenarios without starting a
broker or a database.

**[Start with the built-in IDEA demo](#start-with-the-built-in-idea-demo)** ·
[Try a separate-repository PR review](projects/spring-pr-evidence/README.md) ·
[Reproduce the POST/PUT mismatch](#start-with-a-compiling-contract-mismatch) ·
[Install / 14-day trial](https://plugins.jetbrains.com/plugin/34234-archverity--spring-microservice-contract-checker)

**[ArchVerity in pictures · Наглядный гид на русском](docs/VISUAL_GUIDE_RU.md)** — see a real break, open both files, then check the repair. For a particular action, open the [feature and command index for 6.1.3](docs/FEATURE_CATALOG_RU.md). The native screens are labelled with their capture version.

**[Start the guided tour →](docs/PRODUCT_TOUR_EN.md)** ·
**[Пошаговый маршрут на русском →](docs/PRODUCT_TOUR_RU.md)**

**Latest stable: 7.4.0.** Download
[7.4.0 for modern IntelliJ IDEA](https://plugins.jetbrains.com/plugin/34234-archverity--spring-microservice-contract-checker/versions/stable/1241116)
(builds `253.33813.55–263.*`) or
[7.4.0-2024.3 for IntelliJ IDEA 2024.3](https://plugins.jetbrains.com/plugin/34234-archverity--spring-microservice-contract-checker/versions/stable/1241117)
(builds `243.21565.193–243.*`).
[What changed in 7.4](https://archverity.hashnode.dev/why-spring-contracts-break-between-repositories-while-everything-still-compiles#what-changed-in-archverity-74) ·
[Which HTTP calls are linked](https://archverity.hashnode.dev/page/documentation#which-http-calls-are-linked).
[What changed in 6.1.3 (historical; Russian)](docs/VISUAL_GUIDE_RU.md#whats-new).
The original labs used [5.8.2, modern](https://plugins.jetbrains.com/plugin/34234-archverity-ai/versions/stable/1206577)
and [5.8.2-2024.3](https://plugins.jetbrains.com/plugin/34234-archverity-ai/versions/stable/1206580).
The legacy package has no ArchVerity MCP tools or modern IDE-assisted commit check.

[Coverage and limits for Stable 7.3.2](docs/DEMO_COVERAGE.md) ·
[Phased verification plan](docs/DEMO_PLAN.md)

## Start with the built-in IDEA demo

In ArchVerity’s tool window, open **Check → More Actions → Open Demo Project**.
This creates a separate example without cloning this repository or running
Python. You still need Git, JDK 21 and an active Trial or Pro. Import the
generated Gradle project and finish indexing; the first import can download
dependencies. In **Check → My Changes**, leave **Compare with** on **Last
commit**, then click **Check Changes**. Open **Details** and both source links:
the payment service requires a `priority` field the order caller does not send.

[Illustrated built-in walkthrough and repair](https://archverity.hashnode.dev/why-spring-contracts-break-between-repositories-while-everything-still-compiles#try-one-change-in-pictures).
For a different, independently reproducible mismatch with exact source files,
use the single-checkout fixture below, or try the [two independent Git repository recipe](projects/spring-pr-evidence/README.md).

## Start with a compiling contract mismatch

You need Git, Python 3.10+, JDK 21, a compatible IntelliJ IDEA and a separately
installed ArchVerity with an active Trial/Pro. First dependency downloads need
a network. This repository includes examples, not a plugin binary or licence.

```powershell
git clone https://github.com/lMysticl/ArchVerity-Demo.git
cd ArchVerity-Demo
python -B -X utf8 suite-support/prepare_project.py --project first-result --output ../archverity-first-demo
```

Open **the new `archverity-first-demo` folder** as a Gradle project with JDK 21.
Finish import/indexing. Compile with `.\gradlew.bat classes` (`./gradlew classes`
on Linux/macOS), then open **ArchVerity → Map → Scan Project → Problems**.
Older recordings use **Analyze Project**. Find **HTTP method mismatch
(AFG-HTTP-001)**: the Feign client sends POST while the provider accepts PUT.
Inspect both source locations, change `@PostMapping` to `@PutMapping` on the
caller, and rescan. The mismatch should disappear. Restore POST and scan again
to confirm it returns.
[Exact files, expected result and recovery](projects/first-result/README.md).

## See what the current product adds

For the harder cases, use the [three native 6.1.0 walkthroughs](projects/hard-cases/README.md):
matching HTTP changes with no safe rollout order, a DROP that breaks an older JPA
reader, and a Kafka reader that rejects the writer at the Git base. Each retains
its actual result, repair control, screenshots and limits. The older catalog and
tours below keep their original 5.8.2 scope.

| Question you need answered | Demonstration |
| --- | --- |
| What would break before I edit this field, route or Kafka call? | [Java What-if, then an actual HEAD review](docs/PRODUCT_TOUR_EN.md#2-ask-before-editing-check-the-real-edit-afterward) |
| Does the proposed fix resolve the affected caller? | [Apply fix and recheck, with compatible and UNKNOWN controls](docs/PRODUCT_TOUR_RU.md#проверить-реальное-изменение-и-применить-исправление) |
| Can a Spring Boot upgrade change our JSON without an API edit? | [New Boot upgrade lab: real mappers, four risks and explicit fixes](projects/boot-upgrade/README.md) |
| When does an ordinary Spring Boot Kafka payload change break its reader? | [Boot 3.5/4 wire chain, customization control and historical reader](projects/kafka-boot-lab/README.md) |
| What can I show a teammate? | [Copy for my team, review export, registry and recorded CI check](docs/PRODUCT_TOUR_EN.md#4-leave-with-something-your-team-can-use) |
| Can my coding agent check the other service before committing? | [Recorded MCP before/after workflow (historical 19-tool guide)](docs/MCP_TOUR_RU.md); the [current modern package](https://plugins.jetbrains.com/plugin/34234-archverity--spring-microservice-contract-checker) lists 23 tools |

## Choose the lab for your work

| Project | What you can observe |
| --- | --- |
| [first-result](projects/first-result/README.md) | Compiling Spring MVC/OpenFeign POST–PUT mismatch, source navigation, correction and return control |
| [workspace](docs/ARCHITECTURE_WALKTHROUGH_RU.md) | Java/Kotlin HTTP/Kafka/AMQP, nested DTOs, 19 isolated changes, review/fix and concrete developer-tool inputs |
| [boot-upgrade](projects/boot-upgrade/README.md) | Enum/Month/null/missing-field changes, real Boot 3.5.15 and 4.1.1 JSON, explicit fixes and an unproven-mapper control |
| [kafka-boot-lab](projects/kafka-boot-lab/README.md) | Ordinary Boot 3.5/4 Kafka: required-field break, additive control, customization uncertainty and old-producer history |
| [kafka-profile-lab](projects/kafka-profile-lab/README.md) | 12 isolated profile/cluster/serializer cases, including equal DTOs and unresolved evidence |
| [api-lab](projects/api-lab/README.md) | Local HTTP/WebSocket/gRPC, captures, assertions, deadlines, cancellation and cookies |
| [runtime-evidence](projects/runtime-evidence/README.md) | Real Actuator input and locally executed verification reports with explicit provenance |
| [mobile-lab](projects/mobile-lab/README.md) | Real Expo/React Native app, Metro/bundle, and separate SDK/device requirements |

**[Documentation index](docs/README.md)** · [All-lab launch runbook](docs/DEMO_RUNBOOK_RU.md) ·
[Capability recipes](docs/FEATURE_CATALOG.md) · [Registered controls](docs/ENTRY_POINTS_RU.md).

## Watch an actual IDE walkthrough

[![ArchVerity 5.0: route break, affected caller and fix](docs/media/archverity-5.0-route-break.png)](https://archverity.hashnode.dev/why-spring-contracts-break-between-repositories-while-everything-still-compiles#a-real-break-in-spring-petclinic-microservices)

[49-second Petclinic walkthrough](https://archverity.hashnode.dev/why-spring-contracts-break-between-repositories-while-everything-still-compiles#a-real-break-in-spring-petclinic-microservices),
recorded with **5.0** ([original MP4 file](docs/media/archverity-5.0-route-break.mp4)). The [HTTP article/video](docs/FIRST_RESULT_ARTICLE_RU.md)
and [Kafka profiles article/video](docs/KAFKA_PROFILES_ARTICLE_RU.md) were recorded
with **3.0.4**. These are historical demonstrations, not recordings of 5.8.2.
The versioned tours linked above cover newer actions. [Kafka's six inspectable exports](docs/evidence/kafka-3.0.4/README.md)
retain their original identities.

**Following an older recording?** The five primary tabs in the 5.8.2 tour are **Changes, Map,
Problems, Agents and Tools**. Changes opens with Summary (the answer) and Details
(changed contracts and both source locations). Use this map for older names:

| Name in the older guide | Where to look in 5.8.2 |
| --- | --- |
| Overview | Changes → Summary; project-wide existing findings are in Problems |
| Review / Impact | Changes → Summary / Details |
| Diagnostics / Findings | Problems |
| Architecture / Topology | Map |
| Inventory / Relations | Map → Inventory / Relations |

Older verdicts also reflect the analyzer version. Do not use a historical
`UNKNOWN` as the expected outcome of a current run: with a proven affected
caller, moving an HTTP route can be `BREAKING`. In the measured 5.3.2
[`extra-http-path` case](docs/evidence/engine-5.3.2-20261023/shipped-workspace.txt),
the change is `BREAKING`; preserving the old route removes those breaks and
leaves `REVIEW REQUIRED`. Insufficient evidence can still produce `UNKNOWN`.
[Current verification and its limits](docs/CURRENT_VERIFICATION_RU.md) ·
[Пояснение на русском](docs/PRODUCT_TOUR_RU.md#как-читать-старые-записи).

## Полная проверка

The 62 legacy function groups remain as an index; their recipes are refreshed
for the current tour. The registered-control matrix is checked against current
5.8.2 source rather than keeping an obsolete count. Maintainers can run:

```powershell
python -B -X utf8 suite-support/check_suite.py --plugin-source <plugin-source-root> --require-source
python -B -X utf8 -m unittest discover -s suite-support -p 'test_*.py' -v
```

Use the [run record](docs/RUN_RECORD.md) for actual IDEA/device/agent results and
[environment guide](docs/ENVIRONMENT_CHECKS_RU.md) for prerequisites. Input checks,
sample compilation, actual mapper execution and installed-plugin observations
are different evidence. UNKNOWN and a partial check remain visible.
[Dated verification records](docs/VERIFICATION_RU.md) retain their original scope.
[Current checks, historical engine results and their limits](docs/CURRENT_VERIFICATION_RU.md)
include the measured engine results, not just passing input checks.

During the trial, repeat one useful check on your own change: identify a real
consumer, understand the evidence, verify the fix and share the result. That is
the recurring workflow to evaluate before paying.

Sources are synthetic. Caches, local reports, credentials and generated mobile
projects stay out of Git. [Licensing and provenance](NOTICE.md).
