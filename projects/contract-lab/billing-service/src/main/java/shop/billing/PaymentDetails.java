package shop.billing;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.math.BigDecimal;

@JsonIgnoreProperties(ignoreUnknown = true)
public record PaymentDetails(
        String id,
        @JsonProperty(value = "amount", required = true) BigDecimal amount,
        @JsonProperty(value = "currency", required = true) String currency) {
}
