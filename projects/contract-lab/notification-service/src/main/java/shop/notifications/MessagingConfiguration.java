package shop.notifications;

import org.springframework.amqp.core.Binding;
import org.springframework.amqp.core.BindingBuilder;
import org.springframework.amqp.core.Queue;
import org.springframework.amqp.core.TopicExchange;
import org.springframework.amqp.support.converter.Jackson2JsonMessageConverter;
import org.springframework.amqp.support.converter.MessageConverter;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

@Configuration
public class MessagingConfiguration {
    @Bean
    public TopicExchange shopEvents() {
        return new TopicExchange("shop.events");
    }

    @Bean
    public Queue orderNotices() {
        return new Queue("notifications.orders");
    }

    @Bean
    public Binding orderNoticesBinding() {
        return BindingBuilder.bind(orderNotices()).to(shopEvents()).with("order.placed");
    }

    @Bean
    public MessageConverter jsonMessages() {
        return new Jackson2JsonMessageConverter();
    }
}
