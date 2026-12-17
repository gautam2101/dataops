{{ config(
    materialized='incremental',
    unique_key='order_id',
    incremental_strategy='merge'
) }}

WITH source_data AS (

    SELECT *
    FROM {{ source('bronze', 'raw_orders') }}

    {% if is_incremental() %}

    WHERE updated_at >= (
        SELECT COALESCE(
            DATEADD('day', -1, MAX(updated_at)),
            '1900-01-01'::TIMESTAMP_NTZ
        )
        FROM {{ this }}
    )

    {% endif %}

),

cleaned AS (

    SELECT
        order_id,
        customer_id,
        order_amount,
        UPPER(TRIM(order_status)) AS order_status,
        order_date,
        updated_at

    FROM source_data

    WHERE order_id IS NOT NULL

)

SELECT *
FROM cleaned

QUALIFY ROW_NUMBER() OVER (
    PARTITION BY order_id
    ORDER BY updated_at DESC NULLS LAST
) = 1