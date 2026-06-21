#!/usr/bin/env python
# coding: utf-8

import argparse
import pandas as pd
from sqlalchemy import create_engine
from tqdm.auto import tqdm
import os

dtype = {
    "VendorID": "Int64",
    "passenger_count": "Int64",
    "trip_distance": "float64",
    "RatecodeID": "Int64",
    "store_and_fwd_flag": "string",
    "PULocationID": "Int64",
    "DOLocationID": "Int64",
    "payment_type": "Int64",
    "fare_amount": "float64",
    "extra": "float64",
    "mta_tax": "float64",
    "tip_amount": "float64",
    "tolls_amount": "float64",
    "improvement_surcharge": "float64",
    "total_amount": "float64",
    "congestion_surcharge": "float64"
}

parse_dates = [
    "tpep_pickup_datetime",
    "tpep_dropoff_datetime"
]

def run():
    parser = argparse.ArgumentParser()
    parser.add_argument('--pg-user', required=True)
    parser.add_argument('--pg-pass', required=True)
    parser.add_argument('--pg-host', required=True)
    parser.add_argument('--pg-port', required=True)
    parser.add_argument('--pg-db', required=True)
    parser.add_argument('--target-table', required=True)
    parser.add_argument('--chunksize', type=int, default=100000)
    parser.add_argument('--year', type=int, required=True)
    parser.add_argument('--month', type=int, required=True)
    args = parser.parse_args()

    year = args.year
    month = args.month
    prefix = 'https://github.com/DataTalksClub/nyc-tlc-data/releases/download/yellow'
    url = f'{prefix}/yellow_tripdata_{year}-{str(month).zfill(2)}.csv.gz'
    # url = f'{prefix}/yellow_tripdata_{year}-0{month}.csv.gz'
    local_file = 'yellow_tripdata.csv.gz'
    print(f'Downloading {url}...')
    os.system(f'wget {url} -O {local_file}')

    engine = create_engine(f'postgresql://{args.pg_user}:{args.pg_pass}@{args.pg_host}:{args.pg_port}/{args.pg_db}')

    df_iter = pd.read_csv(
        local_file,
        dtype=dtype,
        parse_dates=parse_dates,
        iterator=True,
        chunksize=args.chunksize,
    )

    first = True

   
    for df_chunk in tqdm(df_iter):
        if first:
            df_chunk.head(n=0).to_sql(name=args.target_table, con=engine, if_exists='replace')
            first = False
        df_chunk.to_sql(name=args.target_table, con=engine, if_exists='append')

if __name__ == '__main__':
    run()