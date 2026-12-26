package shop.notifications;

import org.springframework.amqp.rabbit.annotation.RabbitListener;
import org.springframework.stereotype.Component;

@Component
public class OrderPlacedListener {
    @RabbitListener(queues = "notifications.orders")
    public void onOrderPlaced(OrderNotice notice) {
        System.out.println("Mail to " + notice.customerEmail());
    }
}
