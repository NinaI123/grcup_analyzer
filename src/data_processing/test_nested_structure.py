from pathlib import Path

def analyze_folder_structure():
    """Just show us what the folder structure looks like"""
    data_dir = Path('../data/raw')
    
    print("📁 CURRENT FOLDER STRUCTURE:")
    print(f"Root: {data_dir.absolute()}")
    
    if not data_dir.exists():
        print("❌ data/raw directory doesn't exist!")
        return
    
    # List all subdirectories (circuits)
    circuits = [d for d in data_dir.iterdir() if d.is_dir()]
    print(f"\n🏁 Found {len(circuits)} circuits:")
    
    for circuit in circuits:
        print(f"\n  📂 {circuit.name}/")
        
        # List CSV files in this circuit
        csv_files = list(circuit.glob('*.csv'))
        print(f"     CSV files: {len(csv_files)}")
        
        for csv_file in csv_files[:3]:  # Show first 3 files
            print(f"       - {csv_file.name}")
        
        if len(csv_files) > 3:
            print(f"       ... and {len(csv_files) - 3} more")
    
    # Count total CSV files
    all_csv_files = list(data_dir.rglob('*.csv'))
    print(f"\n📊 TOTAL: {len(all_csv_files)} CSV files across all circuits")

if __name__ == "__main__":
    analyze_folder_structure()