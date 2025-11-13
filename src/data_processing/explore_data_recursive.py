import pandas as pd
import os
from pathlib import Path

def find_all_csv_files(root_dir):
    """Find all CSV files recursively in subdirectories"""
    root_path = Path(root_dir)
    csv_files = list(root_path.rglob('*.csv'))  # Recursive search
    
    print(f"🔍 Found {len(csv_files)} CSV files in {root_dir}:")
    for csv_file in csv_files:
        print(f"   - {csv_file.relative_to(root_path)}")
    
    return csv_files

def explore_dataset(file_path):
    """Quick exploration of a single dataset"""
    print(f"\n{'='*60}")
    print(f"Exploring: {file_path}")
    print('='*60)
    
    try:
        df = pd.read_csv(file_path)
        
        print(f"Shape: {df.shape}")
        print(f"Memory: {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
        print(f"Columns: {list(df.columns)}")
        
        print("\nFirst 2 rows:")
        print(df.head(2))
        
        # Basic stats for numeric columns
        numeric_cols = df.select_dtypes(include=['number']).columns
        if len(numeric_cols) > 0:
            print(f"\nNumeric columns: {list(numeric_cols)}")
        
        # Check for key racing columns
        racing_columns = ['Speed', 'LapTime', 'POS', 'Gear', 'CarID', 'ath', 'aps', 'pbrake_f', 'pbrake_r']
        found_racing_cols = [col for col in racing_columns if col in df.columns]
        print(f"Racing columns found: {found_racing_cols}")
        
        if 'CarID' in df.columns:
            print(f"Unique cars: {df['CarID'].nunique()}")
            print(f"Car IDs sample: {df['CarID'].unique()[:5]}")  # First 5 car IDs
        
        return df
        
    except Exception as e:
        print(f"❌ Error reading {file_path}: {e}")
        return None

def main():
    data_dir = Path('../data/raw')
    
    if not data_dir.exists():
        print("❌ Data directory not found! Please download the datasets and place them in data/raw/")
        return
    
    # Find all CSV files recursively
    csv_files = find_all_csv_files(data_dir)
    
    if not csv_files:
        print("❌ No CSV files found in data/raw/ or its subdirectories")
        return
    
    all_data = {}
    
    for file_path in csv_files:
        df = explore_dataset(file_path)
        if df is not None:
            # Use relative path as key to avoid conflicts
            relative_path = file_path.relative_to(data_dir)
            all_data[str(relative_path)] = {
                'dataframe': df,
                'file_path': file_path,
                'circuit': file_path.parent.name
            }
    
    return all_data

if __name__ == "__main__":
    data_dict = main()