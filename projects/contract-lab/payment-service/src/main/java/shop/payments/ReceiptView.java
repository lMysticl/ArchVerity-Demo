package shop.payments;

import jakarta.validation.constraints.NotNull;

public record ReceiptView(@NotNull String paymentId, @NotNull String file) {
}
