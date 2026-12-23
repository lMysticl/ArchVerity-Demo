package shop.billing;

import com.fasterxml.jackson.annotation.JsonProperty;
import java.math.BigDecimal;

public record PaymentReceived(
        @JsonProperty(value = "orderId", required = true) String orderId,
        BigDecimal amount) {
}
