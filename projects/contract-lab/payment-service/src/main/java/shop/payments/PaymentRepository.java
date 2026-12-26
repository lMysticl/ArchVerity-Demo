package shop.payments;

import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;

public interface PaymentRepository extends JpaRepository<PaymentEntity, String> {
    List<PaymentEntity> findTop50ByCustomerIdOrderByIdDesc(String customerId);
}
