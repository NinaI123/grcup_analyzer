from pathlib import Path
import pandas as pd
import json

def explore_raw_data():
    """Explore specifically the data/raw/ folder"""
    
    project_root = Path(__file__).parent
    raw_data_dir = project_root / 'data' / 'raw'
    
    print("🔍 EXPLORING DATA/RAW FOLDER")
    print("=" * 50)
    print(f"Raw data directory: {raw_data_dir}")
    print(f"Exists: {raw_data_dir.exists()}")
    
    if not raw_data_dir.exists():
        print("❌ data/raw directory doesn't exist!")
        return
    
    # List everything in data/raw/
    print(f"\n📁 Contents of data/raw/:")
    raw_items = list(raw_data_dir.iterdir())
    
    if not raw_items:
        print("  (empty folder)")
        print("\n💡 Please download the datasets and place the circuit folders here:")
        print("   data/raw/vir/")
        print("   data/raw/road_atlanta/")
        print("   etc.")
        return
    
    for item in raw_items:
        item_type = "DIR" if item.is_dir() else "FILE"
        print(f"  - {item.name} ({item_type})")
    
    # Look for CSV files recursively
    csv_files = list(raw_data_dir.rglob('*.csv'))
    print(f"\n📊 Found {len(csv_files)} CSV files in data/raw/:")
    
    if csv_files:
        # Group by circuit folder
        files_by_circuit = {}
        for csv_file in csv_files:
            circuit = csv_file.parent.name
            if circuit not in files_by_circuit:
                files_by_circuit[circuit] = []
            files_by_circuit[circuit].append(csv_file)
        
        # Print organized by circuit
        for circuit, files in files_by_circuit.items():
            print(f"\n🏁 {circuit.upper()} CIRCUIT:")
            for file_path in files:
                file_size = file_path.stat().st_size / 1024 / 1024  # Size in MB
                print(f"   📄 {file_path.name} ({file_size:.1f} MB)")
        
        # Quick sample analysis
        print(f"\n🧪 Sample Analysis of Key Files:")
        
        # Look for telemetry files first
        telemetry_files = [f for f in csv_files if 'telemetry' in f.name.lower()]
        if telemetry_files:
            sample_telemetry = telemetry_files[0]
            print(f"\n1. TELEMETRY FILE: {sample_telemetry.name}")
            try:
                df_sample = pd.read_csv(sample_telemetry, nrows=5)
                print(f"   Shape sample: {df_sample.shape}")
                print(f"   Columns: {list(df_sample.columns)}")
                if 'CarID' in df_sample.columns:
                    print(f"   CarIDs in sample: {df_sample['CarID'].unique()}")
            except Exception as e:
                print(f"   ❌ Error: {e}")
        
        # Look for lap time files
        lap_files = [f for f in csv_files if 'lap' in f.name.lower()]
        if lap_files:
            sample_lap = lap_files[0]
            print(f"\n2. LAP TIME FILE: {sample_lap.name}")
            try:
                df_sample = pd.read_csv(sample_lap, nrows=5)
                print(f"   Shape sample: {df_sample.shape}")
                print(f"   Columns: {list(df_sample.columns)}")
            except Exception as e:
                print(f"   ❌ Error: {e}")
    
    return csv_files

if __name__ == "__main__":
    csv_files = explore_raw_data()
    
    if csv_files:
        print(f"\n✅ SUCCESS! Found {len(csv_files)} CSV files to analyze.")
        print("\n🎯 Next steps: Data cleaning and joining")
    else:
        print(f"\n❌ No CSV files found in data/raw/")
        print("\n📥 Please download the datasets from the hackathon and:")
        print("   1. Create circuit folders in data/raw/ (e.g., 'vir', 'road_atlanta')")
        print("   2. Place the CSV files in their respective circuit folders")
        print("   3. Run this script again")