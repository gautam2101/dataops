WITH customers AS (

    SELECT *
    FROM {{ ref('stg_customers') }}

),

orders AS (

    SELECT *
    FROM {{ ref('stg_orders') }}

    WHERE order_status = 'COMPLETED'

),

customer_revenue AS (

    SELECT
        c.customer_id,
        c.customer_name,
        c.city,

        COUNT(o.order_id) AS total_orders,

        COALESCE(SUM(o.order_amount), 0) AS total_revenue,

        COALESCE(AVG(o.order_amount), 0) AS avg_order_value

    FROM customers c

    LEFT JOIN orders o
        ON c.customer_id = o.customer_id

    GROUP BY
        c.customer_id,
        c.customer_name,
        c.city

)

SELECT *
FROM customer_revenue