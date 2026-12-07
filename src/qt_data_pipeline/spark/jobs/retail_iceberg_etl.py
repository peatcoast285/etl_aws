import sys

from pyspark.sql import SparkSession


def argument(name: str) -> str:
    return sys.argv[sys.argv.index(name) + 1]


def table_properties(target_file_size_bytes: int) -> str:
    return (
        "TBLPROPERTIES ("
        "'format-version'='2', "
        "'write.format.default'='parquet', "
        "'write.parquet.compression-codec'='zstd', "
        f"'write.target-file-size-bytes'='{target_file_size_bytes}', "
        "'write.object-storage.enabled'='true')"
    )


def main() -> None:
    warehouse = argument("--warehouse")
    catalog = argument("--catalog-name")
    source = argument("--source-prefix")
    endpoint = argument("--endpoint-url")
    jdbc_uri = argument("--jdbc-uri")
    jdbc_user = argument("--jdbc-user")
    jdbc_password = argument("--jdbc-password")
    target_file_size_bytes = int(argument("--target-file-size-bytes"))
    if target_file_size_bytes <= 0:
        raise ValueError("--target-file-size-bytes must be positive")
    access_key = argument("--aws-access-key-id")
    secret_key = argument("--aws-secret-access-key")
    spark = (
        SparkSession.builder
        .config(f"spark.sql.catalog.{catalog}", "org.apache.iceberg.spark.SparkCatalog")
        .config(f"spark.sql.catalog.{catalog}.type", "jdbc")
        .config(f"spark.sql.catalog.{catalog}.uri", jdbc_uri)
        .config(f"spark.sql.catalog.{catalog}.jdbc.user", jdbc_user)
        .config(f"spark.sql.catalog.{catalog}.jdbc.password", jdbc_password)
        .config(f"spark.sql.catalog.{catalog}.jdbc.schema-version", "V1")
        .config(f"spark.sql.catalog.{catalog}.jdbc.init-catalog-tables", "false")
        .config(f"spark.sql.catalog.{catalog}.io-impl", "org.apache.iceberg.aws.s3.S3FileIO")
        .config(f"spark.sql.catalog.{catalog}.warehouse", warehouse)
        .config(f"spark.sql.catalog.{catalog}.s3.endpoint", endpoint)
        .config(f"spark.sql.catalog.{catalog}.s3.path-style-access", "true")
        .config("spark.sql.extensions", "org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions")
        .config("spark.hadoop.fs.s3a.endpoint", endpoint)
        .config("spark.hadoop.fs.s3a.path.style.access", "true")
        .config("spark.hadoop.fs.s3a.access.key", access_key)
        .config("spark.hadoop.fs.s3a.secret.key", secret_key)
        .getOrCreate()
    )
    spark.sparkContext._jvm.org.apache.spark.sql.execution.datasources.jdbc.DriverRegistry.register("org.postgresql.Driver")
    for namespace in ("silver", "gold"):
        spark.sql(f"CREATE NAMESPACE IF NOT EXISTS {catalog}.{namespace}")
    customers = spark.read.option("header", True).csv(f"{source}/customers/")
    products = spark.read.option("header", True).csv(f"{source}/products/")
    orders = spark.read.option("header", True).csv(f"{source}/orders/")
    customers.createOrReplaceTempView("raw_customers")
    products.createOrReplaceTempView("raw_products")
    orders.createOrReplaceTempView("raw_orders")
    properties = table_properties(target_file_size_bytes)
    spark.sql(f"CREATE OR REPLACE TABLE {catalog}.silver.customers USING iceberg {properties} AS SELECT customer_id, customer_unique_id, customer_city, customer_state FROM raw_customers")
    spark.sql(f"CREATE OR REPLACE TABLE {catalog}.silver.products USING iceberg {properties} AS SELECT product_id, product_category_name, CAST(product_weight_g AS INT) AS product_weight_g, CAST(product_length_cm AS INT) AS product_length_cm, CAST(product_height_cm AS INT) AS product_height_cm, CAST(product_width_cm AS INT) AS product_width_cm FROM raw_products")
    spark.sql(f"CREATE OR REPLACE TABLE {catalog}.silver.orders USING iceberg {properties} AS SELECT order_id, customer_id, product_id, CAST(order_timestamp AS TIMESTAMP) AS order_timestamp, CAST(quantity AS INT) AS quantity, CAST(unit_price AS DECIMAL(12,2)) AS unit_price, CAST(freight_value AS DECIMAL(12,2)) AS freight_value FROM raw_orders")
    spark.sql(f"CREATE OR REPLACE TABLE {catalog}.gold.daily_sales USING iceberg {properties} AS SELECT CAST(order_timestamp AS DATE) AS order_date, COUNT(DISTINCT order_id) AS order_count, SUM(quantity) AS item_count, CAST(SUM(quantity * unit_price) AS DECIMAL(14,2)) AS gross_sales FROM {catalog}.silver.orders GROUP BY CAST(order_timestamp AS DATE)")
    spark.sql(f"CREATE OR REPLACE TABLE {catalog}.gold.customer_summary USING iceberg {properties} AS SELECT customer_id, COUNT(DISTINCT order_id) AS order_count, CAST(SUM(quantity * unit_price) AS DECIMAL(14,2)) AS lifetime_sales FROM {catalog}.silver.orders GROUP BY customer_id")
    spark.stop()


if __name__ == "__main__":
    main()
