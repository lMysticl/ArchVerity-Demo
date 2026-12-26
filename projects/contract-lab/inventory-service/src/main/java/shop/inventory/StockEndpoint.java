package shop.inventory;

import io.grpc.stub.StreamObserver;
import org.springframework.stereotype.Component;
import shop.stock.ReleaseReply;
import shop.stock.ReleaseRequest;
import shop.stock.ReserveReply;
import shop.stock.ReserveRequest;
import shop.stock.StockGrpc;

@Component
public class StockEndpoint extends StockGrpc.StockImplBase {
    @Override
    public void reserve(ReserveRequest request, StreamObserver<ReserveReply> observer) {
        observer.onNext(ReserveReply.newBuilder().setReserved(request.getQuantity() > 0).build());
        observer.onCompleted();
    }

    @Override
    public void release(ReleaseRequest request, StreamObserver<ReleaseReply> observer) {
        observer.onNext(ReleaseReply.newBuilder().setReleased(true).build());
        observer.onCompleted();
    }
}
