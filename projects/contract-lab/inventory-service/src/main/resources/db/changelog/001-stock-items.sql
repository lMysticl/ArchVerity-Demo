--liquibase formatted sql

--changeset shop:1
CREATE TABLE stock_items (
    sku VARCHAR(64) PRIMARY KEY,
    quantity INTEGER NOT NULL,
    state SMALLINT NOT NULL
);
