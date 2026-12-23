# One contract mismatch, before you run an application

This small source-analysis demo contains two Java modules. Both compile, but
the OpenFeign caller sends `POST /payments/{paymentId}` and the Spring MVC
provider accepts `PUT /payments/{paymentId}`. No server, database, Docker,
credentials, or customer source code is needed.

![PaymentClient.java sends POST, PaymentController.java maps PUT, and ArchVerity reports an HTTP method mismatch](../../docs/media/7.4.0/figures/http-method-mismatch.png)

**Observed with ArchVerity 7.4.0 in IntelliJ IDEA 2026.3.2:** Problems shows
**HTTP method mismatch, Breaking**: "OpenFeign calls POST /payments/{paymentId},
but the resolved candidate set exposes PUT". After the repair the mismatch is gone
and a note about the missing read timeout remains.
[Run record](../../docs/evidence/release-7.4.0-20261223/README.md) ·
[Launch guide in Russian](../../docs/DEMO_RUNBOOK_RU.md#2-первый-finding-и-его-исправление) ·
[Article in Russian, recorded with 3.0.4](../../docs/FIRST_RESULT_ARTICLE_RU.md)

Prerequisites: an IntelliJ IDEA supported by your installed ArchVerity build,
JDK 21, a current ArchVerity package, and an active Trial or subscription.
An internet connection is needed for the first Gradle/dependency download.
This is a compileable analysis sample, not a runnable Spring Boot application.

## See the finding

1. Clone the public demo repository, prepare a disposable `first-result` copy
   using the linked instructions above, and open that output in IntelliJ IDEA as a Gradle project.
   Trust only the copy you obtained from the publisher. Wait for Gradle import
   and indexing to finish. Select JDK 21 or later if prompted.
2. Build with `./gradlew classes` (Windows: `.\gradlew.bat classes`). A successful
   build is expected even while the mismatch exists.
3. Open **View → Tool Windows → ArchVerity**. The first scan starts after indexing; **Problems → Scan Project** starts it by hand.
   This first scan does not require a Git repository or an edited file.
4. Open **Problems**, select **HTTP method mismatch** (`AFG-HTTP-001`), and inspect
   the client and server evidence. Use **Open PaymentClient.java** in the finding
   for the caller, and **Navigate → File** to open `PaymentController.java`:
   - `order-app/src/main/java/demo/orders/PaymentClient.java`
   - `payment-app/src/main/java/demo/payments/PaymentController.java`
5. In `PaymentClient.java`, change only `@PostMapping` to `@PutMapping`.
   Save and choose **Problems → Re-Scan Project**. The HTTP method mismatch should disappear.
   Both modules should still compile. Change it back to repeat the demo.

Expected result: a resolved method mismatch before the edit and no
`AFG-HTTP-001` for this call afterward. Other informational findings are not the
success criterion. A green build alone does not prove the analyzer result.

If no mismatch appears, check that both modules finished importing, the scan
covers the whole project, and `.archflow.yml` is at the project root. The alias
`payments.example.test` maps the explicit Feign URL to `payment-service`.
The reserved `.test` hostname is only a static-analysis example; this sample
makes no network request. Module names in the configuration cover both folder
analysis and this Gradle project's imported `.main` source sets. If you rename
the Gradle root project, update those module names too. A name-only discovery
client has inferred evidence; this demo uses an explicit URL so its mismatch
can be resolved. Record the IDE/plugin
versions and visible diagnostics before contacting support.

## Try a real change next

Prepare the [full workspace](../../docs/ARCHITECTURE_WALKTHROUGH_RU.md) for
isolated Impact mutations, Kafka/AMQP, DTOs and developer tools.
The [feature catalog](../../docs/FEATURE_CATALOG.md) connects every registered
entry point to its input and acceptance recipe.

## Distribution

The sample is supplied for evaluating ArchVerity. Gradle wrapper files retain
their upstream notices. Third-party libraries are downloaded from Maven
Central and are not bundled. No ArchVerity plugin binary or license is included.
