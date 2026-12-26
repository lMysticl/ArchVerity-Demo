package shop.notifications;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import com.fasterxml.jackson.annotation.JsonProperty;

@JsonIgnoreProperties(ignoreUnknown = true)
public record OrderNotice(
        String orderId,
        @JsonProperty(value = "customerEmail", required = true) String customerEmail) {
}
