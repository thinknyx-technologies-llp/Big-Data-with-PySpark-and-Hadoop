from pyspark.sql import SparkSession 
from pyspark.sql.functions import count, sum, round 
spark = SparkSession.builder .appName("UI-Tuning-Demo") .master("local[*]") .getOrCreate() 
# Load data and run a heavy aggregation 
df = spark.read.parquet("hdfs://localhost:9000/shopsphere/processed/sales_parquet")  
revenue_df = df.groupBy("product_category") .agg(count("transaction_id"), sum("purchase_amount")) 
# Trigger the action 
revenue_df.show()
