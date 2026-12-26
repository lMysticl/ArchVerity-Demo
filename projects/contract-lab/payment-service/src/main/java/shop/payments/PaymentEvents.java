package shop.payments;

import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.stereotype.Component;

@Component
public class PaymentEvents {
    private final KafkaTemplate<String, PaymentCompleted> kafka;

    public PaymentEvents(KafkaTemplate<String, PaymentCompleted> kafka) {
        this.kafka = kafka;
    }

    public void completed(PaymentCompleted event) {
        kafka.send("payments.completed", event.orderId(), event);
    }
}
