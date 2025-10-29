# check_files.py
import os
import pandas as pd

print("Checking if files exist...")


data_files = ['data/movies.csv', 'data/ratings.csv']
for file in data_files:
    if os.path.exists(file):
        print(f"{file} - FOUND")
        size = os.path.getsize(file) / 1024  # Size in KB
        print(f"  File size: {size:.1f} KB")   
        try:
            df = pd.read_csv(file, nrows=3)
            print(f"  Columns: {list(df.columns)}")
            print(f"  First few rows look good!")
        except Exception as e:
            print(f"  Error reading: {e}")
    else:
        print(f" {file} - NOT FOUND")

print("\nFile check completed!")