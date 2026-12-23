package shop.payments;

import com.fasterxml.jackson.annotation.JsonProperty;
import java.math.BigDecimal;

public record PaymentCompleted(
        @JsonProperty(value = "paymentId", required = true) String paymentId,
        @JsonProperty(value = "orderId", required = true) String orderId,
        BigDecimal amount) {
}
