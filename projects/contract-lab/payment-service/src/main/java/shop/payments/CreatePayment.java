package shop.payments;

import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;
import java.math.BigDecimal;

public record CreatePayment(
        @NotNull String orderId,
        @NotNull BigDecimal amount,
        @NotNull @Size(max = 64) String customerId) {
}
