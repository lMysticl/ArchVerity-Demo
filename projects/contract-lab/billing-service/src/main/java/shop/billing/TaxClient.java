package shop.billing;

import com.fasterxml.jackson.annotation.JsonProperty;
import java.math.BigDecimal;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.service.annotation.GetExchange;
import org.springframework.web.service.annotation.HttpExchange;

@HttpExchange("https://tax.example.test")
public interface TaxClient {
    @GetExchange("/rates/{country}")
    TaxRate rate(@PathVariable("country") String country);

    record TaxRate(String country, @JsonProperty(value = "rate", required = true) BigDecimal rate) {
    }
}
