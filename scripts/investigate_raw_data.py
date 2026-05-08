import duckdb
import logging
import glob
import os

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def get_valid_parquet_files(directory_path):
    all_files = glob.glob(os.path.join(directory_path, '*'))

    valid_files = [f.replace('\\', '/') for f in all_files if os.path.isfile(f) and os.path.getsize(f) > 0]
    logging.info(f"Found {len(valid_files)} valid parquet files out of {len(all_files)} total files")
    return valid_files

def inspect_bronze_data():
    directory_path = 'data/bronze/gbif_birds_raw/occurrence.parquet'
    valid_files = get_valid_parquet_files(directory_path)
    con = duckdb.connect()

    logging.info(f"Inspecting data from: {directory_path}")

    try:
        columns_df = con.execute(f"""
        SELECT *
        FROM read_parquet({valid_files})
        LIMIT 0
        """).df()
        print("Columns:")
        print(list(columns_df.columns))

        result = con.execute(f"""
        SELECT scientificName, eventDate, decimalLatitude, decimalLongitude, countryCode
        FROM read_parquet({valid_files})
        LIMIT 5
        """).df()

        print(result)

        count = con.execute(f"SELECT COUNT(*) FROM read_parquet({valid_files})").fetchone()[0]
        print(f"Total rows: {count}")

    except duckdb.IOException as e:
        logging.error(f"Error inspecting data: {e}")
        return None


if __name__ == "__main__":
    inspect_bronze_data()