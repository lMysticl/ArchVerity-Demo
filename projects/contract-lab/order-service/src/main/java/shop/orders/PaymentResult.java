package shop.orders;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;

@JsonIgnoreProperties(ignoreUnknown = true)
public record PaymentResult(String id, Status status) {
    public enum Status { PENDING, PAID, DECLINED }
}
