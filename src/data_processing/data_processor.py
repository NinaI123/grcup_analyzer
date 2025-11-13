from pathlib import Path
import pandas as pd
import numpy as np
import json
from typing import Dict, List, Optional, Tuple
from data_manager_nested import DataManager

class GRCupDataProcessor:
    def __init__(self):
        self.dm = DataManager()
        self.structure = self.dm.discover_structure()
        self.processed_data = {}
        
    def analyze_circuit(self, circuit_name: str):
        """Comprehensive analysis of a single circuit"""
        print(f"\n🏁 ANALYZING CIRCUIT: {circuit_name.upper()}")
        print("=" * 50)
        
        if circuit_name not in self.structure:
            print(f"❌ Circuit {circuit_name} not found!")
            return None
        
        circuit_info = self.structure[circuit_name]
        analysis = {
            'circuit_name': circuit_name,
            'structure_type': circuit_info['type'],
            'telemetry_files': [],
            'lap_data': [],
            'race_events': [],
            'golden_laps': {}
        }
        
        # Find all telemetry files
        telemetry_files = self._find_files_by_type(circuit_info, 'telemetry')
        analysis['telemetry_files'] = [str(f) for f in telemetry_files]
        
        print(f"📊 Found {len(telemetry_files)} telemetry files")
        
        # Analyze the first telemetry file to understand data structure
        if telemetry_files:
            first_telemetry = telemetry_files[0]
            telemetry_analysis = self._analyze_telemetry_file(first_telemetry)
            analysis.update(telemetry_analysis)
            
            # Find golden laps for this circuit
            golden_laps = self._find_golden_laps(circuit_info)
            analysis['golden_laps'] = golden_laps
        
        # Find lap timing data
        lap_files = self._find_files_by_type(circuit_info, 'lap_timing')
        analysis['lap_data'] = [str(f) for f in lap_files]
        
        print(f"⏱️  Found {len(lap_files)} lap timing files")
        
        self.processed_data[circuit_name] = analysis
        return analysis
    
    def _find_files_by_type(self, circuit_info: Dict, file_type: str) -> List[Path]:
        """Find files of a specific type in a circuit structure"""
        files = []
        
        if circuit_info['type'] == 'flat':
            # Search in flat files
            for file_name, file_info in circuit_info['files'].items():
                if file_info['type'] == file_type:
                    files.append(file_info['path'])
        else:
            # Search in race folders
            for race_name, race_info in circuit_info.get('races', {}).items():
                for file_name, file_info in race_info['files'].items():
                    if file_info['type'] == file_type:
                        files.append(file_info['path'])
            
            # Also check flat files in mixed structure
            for file_name, file_info in circuit_info.get('files', {}).items():
                if file_info['type'] == file_type:
                    files.append(file_info['path'])
        
        return files
    
    def _analyze_telemetry_file(self, telemetry_path: Path) -> Dict:
        """Analyze the structure and content of a telemetry file"""
        print(f"🔍 Analyzing telemetry: {telemetry_path.name}")
        
        try:
            # Read first 2000 rows for analysis
            df = pd.read_csv(telemetry_path, nrows=2000)
            
            analysis = {
                'telemetry_columns': list(df.columns),
                'sample_rows': len(df),
                'unique_cars': df['CarID'].nunique() if 'CarID' in df.columns else 0,
                'car_ids': df['CarID'].unique().tolist() if 'CarID' in df.columns else [],
                'data_types': {col: str(dtype) for col, dtype in df.dtypes.items()}
            }
            
            # Basic statistics for numeric columns
            numeric_stats = {}
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            for col in numeric_cols:
                if col in ['Speed', 'Gear', 'ath', 'aps', 'pbrake_f', 'pbrake_r']:
                    numeric_stats[col] = {
                        'min': float(df[col].min()),
                        'max': float(df[col].max()),
                        'mean': float(df[col].mean())
                    }
            
            analysis['numeric_stats'] = numeric_stats
            
            print(f"   ✅ Columns: {len(df.columns)}")
            print(f"   🚗 Cars: {analysis['unique_cars']}")
            if 'Speed' in numeric_stats:
                print(f"   🎯 Speed: {numeric_stats['Speed']['min']:.1f} - {numeric_stats['Speed']['max']:.1f}")
            
            return analysis
            
        except Exception as e:
            print(f"   ❌ Error analyzing telemetry: {e}")
            return {}
    
    def _find_golden_laps(self, circuit_info: Dict) -> Dict:
        """Find the fastest laps (golden laps) for this circuit"""
        golden_laps = {}
        
        # Look for best lap files
        best_lap_files = self._find_files_by_type(circuit_info, 'best_laps')
        
        for best_lap_file in best_lap_files:
            try:
                df_best = pd.read_csv(best_lap_file)
                if 'LapTime' in df_best.columns:
                    fastest_lap = df_best.loc[df_best['LapTime'].idxmin()]
                    race_name = best_lap_file.parent.name if best_lap_file.parent != Path(circuit_info['path']) else 'Overall'
                    
                    golden_laps[race_name] = {
                        'lap_time': float(fastest_lap['LapTime']),
                        'car_id': fastest_lap.get('CarID', 'Unknown'),
                        'source_file': str(best_lap_file)
                    }
            except Exception as e:
                print(f"   ⚠️  Could not read best laps file: {e}")
        
        return golden_laps
    
    def create_circuit_comparison(self):
        """Compare all circuits and their characteristics"""
        print(f"\n📈 CIRCUIT COMPARISON")
        print("=" * 60)
        
        comparison = {}
        
        for circuit_name in self.structure.keys():
            print(f"🔍 Processing {circuit_name}...")
            analysis = self.analyze_circuit(circuit_name)
            if analysis:
                comparison[circuit_name] = {
                    'telemetry_files': len(analysis['telemetry_files']),
                    'unique_cars': analysis.get('unique_cars', 0),
                    'golden_lap_time': min([lap['lap_time'] for lap in analysis['golden_laps'].values()]) if analysis['golden_laps'] else None,
                    'structure_type': analysis['structure_type']
                }
        
        # Print comparison table
        print(f"\n{'Circuit':<25} {'Telemetry Files':<15} {'Unique Cars':<12} {'Golden Lap':<12} {'Structure':<10}")
        print("-" * 80)
        
        for circuit, stats in comparison.items():
            golden_lap = f"{stats['golden_lap_time']:.3f}s" if stats['golden_lap_time'] else "N/A"
            print(f"{circuit:<25} {stats['telemetry_files']:<15} {stats['unique_cars']:<12} {golden_lap:<12} {stats['structure_type']:<10}")
        
        return comparison

def main():
    """Run the comprehensive data processing"""
    print("🚀 GR CUP DATA PROCESSOR")
    print("=" * 60)
    
    processor = GRCupDataProcessor()
    
    if not processor.structure:
        print("❌ No data structure found!")
        return
    
    print(f"✅ Discovered {len(processor.structure)} circuits")
    
    # 1. Create circuit comparison
    comparison = processor.create_circuit_comparison()
    
    # 2. Choose a target circuit for development (pick one with good data)
    target_circuit = list(processor.structure.keys())[0]  # First circuit
    print(f"\n🎯 SELECTED TARGET CIRCUIT: {target_circuit}")
    
    # 3. Detailed analysis of target circuit
    detailed_analysis = processor.analyze_circuit(target_circuit)
    
    # 4. Save analysis results
    output_dir = Path('data/processed')
    output_dir.mkdir(exist_ok=True)
    
    # Save circuit analysis
    with open(output_dir / 'circuit_analysis.json', 'w') as f:
        json.dump(processor.processed_data, f, indent=2)
    
    # Save comparison
    with open(output_dir / 'circuit_comparison.json', 'w') as f:
        json.dump(comparison, f, indent=2)
    
    print(f"\n💾 Analysis saved to data/processed/")
    print(f"📊 Ready to build the Lap Compare Tool for {target_circuit}!")

if __name__ == "__main__":
    main()