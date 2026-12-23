package shop.notifications;

import org.apache.kafka.clients.consumer.ConsumerRecord;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.stereotype.Component;

@Component
public class PaymentCompletedListener {
    @KafkaListener(topics = "payments.completed", groupId = "notifications")
    public void onPayment(ConsumerRecord<String, PaymentNotice> record) {
        System.out.println("Paid: " + record.value().orderId());
    }
}
