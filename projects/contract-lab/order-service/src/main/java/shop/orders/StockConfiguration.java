package shop.orders;

import io.grpc.Channel;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import shop.stock.StockGrpc;

@Configuration
public class StockConfiguration {
    @Bean
    public StockGrpc.StockBlockingStub stockStub(Channel inventoryChannel) {
        return StockGrpc.newBlockingStub(inventoryChannel);
    }
}
