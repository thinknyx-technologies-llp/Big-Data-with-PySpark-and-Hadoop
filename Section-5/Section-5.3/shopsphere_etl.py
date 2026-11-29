from pyspark.sql import SparkSession 
from pyspark.sql.functions import count, sum, round  
# Initialize the Spark Session 
spark = SparkSession.builder .appName("ShopSphere-Nightly-ETL") .getOrCreate() 

# Extract 
print("Loading data from HDFS...") 
df = spark.read.parquet("hdfs://localhost:9000/shopsphere/processed/sales_parquet") 

# Transform 
print("Processing revenue aggregations...") 
revenue_df = df.groupBy("product_category") \ 
    .agg( 
        count("transaction_id").alias("total_transactions"), 
        round(sum("purchase_amount"), 2).alias("total_revenue") 
    ) 
 
print("Writing final report to HDFS...") 
revenue_df.write.parquet("hdfs://localhost:9000/shopsphere/reports/daily_revenue", mode="overwrite") 
 
# Gracefully release cluster resources 
spark.stop()
