"""Create independent disposable git repositories for a Spring HTTP review demo."""
import json
import subprocess
import sys
from pathlib import Path

def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args], text=True).strip()

def commit(repo, title):
    git(repo, "add", ".")
    git(repo, "-c", "user.name=ArchVerity Demo", "-c", "user.email=demo@example.invalid",
        "-c", "commit.gpgSign=false", "-c", "core.hooksPath=.git/no-hooks", "commit", "-qm", title)
    return git(repo, "rev-parse", "HEAD")

POM = """<project xmlns="http://maven.apache.org/POM/4.0.0">
  <modelVersion>4.0.0</modelVersion>
  <groupId>example</groupId><artifactId>{name}</artifactId><version>1.0-SNAPSHOT</version>
  <properties><maven.compiler.release>17</maven.compiler.release></properties>
  <dependencies>
    <dependency><groupId>org.springframework</groupId><artifactId>spring-web</artifactId><version>6.2.12</version></dependency>
  </dependencies>
  <build><plugins><plugin><groupId>org.apache.maven.plugins</groupId>
    <artifactId>maven-compiler-plugin</artifactId><version>3.13.0</version>
  </plugin></plugins></build>
</project>
"""
PROVIDER = """package demo;
import org.springframework.web.bind.annotation.*;
@RestController
public class PaymentController {
    @METHODMapping("/payments")
    public String create(@RequestBody Payment request) { return request.reference(); }
    public record Payment(String reference) {}
}
"""
CONSUMER = """package demo;
import org.springframework.web.client.RestClient;
public class OrdersClient {
    private final RestClient payments = RestClient.create("http://localhost:18080");
    public String createPayment(String reference) {
        return payments.post().uri("/payments").body(new Payment(reference)).retrieve().body(String.class);
    }
    public record Payment(String reference) {}
}
"""

# The caller names the provider only by address, so the provider has to own that port in its configuration.
PROVIDER_CONFIG = "spring.application.name=payment-service\nserver.port=18080\n"
CONSUMER_CONFIG = "spring.application.name=order-service\n"
# Not a repository: it lets IntelliJ IDEA open both checkouts as one Maven project.
WORKSPACE = """<project xmlns="http://maven.apache.org/POM/4.0.0">
  <modelVersion>4.0.0</modelVersion>
  <groupId>example</groupId><artifactId>spring-review</artifactId><version>1.0-SNAPSHOT</version>
  <packaging>pom</packaging>
  <modules><module>orders</module><module>payments</module></modules>
</project>
"""

# Declares who owns localhost:18080. Without it the link is inferred and the answer is "Needs review".
ARCHFLOW = """schemaVersion: 1
project:
  id: spring-review
  displayName: Two-repository review
services:
  order-service:
    modules: [orders]
  payment-service:
    modules: [payments]
    aliases: ["localhost:18080"]
"""

def make(root):
    root.mkdir(parents=True, exist_ok=False)
    (root / "pom.xml").write_text(WORKSPACE, encoding="utf-8")
    (root / ".archflow.yml").write_text(ARCHFLOW, encoding="utf-8")
    provider, consumer = root / "payments", root / "orders"
    for repo, config in ((provider, PROVIDER_CONFIG), (consumer, CONSUMER_CONFIG)):
        repo.mkdir()
        git(repo, "init", "-q")
        (repo / "pom.xml").write_text(POM.format(name=repo.name), encoding="utf-8")
        (repo / "src/main/java/demo").mkdir(parents=True)
        (repo / "src/main/resources").mkdir(parents=True)
        (repo / "src/main/resources/application.properties").write_text(config, encoding="utf-8")
    controller = provider / "src/main/java/demo/PaymentController.java"
    controller.write_text(PROVIDER.replace("METHOD", "Post"), encoding="utf-8")
    base = commit(provider, "POST endpoint")
    (consumer / "src/main/java/demo/OrdersClient.java").write_text(CONSUMER, encoding="utf-8")
    peer = commit(consumer, "Order service calls POST")
    controller.write_text(PROVIDER.replace("METHOD", "Put"), encoding="utf-8")
    incompatible = commit(provider, "AI-style edit changes POST to PUT")
    controller.write_text(PROVIDER.replace("METHOD", "Post").replace("    public record Payment", """    @PutMapping("/payments")
    public String update(@RequestBody Payment request) { return request.reference(); }
    public record Payment"""), encoding="utf-8")
    compatible = commit(provider, "Preserve compatibility with POST while adding PUT")
    for label, revision in (("baseline", base), ("breaking", incompatible), ("compatible", compatible)):
        git(provider, "branch", label, revision)
    return dict(provider_base=base, provider_breaking=incompatible, provider_compatible=compatible,
                orders_peer=peer)

if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: materialize.py NEW_DIRECTORY")
    print(json.dumps(make(Path(sys.argv[1]).resolve()), indent=2))
