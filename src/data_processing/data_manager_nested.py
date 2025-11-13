from pathlib import Path
import pandas as pd
import json
from typing import Dict, List, Optional

class DataManager:
    def __init__(self):
        self.project_root = Path.cwd()
        self.raw_data_path = self.project_root / 'data' / 'raw'
        
    def discover_structure(self):
        """Discover the complete nested structure of the data"""
        print("🔍 DISCOVERING DATA STRUCTURE")
        print("=" * 60)
        
        if not self.raw_data_path.exists():
            print("❌ data/raw directory not found!")
            return None
        
        structure = {}
        
        # Iterate through circuit folders
        for circuit_dir in self.raw_data_path.iterdir():
            if circuit_dir.is_dir() and circuit_dir.name != '__MACOSX':
                circuit_name = circuit_dir.name
                structure[circuit_name] = self._explore_circuit(circuit_dir)
        
        return structure
    
    def _explore_circuit(self, circuit_path: Path) -> Dict:
        """Explore a single circuit directory (may have nested race folders)"""
        circuit_info = {
            'path': circuit_path,
            'type': 'flat',  # or 'nested'
            'races': {},
            'files': {}
        }
        
        # Check if there are subdirectories (race folders)
        subdirs = [d for d in circuit_path.iterdir() if d.is_dir() and not d.name.startswith('.')]
        csv_files = [f for f in circuit_path.glob('*.csv')]
        
        if subdirs and not csv_files:
            # Nested structure: circuit/race_1/, circuit/race_2/
            circuit_info['type'] = 'nested'
            for race_dir in subdirs:
                race_name = race_dir.name
                circuit_info['races'][race_name] = self._explore_race(race_dir)
        elif csv_files and not subdirs:
            # Flat structure: circuit/*.csv
            circuit_info['type'] = 'flat'
            circuit_info['files'] = self._categorize_files(csv_files)
        else:
            # Mixed structure (both subdirs and CSV files)
            circuit_info['type'] = 'mixed'
            circuit_info['files'] = self._categorize_files(csv_files)
            for race_dir in subdirs:
                race_name = race_dir.name
                circuit_info['races'][race_name] = self._explore_race(race_dir)
        
        return circuit_info
    
    def _explore_race(self, race_path: Path) -> Dict:
        """Explore a race directory"""
        csv_files = list(race_path.glob('*.csv'))
        return {
            'path': race_path,
            'files': self._categorize_files(csv_files),
            'file_count': len(csv_files)
        }
    
    def _categorize_files(self, file_paths: List[Path]) -> Dict:
        """Categorize CSV files by type"""
        categorized = {}
        
        for file_path in file_paths:
            file_type = self._categorize_file(file_path.name)
            file_size = file_path.stat().st_size / 1024 / 1024  # MB
            
            categorized[file_path.name] = {
                'type': file_type,
                'path': file_path,
                'size_mb': file_size
            }
        
        return categorized
    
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
    
    def print_structure_summary(self, structure: Dict):
        """Print a summary of the discovered structure"""
        print(f"\n📊 STRUCTURE SUMMARY")
        print("=" * 60)
        
        total_circuits = len(structure)
        total_races = 0
        total_files = 0
        
        for circuit_name, circuit_info in structure.items():
            print(f"\n🏁 {circuit_name.upper()}")
            print(f"   Structure: {circuit_info['type']}")
            
            if circuit_info['type'] == 'flat':
                file_count = len(circuit_info['files'])
                total_files += file_count
                print(f"   Files: {file_count}")
                
                # Show file types
                file_types = {}
                for file_info in circuit_info['files'].values():
                    file_type = file_info['type']
                    file_types[file_type] = file_types.get(file_type, 0) + 1
                print(f"   File types: {file_types}")
                
            else:  # nested or mixed
                race_count = len(circuit_info['races'])
                total_races += race_count
                print(f"   Races: {race_count}")
                
                for race_name, race_info in circuit_info['races'].items():
                    race_files = race_info['file_count']
                    total_files += race_files
                    print(f"     - {race_name}: {race_files} files")
                
                if circuit_info['type'] == 'mixed':
                    flat_files = len(circuit_info['files'])
                    total_files += flat_files
                    print(f"   Additional files: {flat_files}")
        
        print(f"\n📈 TOTALS:")
        print(f"   Circuits: {total_circuits}")
        print(f"   Races: {total_races}")
        print(f"   Files: {total_files}")
    
    def find_telemetry_files(self, structure: Dict) -> List[Path]:
        """Find all telemetry files across the structure"""
        telemetry_files = []
        
        for circuit_name, circuit_info in structure.items():
            if circuit_info['type'] == 'flat':
                # Look for telemetry in flat structure
                for file_name, file_info in circuit_info['files'].items():
                    if file_info['type'] == 'telemetry':
                        telemetry_files.append(file_info['path'])
            else:
                # Look for telemetry in race folders
                for race_name, race_info in circuit_info['races'].items():
                    for file_name, file_info in race_info['files'].items():
                        if file_info['type'] == 'telemetry':
                            telemetry_files.append(file_info['path'])
                
                # Also check flat files in mixed structure
                for file_name, file_info in circuit_info['files'].items():
                    if file_info['type'] == 'telemetry':
                        telemetry_files.append(file_info['path'])
        
        return telemetry_files
    
    def load_telemetry_sample(self, structure: Dict, sample_size: int = 1000):
        """Load a sample from the first telemetry file found"""
        telemetry_files = self.find_telemetry_files(structure)
        
        if not telemetry_files:
            print("❌ No telemetry files found!")
            return None
        
        first_telemetry = telemetry_files[0]
        print(f"\n🧪 Loading sample from: {first_telemetry}")
        
        try:
            df = pd.read_csv(first_telemetry, nrows=sample_size)
            print(f"✅ Success! Loaded {len(df)} rows, {len(df.columns)} columns")
            print(f"📊 Columns: {list(df.columns)}")
            
            # Basic analysis
            if 'CarID' in df.columns:
                print(f"🚗 Cars in sample: {df['CarID'].nunique()}")
                print(f"🚗 Car IDs: {df['CarID'].unique()}")
            
            if 'Speed' in df.columns:
                print(f"🎯 Speed range: {df['Speed'].min():.1f} - {df['Speed'].max():.1f}")
            
            return df
            
        except Exception as e:
            print(f"❌ Error loading telemetry: {e}")
            return None

def main():
    """Test the data manager with nested structure"""
    print("🚀 GR CUP DATA MANAGER - NESTED STRUCTURE")
    print("=" * 60)
    
    dm = DataManager()
    
    # Discover complete structure
    structure = dm.discover_structure()
    
    if not structure:
        print("❌ No data structure found!")
        return
    
    # Print summary
    dm.print_structure_summary(structure)
    
    # Load a telemetry sample
    dm.load_telemetry_sample(structure, 500)
    
    # Save structure to file for reference
    structure_file = dm.project_root / 'docs' / 'data_structure.json'
    structure_file.parent.mkdir(exist_ok=True)
    
    # Convert Path objects to strings for JSON serialization
    serializable_structure = {}
    for circuit, circuit_info in structure.items():
        serializable_structure[circuit] = {
            'type': circuit_info['type'],
            'path': str(circuit_info['path']),
            'races': {},
            'files': {}
        }
        
        for race, race_info in circuit_info.get('races', {}).items():
            serializable_structure[circuit]['races'][race] = {
                'path': str(race_info['path']),
                'file_count': race_info['file_count'],
                'files': {name: {**info, 'path': str(info['path'])} 
                         for name, info in race_info['files'].items()}
            }
        
        for file, file_info in circuit_info.get('files', {}).items():
            serializable_structure[circuit]['files'][file] = {
                **file_info,
                'path': str(file_info['path'])
            }
    
    with open(structure_file, 'w') as f:
        json.dump(serializable_structure, f, indent=2)
    
    print(f"\n💾 Structure saved to: {structure_file}")

if __name__ == "__main__":
    main()