SELECT
    payment_method,

    COUNT(*) AS total_payments,

    COUNT_IF(payment_status = 'SUCCESS')
        AS successful_payments,

    COUNT_IF(payment_status = 'FAILED')
        AS failed_payments,

    COUNT_IF(payment_status = 'PENDING')
        AS pending_payments,

    SUM(
        CASE
            WHEN payment_status = 'SUCCESS'
            THEN payment_amount
            ELSE 0
        END
    ) AS total_successful_amount,

    ROUND(
        100.0 * COUNT_IF(payment_status = 'SUCCESS')
        / NULLIF(COUNT(*), 0),
        2
    ) AS success_rate

FROM {{ ref('stg_payments') }}

GROUP BY payment_method