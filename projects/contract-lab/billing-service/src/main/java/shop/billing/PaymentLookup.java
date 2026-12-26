package shop.billing;

import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;

@Component
public class PaymentLookup {
    private final RestClient payments = RestClient.builder()
            .baseUrl("http://payment-service")
            .requestFactory(HttpClients.withTimeouts())
            .build();

    public PaymentDetails find(String paymentId) {
        return payments.get().uri("/payments/{paymentId}", paymentId)
                .retrieve().body(PaymentDetails.class);
    }
}
