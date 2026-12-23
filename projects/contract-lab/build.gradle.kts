plugins {
    base
    id("com.google.protobuf") version "0.9.5" apply false
}

val springBootVersion: String by project
val springCloudVersion: String by project

subprojects {
    apply(plugin = "java")
    repositories { mavenCentral() }
    dependencies {
        "implementation"(platform("org.springframework.boot:spring-boot-dependencies:$springBootVersion"))
        "implementation"(platform("org.springframework.cloud:spring-cloud-dependencies:$springCloudVersion"))
        "implementation"("org.springframework.boot:spring-boot-starter")
    }
    tasks.withType<JavaCompile>().configureEach {
        options.release.set(21)
        options.encoding = "UTF-8"
        options.compilerArgs.add("-parameters")
    }
}
