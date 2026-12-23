import com.google.protobuf.gradle.id

plugins { id("com.google.protobuf") }

val grpcVersion = "1.76.0"
val protobufVersion = "4.33.0"

dependencies {
    implementation("org.springframework.boot:spring-boot-starter-data-jpa")
    implementation("org.liquibase:liquibase-core")
    implementation("io.grpc:grpc-protobuf:$grpcVersion")
    implementation("io.grpc:grpc-stub:$grpcVersion")
    implementation("com.google.protobuf:protobuf-java:$protobufVersion")
    runtimeOnly("org.postgresql:postgresql")
    compileOnly("org.apache.tomcat:annotations-api:6.0.53")
}

sourceSets.main { proto.srcDir("$rootDir/proto") }

protobuf {
    protoc { artifact = "com.google.protobuf:protoc:$protobufVersion" }
    plugins { id("grpc") { artifact = "io.grpc:protoc-gen-grpc-java:$grpcVersion" } }
    generateProtoTasks { all().configureEach { plugins { id("grpc") } } }
}
