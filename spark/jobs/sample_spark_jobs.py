import argparse
import time
import logging

from pyspark.sql import SparkSession
from pyspark.sql import functions as F


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("dataops-spark")


def orders_etl(spark):
    """Successful ETL pipeline."""

    df = spark.range(100_000)

    result = (
        df.withColumn("amount", F.col("id") * 10)
        .withColumn("category", F.col("id") % 10)
        .groupBy("category")
        .agg(F.sum("amount").alias("total_amount"))
    )

    result.show()

    logger.info("Orders ETL completed successfully")


def customer_etl(spark):
    """Data quality failure."""

    records = [
        (1, "Gautam"),
        (2, "Rahul"),
        (None, "Amit"),
    ]

    df = spark.createDataFrame(
        records,
        ["customer_id", "customer_name"]
    )

    validated = df.withColumn(
        "validated_id",
        F.when(
            F.col("customer_id").isNull(),
            F.raise_error(
                F.lit("Data quality failure: customer_id contains NULL")
            )
        ).otherwise(F.col("customer_id"))
    )

    validated.collect()


def payment_etl(spark):
    """Simulated processing failure."""

    df = spark.range(1000)

    result = df.withColumn(
        "payment_status",
        F.when(
            F.col("id") == 500,
            F.raise_error(
                F.lit("Simulated payment processing failure")
            )
        ).otherwise(F.lit("SUCCESS"))
    )

    result.collect()


def slow_partition(iterator):
    """Introduce controlled processing latency."""

    time.sleep(5)

    yield from iterator


def sales_etl(spark):
    """Slow processing scenario."""

    df = spark.range(
        100_000,
        numPartitions=4
    )

    result = (
        df.rdd
        .mapPartitions(slow_partition)
        .count()
    )

    logger.info("Processed sales records: %s", result)


def product_etl(spark):
    """Skewed join scenario."""

    spark.conf.set(
        "spark.sql.adaptive.enabled", "false"
    )

    spark.conf.set(
        "spark.sql.autoBroadcastJoinThreshold", "-1"
    )

    fact = spark.range(200_000).withColumn(
        "product_id",
        F.when(
            F.col("id") < 180_000,
            F.lit(1)
        ).otherwise(F.col("id") % 100)
    )

    dimension = spark.range(100).select(
        F.col("id").alias("product_id")
    )

    result = fact.join(
        dimension,
        on="product_id",
        how="inner"
    )

    result.groupBy("product_id").count().show()

    logger.info("Skewed join execution completed")


def inventory_etl(spark):
    """Shuffle-intensive processing scenario."""

    df = spark.range(500_000)

    result = (
        df.withColumn("warehouse_id", F.col("id") % 100)
        .repartition(8, "warehouse_id")
        .groupBy("warehouse_id")
        .agg(
            F.count("*").alias("record_count"),
            F.sum("id").alias("total_inventory")
        )
        .orderBy("total_inventory")
    )

    result.show()

    logger.info("Inventory ETL completed")


JOBS = {
    "orders_etl": orders_etl,
    "customer_etl": customer_etl,
    "payment_etl": payment_etl,
    "sales_etl": sales_etl,
    "product_etl": product_etl,
    "inventory_etl": inventory_etl,
}


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--job",
        required=True,
        choices=JOBS.keys()
    )

    args = parser.parse_args()

    spark = (
        SparkSession.builder
        .appName(args.job)
        .getOrCreate()
    )

    spark.sparkContext.setLogLevel("WARN")

    try:

        logger.info("Starting job: %s", args.job)

        JOBS[args.job](spark)

        logger.info("Job completed: %s", args.job)

    except Exception:

        logger.exception(
            "Job failed: %s", args.job
        )

        raise

    finally:

        spark.stop()


if __name__ == "__main__":
    main()