package shop.payments;

import jakarta.validation.constraints.NotNull;
import java.math.BigDecimal;

public record PaymentSummary(@NotNull String id, @NotNull BigDecimal amount) {
}
