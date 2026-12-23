package shop.billing;

import org.apache.kafka.clients.consumer.ConsumerRecord;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.stereotype.Component;

@Component
public class InvoiceListener {
    @KafkaListener(topics = "payments.completed", groupId = "billing")
    public void onPayment(ConsumerRecord<String, PaymentReceived> record) {
        System.out.println("Invoice for " + record.key() + ": " + record.value().amount());
    }
}
