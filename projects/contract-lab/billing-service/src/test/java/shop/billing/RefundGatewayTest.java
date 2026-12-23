package shop.billing;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.method;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.requestTo;
import static org.springframework.test.web.client.response.MockRestResponseCreators.withSuccess;

import java.math.BigDecimal;
import org.junit.jupiter.api.Test;
import org.springframework.http.HttpMethod;
import org.springframework.http.MediaType;
import org.springframework.test.web.client.MockRestServiceServer;
import org.springframework.web.client.RestTemplate;

class RefundGatewayTest {
    @Test
    void readsTheRefundId() {
        RestTemplate rest = new RestTemplate();
        MockRestServiceServer server = MockRestServiceServer.bindTo(rest).build();
        // The stub keeps answering this way whatever payment-service does.
        server.expect(requestTo("http://payment-service/payments/p-1/refund"))
                .andExpect(method(HttpMethod.POST))
                .andRespond(withSuccess("{\"refundId\":\"r-1\",\"paymentId\":\"p-1\"}", MediaType.APPLICATION_JSON));

        assertEquals("r-1", new RefundGateway(rest).refund("p-1", BigDecimal.TEN).refundId());
        server.verify();
    }
}
