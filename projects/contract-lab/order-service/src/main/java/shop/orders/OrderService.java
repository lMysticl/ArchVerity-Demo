package shop.orders;

import org.springframework.stereotype.Service;

@Service
public class OrderService {
    private final PaymentsClient payments;
    private final StockClient stock;
    private final OrderEvents events;

    public OrderService(PaymentsClient payments, StockClient stock, OrderEvents events) {
        this.payments = payments;
        this.stock = stock;
        this.events = events;
    }

    public PaymentResult place(NewPayment payment, String sku, String customerEmail) {
        if (!stock.reserve(sku, 1)) {
            throw new IllegalStateException("Out of stock: " + sku);
        }
        PaymentResult result = payments.create(payment);
        events.placed(new OrderPlaced(payment.orderId(), customerEmail, payment.amount()));
        return result;
    }
}
