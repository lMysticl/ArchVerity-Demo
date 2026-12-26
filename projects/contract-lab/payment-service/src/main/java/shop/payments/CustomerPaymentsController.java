package shop.payments;

import java.util.List;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/customers")
public class CustomerPaymentsController {
    private final PaymentService payments;

    public CustomerPaymentsController(PaymentService payments) {
        this.payments = payments;
    }

    @GetMapping("/{customerId}/payments")
    public List<PaymentSummary> payments(
            @PathVariable("customerId") String customerId,
            @RequestParam("limit") int limit) {
        return payments.byCustomer(customerId, limit);
    }
}
