{{ config(materialized='table') }}

WITH source_data AS (

    SELECT *
    FROM {{ source('bronze', 'raw_payments') }}

),

cleaned AS (

    SELECT
        payment_id,
        order_id,
        payment_amount,
        UPPER(TRIM(payment_method)) AS payment_method,
        UPPER(TRIM(payment_status)) AS payment_status,
        updated_at

    FROM source_data

    WHERE payment_id IS NOT NULL

)

SELECT *
FROM cleaned

QUALIFY ROW_NUMBER() OVER (
    PARTITION BY payment_id
    ORDER BY updated_at DESC NULLS LAST
) = 1