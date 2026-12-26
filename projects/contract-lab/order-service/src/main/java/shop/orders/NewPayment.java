package shop.orders;

import jakarta.validation.constraints.NotNull;
import java.math.BigDecimal;

public record NewPayment(
        @NotNull String orderId,
        @NotNull BigDecimal amount,
        @NotNull String customerId) {
}
