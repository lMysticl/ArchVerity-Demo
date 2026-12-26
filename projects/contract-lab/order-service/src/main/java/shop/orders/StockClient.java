package shop.orders;

import org.springframework.stereotype.Component;
import shop.stock.ReserveReply;
import shop.stock.ReserveRequest;
import shop.stock.StockGrpc;

@Component
public class StockClient {
    private final StockGrpc.StockBlockingStub stock;

    public StockClient(StockGrpc.StockBlockingStub stock) {
        this.stock = stock;
    }

    public boolean reserve(String sku, int quantity) {
        ReserveReply reply = stock.reserve(ReserveRequest.newBuilder()
                .setSku(sku).setQuantity(quantity).build());
        return reply.getReserved();
    }
}
