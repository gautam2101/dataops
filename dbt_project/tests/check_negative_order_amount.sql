SELECT
    order_id,
    order_amount

FROM {{ ref('stg_orders') }}

WHERE order_amount < 0
   OR order_amount IS NULL