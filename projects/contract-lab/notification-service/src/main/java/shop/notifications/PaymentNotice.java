package shop.notifications;

import com.fasterxml.jackson.annotation.JsonProperty;

public record PaymentNotice(
        @JsonProperty(value = "orderId", required = true) String orderId) {
}
