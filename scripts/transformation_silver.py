import os
import glob
import logging
import duckdb

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def create_silver_layer():
    bronze_path = 'data/bronze/gbif_birds_raw/occurrence.parquet'
    silver_dir = 'data/silver'
    output_file = os.path.join(silver_dir, 'gbif_birds_silver.parquet'.replace('\\', '/'))

    os.makedirs(silver_dir, exist_ok=True)

    valid_files = get_valid_parquet_files(bronze_path)
    if not valid_files:
        logging.error("No valid parquet files found")
        return None
    
    con = duckdb.connect()
    logging.info(f"Connected to DuckDB - creating silver layer")

    query = f"""
    COPY (
        SELECT
            gbifId as gbif_id,
            CASE
                WHEN regexp_full_match(eventDate, '^[0-9]{4}$') THEN try_strptime(eventDate || '-01-01', '%Y-%m-%d')
                ELSE TRY_CAST(eventDate AS TIMESTAMP)
            END as observation_date,
            scientificName as scientific_name,
            verbatimScientificName as scientific_name_verbatim,
            decimalLatitude as latitude,
            decimalLongitude as longitude,
            coordinatePrecision as coordinate_precision,
            elevation,
            elevationAccuracy as elevation_accuracy,
            depth,
            depthAccuracy as depth_accuracy,
            COALESCE(individualCount, 1) as bird_count,
            family,
            genus,
            datasetKey as source_dataset,
        FROM read_parquet({valid_files})
        WHERE eventDate IS NOT NULL
            AND decimalLatitude IS NOT NULL
            AND decimalLongitude IS NOT NULL
    ) TO '{output_file}' (FORMAT 'parquet')
    """

    try:
        con.execute(query)
        logging.info(f"Silver layer created successfully")

        size_mb = os.path.getsize(output_file) / (1024 * 1024)
        logging.info(f"Silver layer size: {size_mb:.2f} MB")
    except Exception as e:
        logging.error(f"Error creating silver layer: {e}")

def get_valid_parquet_files(directory_path):
    all_files = glob.glob(os.path.join(directory_path, '*'))

    valid_files = [f.replace('\\', '/') for f in all_files if os.path.isfile(f) and os.path.getsize(f) > 0]
    logging.info(f"Found {len(valid_files)} valid parquet files out of {len(all_files)} total files")
    return valid_files

if __name__ == "__main__":
    create_silver_layer()