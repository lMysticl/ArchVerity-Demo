package shop.billing;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import java.math.BigDecimal;
import java.time.Duration;
import java.util.List;
import org.springframework.stereotype.Component;
import org.springframework.web.reactive.function.client.WebClient;

@Component
public class CustomerPayments {
    private final WebClient payments = WebClient.create("http://payment-service");

    public List<Row> latest(String customerId) {
        return payments.get()
                .uri("/customers/{customerId}/payments?limit=20", customerId)
                .retrieve().bodyToFlux(Row.class).collectList().block(Duration.ofSeconds(3));
    }

    @JsonIgnoreProperties(ignoreUnknown = true)
    public record Row(String id, BigDecimal amount) {
    }
}
