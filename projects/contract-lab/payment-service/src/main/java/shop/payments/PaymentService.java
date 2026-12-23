package shop.payments;

import java.util.List;
import java.util.UUID;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
public class PaymentService {
    private final PaymentRepository repository;

    public PaymentService(PaymentRepository repository) {
        this.repository = repository;
    }

    @Transactional
    public PaymentView create(CreatePayment request) {
        PaymentEntity payment = new PaymentEntity(UUID.randomUUID().toString(),
                request.orderId(), request.customerId(), request.amount());
        return repository.save(payment).toView();
    }

    @Transactional(readOnly = true)
    public PaymentView find(String paymentId) {
        return repository.findById(paymentId).orElseThrow().toView();
    }

    @Transactional(readOnly = true)
    public List<PaymentSummary> byCustomer(String customerId, int limit) {
        return repository.findTop50ByCustomerIdOrderByIdDesc(customerId).stream()
                .limit(limit).map(PaymentEntity::toSummary).toList();
    }

    @Transactional
    public RefundView refund(String paymentId, RefundRequest request) {
        repository.findById(paymentId).orElseThrow();
        return new RefundView(UUID.randomUUID().toString(), paymentId);
    }
}
