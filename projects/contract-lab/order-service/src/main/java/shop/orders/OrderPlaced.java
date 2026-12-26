package shop.orders;

import jakarta.validation.constraints.NotNull;
import java.math.BigDecimal;

public record OrderPlaced(
        @NotNull String orderId,
        @NotNull String customerEmail,
        BigDecimal total) {
}
