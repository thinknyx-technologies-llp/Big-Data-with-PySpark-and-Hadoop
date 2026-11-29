from pyspark.sql import SparkSession 
from pyspark.sql.functions import col, when, sum, rand  

def main(): 

    # 1. Initialize the Spark Session without a hardcoded master 

    spark = SparkSession.builder .appName("ShopSphere-Skew-Fix") .getOrCreate() 

    # 2. Generate the Skewed Data 

    print("--- Generating 10 million skewed transactions ---") 

    skewed_df = spark.range(0, 10000000).withColumn( 

        "product_category",  

        when(col("id") < 9000000, "Electronics").otherwise("Apparel") 

    ).withColumn("purchase_amount", col("id") % 100)  

    skewed_df.show(5)  

    # 3. Standard Aggregation (Simulating the Skewed execution) 
    print("--- Executing standard groupBy (Skewed) ---") 
    skewed_df.groupBy("product_category").agg(sum("purchase_amount")).show()  

    # 4. The Fix: Two-Stage Salting 
    print("--- Executing Two-Stage Salting Fix ---")      

    # Step A: Add the salt 
    salted_df = skewed_df.withColumn("salt", (rand() * 10).cast("int"))      

    # Step B: STAGE 1 - Distributed Partial Aggregation 

    print("Running Stage 1: Distributed Partial Aggregation...") 

    stage_1_df = salted_df.groupBy("product_category", "salt") .agg(sum("purchase_amount").alias("partial_revenue"))     

    # Step C: STAGE 2 - Final Roll-Up 
    print("Running Stage 2: Final Roll-Up...") 
    final_report_df = stage_1_df.groupBy("product_category") .agg(sum("partial_revenue").alias("total_revenue")) .orderBy("total_revenue", ascending=False)     

    final_report_df.show()  

    # 5. Gracefully terminate the Spark session 
    spark.stop()  

if __name__ == "__main__": 
    main()
