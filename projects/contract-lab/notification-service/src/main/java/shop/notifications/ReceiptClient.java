package shop.notifications;

import org.springframework.cloud.openfeign.FeignClient;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;

// Found through service discovery: the address is not in the code, so the link stays inferred.
@FeignClient(name = "payment-service", path = "/payments")
public interface ReceiptClient {
    @GetMapping("/{paymentId}/receipt")
    Receipt receipt(@PathVariable("paymentId") String paymentId);

    record Receipt(String paymentId, String file) {
    }
}
