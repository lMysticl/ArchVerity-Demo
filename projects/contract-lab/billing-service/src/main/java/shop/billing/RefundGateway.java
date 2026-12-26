package shop.billing;

import java.math.BigDecimal;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestTemplate;

@Component
public class RefundGateway {
    private final RestTemplate paymentsRestTemplate;

    public RefundGateway(RestTemplate paymentsRestTemplate) {
        this.paymentsRestTemplate = paymentsRestTemplate;
    }

    public Refund refund(String paymentId, BigDecimal amount) {
        return paymentsRestTemplate.postForObject("http://payment-service/payments/{paymentId}/refund",
                new RefundCommand(amount, "customer request"), Refund.class, paymentId);
    }

    public record RefundCommand(BigDecimal amount, String reason) {
    }

    public record Refund(String refundId, String paymentId) {
    }
}
