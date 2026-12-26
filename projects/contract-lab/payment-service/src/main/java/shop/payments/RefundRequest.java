package shop.payments;

import java.math.BigDecimal;

public record RefundRequest(BigDecimal amount, String reason) {
}
