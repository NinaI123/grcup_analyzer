from pathlib import Path
import pandas as pd
import json

class DataManager:
    def __init__(self):
        self.project_root = Path.cwd()
        self.raw_data_path = self.project_root / 'data' / 'raw'
        self.processed_data_path = self.project_root / 'data' / 'processed'
        
    def validate_structure(self):
        """Validate that the data structure is correct"""
        print("📁 VALIDATING DATA STRUCTURE")
        print("=" * 50)
        
        print(f"Project root: {self.project_root}")
        print(f"Raw data path: {self.raw_data_path}")
        print(f"Exists: {self.raw_data_path.exists()}")
        
        if not self.raw_data_path.exists():
            print("❌ data/raw directory not found!")
            return False
        
        # List all circuit folders
        circuit_folders = [d for d in self.raw_data_path.iterdir() if d.is_dir() and d.name != '__MACOSX']
        
        print(f"\n🏁 Found {len(circuit_folders)} circuit folders:")
        for folder in circuit_folders:
            csv_files = list(folder.glob('*.csv'))
            print(f"  - {folder.name}/: {len(csv_files)} CSV files")
        
        return True
    
    def get_circuit_info(self, circuit_name: str):
        """Get information about a specific circuit"""
        circuit_path = self.raw_data_path / circuit_name
        
        if not circuit_path.exists():
            print(f"❌ Circuit '{circuit_name}' not found")
            return None
        
        csv_files = list(circuit_path.glob('*.csv'))
        
        info = {
            'name': circuit_name,
            'path': circuit_path,
            'total_files': len(csv_files),
            'files': {}
        }
        
        # Categorize files
        for file_path in csv_files:
            file_type = self._categorize_file(file_path.name)
            file_size = file_path.stat().st_size / 1024 / 1024  # MB
            
            info['files'][file_path.name] = {
                'type': file_type,
                'path': file_path,
                'size_mb': file_size,
                'rows': self._count_rows(file_path) if file_size < 100 else 'large'  # Avoid reading huge files
            }
        
        return info
    
    def _categorize_file(self, filename: str) -> str:
        """Categorize files by their content"""
        filename_lower = filename.lower()
        
        if 'telemetry' in filename_lower:
            return 'telemetry'
        elif 'lap_time' in filename_lower:
            return 'lap_timing'
        elif 'lap_start' in filename_lower:
            return 'lap_start'
        elif 'lap_end' in filename_lower:
            return 'lap_end'
        elif 'results' in filename_lower and 'class' in filename_lower:
            return 'results_by_class'
        elif 'results' in filename_lower:
            return 'results'
        elif 'weather' in filename_lower:
            return 'weather'
        elif 'analysis' in filename_lower and 'section' in filename_lower:
            return 'section_analysis'
        elif 'best' in filename_lower and 'lap' in filename_lower:
            return 'best_laps'
        else:
            return 'other'
    
    def _count_rows(self, file_path: Path) -> int:
        """Quickly count rows in a CSV file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return sum(1 for line in f) - 1  # Subtract header
        except:
            return -1
    
    def load_telemetry_sample(self, circuit_name: str, sample_size: int = 1000):
        """Load a sample of telemetry data from a circuit"""
        circuit_info = self.get_circuit_info(circuit_name)
        if not circuit_info:
            return None
        
        telemetry_files = [
            f for f in circuit_info['files'].values() 
            if f['type'] == 'telemetry'
        ]
        
        if not telemetry_files:
            print(f"❌ No telemetry files found for {circuit_name}")
            return None
        
        # Use the first telemetry file
        telemetry_file = telemetry_files[0]['path']
        print(f"📖 Loading {sample_size} rows from {telemetry_file.name}...")
        
        try:
            df = pd.read_csv(telemetry_file, nrows=sample_size)
            return df
        except Exception as e:
            print(f"❌ Error loading {telemetry_file}: {e}")
            return None

def main():
    """Test the data manager with the current structure"""
    print("🚀 GR CUP DATA MANAGER")
    print("=" * 50)
    
    dm = DataManager()
    
    # Validate structure
    if not dm.validate_structure():
        return
    
    # Get list of circuits
    circuit_folders = [d for d in dm.raw_data_path.iterdir() if d.is_dir() and d.name != '__MACOSX']
    
    if circuit_folders:
        # Analyze first circuit
        first_circuit = circuit_folders[0].name
        print(f"\n🔍 Analyzing {first_circuit} circuit:")
        
        circuit_info = dm.get_circuit_info(first_circuit)
        if circuit_info:
            print(f"📊 Circuit: {circuit_info['name']}")
            print(f"📁 Total files: {circuit_info['total_files']}")
            
            # Show file breakdown
            file_types = {}
            for file_info in circuit_info['files'].values():
                file_type = file_info['type']
                file_types[file_type] = file_types.get(file_type, 0) + 1
            
            print(f"📋 File types: {file_types}")
            
            # Load telemetry sample
            print(f"\n🧪 Loading telemetry sample...")
            df_sample = dm.load_telemetry_sample(first_circuit, 500)
            
            if df_sample is not None:
                print(f"✅ Success! Loaded {len(df_sample)} rows")
                print(f"📊 Columns: {list(df_sample.columns)}")
                
                if 'CarID' in df_sample.columns:
                    print(f"🚗 Unique cars: {df_sample['CarID'].nunique()}")
                    print(f"🚗 Car IDs: {df_sample['CarID'].unique()}")
                
                if 'Speed' in df_sample.columns:
                    print(f"🎯 Speed range: {df_sample['Speed'].min():.1f} - {df_sample['Speed'].max():.1f}")

if __name__ == "__main__":
    main()