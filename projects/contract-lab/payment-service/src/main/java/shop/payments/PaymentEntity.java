package shop.payments;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.EnumType;
import jakarta.persistence.Enumerated;
import jakarta.persistence.Id;
import jakarta.persistence.Table;
import java.math.BigDecimal;

@Entity
@Table(name = "payments")
public class PaymentEntity {
    @Id
    @Column(name = "id")
    private String id;

    @Column(name = "order_id")
    private String orderId;

    @Column(name = "customer_id")
    private String customerId;

    @Column(name = "amount")
    private BigDecimal amount;

    @Column(name = "currency")
    private String currency;

    @Enumerated(EnumType.STRING)
    @Column(name = "status")
    private PaymentStatus status;

    protected PaymentEntity() {
    }

    public PaymentEntity(String id, String orderId, String customerId, BigDecimal amount) {
        this.id = id;
        this.orderId = orderId;
        this.customerId = customerId;
        this.amount = amount;
        this.currency = "EUR";
        this.status = PaymentStatus.PENDING;
    }

    public PaymentView toView() {
        return new PaymentView(id, amount, currency, status);
    }

    public PaymentSummary toSummary() {
        return new PaymentSummary(id, amount);
    }

    public PaymentCompleted toEvent() {
        return new PaymentCompleted(id, orderId, amount);
    }

    public void paid() {
        status = PaymentStatus.PAID;
    }
}
