from pathlib import Path
import pandas as pd
import json

def investigate_telemetry_structure():
    """Investigate what columns actually exist in the telemetry data"""
    print("🔍 INVESTIGATING TELEMETRY STRUCTURE")
    print("=" * 60)
    
    # Look at the first telemetry file we can find
    raw_dir = Path('data/raw')
    telemetry_files = list(raw_dir.rglob('*telemetry*.csv'))
    
    if not telemetry_files:
        print("❌ No telemetry files found!")
        return
    
    first_telemetry = telemetry_files[0]
    print(f"📖 Analyzing: {first_telemetry}")
    
    try:
        # Read first 50 rows to understand structure
        df = pd.read_csv(first_telemetry, nrows=50)
        
        print(f"✅ Successfully loaded {len(df)} rows")
        print(f"📊 Shape: {df.shape}")
        print(f"📋 Columns: {list(df.columns)}")
        print(f"🔢 Data types:\n{df.dtypes}")
        
        print(f"\n📝 First 5 rows:")
        print(df.head())
        
        print(f"\n🔍 Column details:")
        for col in df.columns:
            unique_count = df[col].nunique()
            sample_values = df[col].head(3).tolist()
            print(f"  - {col}: {df[col].dtype}, {unique_count} unique, sample: {sample_values}")
        
        # Check for potential car identifier columns
        potential_id_cols = []
        for col in df.columns:
            col_lower = col.lower()
            if any(keyword in col_lower for keyword in ['car', 'vehicle', 'id', 'driver', 'number']):
                potential_id_cols.append(col)
        
        if potential_id_cols:
            print(f"\n🚗 Potential car identifier columns: {potential_id_cols}")
        else:
            print(f"\n⚠️  No obvious car identifier columns found")
        
        # Save column analysis
        analysis = {
            'file_path': str(first_telemetry),
            'columns': list(df.columns),
            'data_types': {col: str(dtype) for col, dtype in df.dtypes.items()},
            'potential_car_ids': potential_id_cols,
            'sample_data': df.head(3).to_dict('records')
        }
        
        with open('docs/telemetry_structure.json', 'w') as f:
            json.dump(analysis, f, indent=2)
        
        print(f"\n💾 Analysis saved to docs/telemetry_structure.json")
        
        return df.columns.tolist()
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def check_multiple_circuits():
    """Check if column structure is consistent across circuits"""
    print(f"\n🔍 CHECKING CONSISTENCY ACROSS CIRCUITS")
    print("=" * 60)
    
    circuits_to_check = ['barber', 'COTA', 'indianapolis', 'Sonoma']
    circuit_columns = {}
    
    for circuit in circuits_to_check:
        circuit_path = Path(f'data/raw/{circuit}')
        if not circuit_path.exists():
            continue
            
        telemetry_files = list(circuit_path.rglob('*telemetry*.csv'))
        if telemetry_files:
            first_file = telemetry_files[0]
            try:
                df = pd.read_csv(first_file, nrows=10)
                circuit_columns[circuit] = list(df.columns)
                print(f"🏁 {circuit}: {len(df.columns)} columns")
            except Exception as e:
                print(f"❌ {circuit}: Error - {e}")
    
    # Check consistency
    if circuit_columns:
        all_columns = set()
        for cols in circuit_columns.values():
            all_columns.update(cols)
        
        print(f"\n📊 All unique columns across circuits: {sorted(all_columns)}")
        
        # Find common columns
        common_columns = set.intersection(*[set(cols) for cols in circuit_columns.values()])
        print(f"🔗 Common columns: {sorted(common_columns)}")
    
    return circuit_columns

def main():
    """Run the investigation"""
    print("🚀 TELEMETRY DATA INVESTIGATION")
    print("=" * 60)
    
    # Investigate first telemetry file
    columns = investigate_telemetry_structure()
    
    # Check consistency
    circuit_columns = check_multiple_circuits()
    
    if columns:
        print(f"\n🎯 NEXT STEPS:")
        print(f"1. Identify the actual car identifier column")
        print(f"2. Update our data processor to use the correct columns")
        print(f"3. Modify the lap compare tool accordingly")

if __name__ == "__main__":
    main()