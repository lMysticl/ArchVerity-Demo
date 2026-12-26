package shop.orders;

import org.springframework.amqp.rabbit.core.RabbitTemplate;
import org.springframework.stereotype.Component;

@Component
public class OrderEvents {
    private final RabbitTemplate rabbit;

    public OrderEvents(RabbitTemplate rabbit) {
        this.rabbit = rabbit;
    }

    public void placed(OrderPlaced event) {
        rabbit.convertAndSend("shop.events", "order.placed", event);
    }
}
