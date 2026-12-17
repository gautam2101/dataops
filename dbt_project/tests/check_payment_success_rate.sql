SELECT
    payment_method,
    success_rate

FROM {{ ref('payment_analytics') }}

WHERE success_rate < 0
   OR success_rate > 100
   OR success_rate IS NULL