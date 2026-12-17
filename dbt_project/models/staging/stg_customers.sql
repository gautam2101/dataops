{{ config(materialized='table') }}

WITH source_data AS (

    SELECT *
    FROM {{ source('bronze', 'raw_customers') }}

),

cleaned AS (

    SELECT
        customer_id,
        INITCAP(TRIM(customer_name)) AS customer_name,
        LOWER(TRIM(email)) AS email,
        INITCAP(TRIM(city)) AS city,
        created_at,
        updated_at

    FROM source_data

    WHERE customer_id IS NOT NULL

)

SELECT *
FROM cleaned

QUALIFY ROW_NUMBER() OVER (
    PARTITION BY customer_id
    ORDER BY updated_at DESC NULLS LAST
) = 1