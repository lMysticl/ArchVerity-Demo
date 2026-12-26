package shop.inventory;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.Enumerated;
import jakarta.persistence.Id;
import jakarta.persistence.Table;

@Entity
@Table(name = "stock_items")
public class StockItem {
    @Id
    @Column(name = "sku")
    private String sku;

    @Column(name = "quantity")
    private int quantity;

    // Without EnumType.STRING, JPA stores the position of the constant.
    @Enumerated
    @Column(name = "state")
    private StockState state;

    protected StockItem() {
    }

    public StockItem(String sku, int quantity) {
        this.sku = sku;
        this.quantity = quantity;
        this.state = StockState.AVAILABLE;
    }
}
