package shop.orders;

import org.springframework.cloud.openfeign.FeignClient;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;

@FeignClient(name = "payments", url = "http://payment-service", path = "/payments")
public interface PaymentsClient {
    @PostMapping
    PaymentResult create(@RequestBody NewPayment payment);
}
