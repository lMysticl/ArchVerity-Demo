package shop.payments;

import jakarta.validation.Valid;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/payments")
public class PaymentController {
    private final PaymentService payments;

    public PaymentController(PaymentService payments) {
        this.payments = payments;
    }

    @PostMapping
    public PaymentView create(@Valid @RequestBody CreatePayment request) {
        return payments.create(request);
    }

    @GetMapping("/{paymentId}")
    public PaymentView find(@PathVariable("paymentId") String paymentId) {
        return payments.find(paymentId);
    }

    @PostMapping("/{paymentId}/refund")
    public RefundView refund(@PathVariable("paymentId") String paymentId, @RequestBody RefundRequest request) {
        return payments.refund(paymentId, request);
    }

    @GetMapping("/{paymentId}/receipt")
    public ReceiptView receipt(@PathVariable("paymentId") String paymentId) {
        return new ReceiptView(paymentId, "/receipts/" + paymentId + ".pdf");
    }
}
