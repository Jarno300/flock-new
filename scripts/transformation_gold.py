import duckdb
import pandas as pd
import logging
import os
import glob

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def create_gold_layer():
    silver_path = 'data/silver/gbif_birds_silver.parquet'
    gold_path = 'data/gold/gbif_birds_gold.parquet'

    con = duckdb.connect()


    top_species = con.execute(f"""
    SELECT scientific_name, COUNT(*) as count
    FROM read_parquet('{silver_path}')
    GROUP BY scientific_name
    ORDER BY count DESC
    LIMIT 10
    """).df()

    hourly_observations = con.execute(f"""
    SELECT observation_date, COUNT(*) as count
    FROM read_parquet('{silver_path}')
    GROUP BY observation_date
    ORDER BY observation_date
    """).df()

    os.makedirs(os.path.dirname(gold_path), exist_ok=True)

    con.execute(f"""
    COPY (
        SELECT *
        FROM top_species
    ) TO '{gold_path}' (FORMAT 'parquet')
    """
    )

    print(f"Gold layer created successfully")

if __name__ == "__main__":
    create_gold_layer()

