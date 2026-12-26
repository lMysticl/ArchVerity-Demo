package shop.payments;

import jakarta.validation.constraints.NotNull;
import java.math.BigDecimal;

public record PaymentView(
        @NotNull String id,
        @NotNull BigDecimal amount,
        @NotNull String currency,
        @NotNull PaymentStatus status) {
}
