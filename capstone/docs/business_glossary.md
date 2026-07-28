# Business Glossary

## Order Amount

Order amount is the sum of `order_items.line_amount`. It represents the value of ordered items after discount.

## Revenue

Revenue is calculated as the sum of `order_items.line_amount` for orders where `orders.status` is not `cancelled`.

## Top Customer

A top customer is ranked by total revenue across their non-cancelled orders.

## Order Status

Order status is stored in `orders.status`. Supported values in the synthetic dataset include `created`, `processing`, `shipped`, `completed`, `pending`, and `cancelled`.

## Today

Today means the current container date returned by the runtime.

## Yesterday

Yesterday means one calendar day before the current container date.

## Monthly Trend

Monthly trend groups revenue by the `YYYY-MM` portion of `orders.order_date`.

## Customer Region

Customer region is stored in `customers.region` and is used for regional revenue analytics.

## Pending Order

A pending order is an order where `orders.status` equals `pending`.

## Completed Order

A completed order is an order where `orders.status` equals `completed`.
