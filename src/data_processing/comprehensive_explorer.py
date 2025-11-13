from pathlib import Path
import pandas as pd
import numpy as np
import json
from typing import Dict, List

class ComprehensiveExplorer:
    def __init__(self):
        self.project_root = Path.cwd()
        self.raw_data_path = self.project_root / 'data' / 'raw'
        self.all_circuits_data = {}
        
    def explore_all_circuits_completely(self):
        """Explore ALL circuits and ALL their files"""
        print("🔍 COMPREHENSIVE CIRCUIT EXPLORATION")
        print("=" * 70)
        
        # Get all circuit folders
        circuit_folders = [d for d in self.raw_data_path.iterdir() 
                          if d.is_dir() and d.name != '__MACOSX']
        
        print(f"📁 Found {len(circuit_folders)} circuit folders:")
        for circuit in circuit_folders:
            print(f"  - {circuit.name}")
        
        # Explore each circuit completely
        for circuit_folder in circuit_folders:
            circuit_name = circuit_folder.name
            print(f"\n{'='*70}")
            print(f"🏁 EXPLORING CIRCUIT: {circuit_name.upper()}")
            print(f"{'='*70}")
            
            self.all_circuits_data[circuit_name] = self._explore_circuit_completely(circuit_folder)
        
        # Generate comprehensive report
        self._generate_comprehensive_report()
        
        return self.all_circuits_data
    
    def _explore_circuit_completely(self, circuit_path: Path) -> Dict:
        """Explore a single circuit completely - all files and subfolders"""
        circuit_data = {
            'path': str(circuit_path),
            'total_files': 0,
            'file_types': {},
            'telemetry_files': [],
            'lap_files': [],
            'results_files': [],
            'other_files': [],
            'subfolders': []
        }
        
        # Check for subfolders (like Race 1, Race 2)
        subfolders = [d for d in circuit_path.iterdir() if d.is_dir() and not d.name.startswith('.')]
        
        if subfolders:
            print(f"📂 Found {len(subfolders)} subfolders:")
            for subfolder in subfolders:
                print(f"   └── {subfolder.name}/")
                subfolder_data = self._explore_subfolder(subfolder)
                circuit_data['subfolders'].append(subfolder_data)
                circuit_data['total_files'] += subfolder_data['file_count']
        
        # Explore files in main circuit folder
        csv_files = list(circuit_path.glob('*.csv'))
        other_files = [f for f in circuit_path.iterdir() if f.is_file() and f.suffix != '.csv']
        
        print(f"📄 Files in main folder: {len(csv_files)} CSV files")
        
        for csv_file in csv_files:
            file_info = self._analyze_file(csv_file)
            circuit_data['total_files'] += 1
            
            # Categorize file
            if 'telemetry' in csv_file.name.lower():
                circuit_data['telemetry_files'].append(file_info)
                circuit_data['file_types']['telemetry'] = circuit_data['file_types'].get('telemetry', 0) + 1
            elif 'lap' in csv_file.name.lower():
                circuit_data['lap_files'].append(file_info)
                circuit_data['file_types']['lap_timing'] = circuit_data['file_types'].get('lap_timing', 0) + 1
            elif 'result' in csv_file.name.lower():
                circuit_data['results_files'].append(file_info)
                circuit_data['file_types']['results'] = circuit_data['file_types'].get('results', 0) + 1
            else:
                circuit_data['other_files'].append(file_info)
                circuit_data['file_types']['other'] = circuit_data['file_types'].get('other', 0) + 1
            
            print(f"   ├── {csv_file.name} ({file_info['size_mb']:.1f} MB, {file_info['rows']} rows)")
        
        return circuit_data
    
    def _explore_subfolder(self, subfolder_path: Path) -> Dict:
        """Explore a subfolder (like Race 1, Race 2)"""
        subfolder_data = {
            'name': subfolder_path.name,
            'path': str(subfolder_path),
            'file_count': 0,
            'files': []
        }
        
        csv_files = list(subfolder_path.glob('*.csv'))
        
        for csv_file in csv_files:
            file_info = self._analyze_file(csv_file)
            subfolder_data['files'].append(file_info)
            subfolder_data['file_count'] += 1
            
            print(f"      ├── {csv_file.name} ({file_info['size_mb']:.1f} MB, {file_info['rows']} rows)")
        
        return subfolder_data
    
    def _analyze_file(self, file_path: Path) -> Dict:
        """Analyze a single CSV file"""
        file_info = {
            'name': file_path.name,
            'path': str(file_path),
            'size_mb': file_path.stat().st_size / 1024 / 1024,
            'rows': 0,
            'columns': [],
            'sample_data': None
        }
        
        try:
            # Read first few rows to understand structure
            df_sample = pd.read_csv(file_path, nrows=5)
            file_info['rows'] = self._count_rows(file_path)
            file_info['columns'] = list(df_sample.columns)
            file_info['sample_data'] = df_sample.head(2).to_dict('records')
            
            # Special analysis for telemetry files
            if 'telemetry' in file_path.name.lower():
                telemetry_analysis = self._analyze_telemetry_file(file_path)
                file_info.update(telemetry_analysis)
                
        except Exception as e:
            file_info['error'] = str(e)
        
        return file_info
    
    def _analyze_telemetry_file(self, file_path: Path) -> Dict:
        """Special analysis for telemetry files"""
        analysis = {}
        
        try:
            # Read larger sample for telemetry analysis to get better stats
            df_sample = pd.read_csv(file_path, nrows=5000)  # Increased from 1000 to 5000
            
            if 'telemetry_name' in df_sample.columns:
                # It's in long format
                unique_signals = df_sample['telemetry_name'].unique()
                analysis['format'] = 'long'
                analysis['unique_signals'] = [str(signal) for signal in unique_signals]  # Convert to string
                analysis['signal_count'] = len(unique_signals)
                
                if 'vehicle_id' in df_sample.columns:
                    unique_vehicles = df_sample['vehicle_id'].unique()
                    analysis['unique_vehicles'] = [str(vehicle) for vehicle in unique_vehicles]  # Convert to string
                    analysis['vehicle_count'] = len(unique_vehicles)
                
                if 'lap' in df_sample.columns:
                    unique_laps = df_sample['lap'].unique()
                    analysis['unique_laps'] = [int(lap) for lap in unique_laps]  # Convert to regular int
                    analysis['lap_count'] = len(unique_laps)
            
            else:
                # It might be in wide format already
                analysis['format'] = 'wide'
                telemetry_cols = [col for col in df_sample.columns 
                            if col not in ['timestamp', 'vehicle_id', 'lap', 'outing']]
                analysis['telemetry_columns'] = [str(col) for col in telemetry_cols]  # Convert to string
            
        except Exception as e:
            analysis['error'] = str(e)
        
        return analysis
    
    def _count_rows(self, file_path: Path) -> int:
        """Quickly count rows in a CSV file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return sum(1 for line in f) - 1  # Subtract header
        except:
            return -1
    
    def _generate_comprehensive_report(self):
        """Generate a comprehensive report of all findings"""
        print(f"\n{'='*70}")
        print(f"📊 COMPREHENSIVE EXPLORATION REPORT")
        print(f"{'='*70}")
        
        total_circuits = len(self.all_circuits_data)
        total_files = sum(circuit['total_files'] for circuit in self.all_circuits_data.values())
        total_telemetry_files = sum(len(circuit['telemetry_files']) for circuit in self.all_circuits_data.values())
        
        print(f"📈 OVERALL STATISTICS:")
        print(f"   • Circuits: {total_circuits}")
        print(f"   • Total files: {total_files}")
        print(f"   • Telemetry files: {total_telemetry_files}")
        
        print(f"\n🏁 CIRCUIT BREAKDOWN:")
        for circuit_name, circuit_data in self.all_circuits_data.items():
            print(f"\n   {circuit_name.upper()}:")
            print(f"      • Total files: {circuit_data['total_files']}")
            print(f"      • Telemetry files: {len(circuit_data['telemetry_files'])}")
            print(f"      • Lap files: {len(circuit_data['lap_files'])}")
            print(f"      • Results files: {len(circuit_data['results_files'])}")
            print(f"      • Subfolders: {len(circuit_data['subfolders'])}")
            
            # Show telemetry file details
            if circuit_data['telemetry_files']:
                print(f"      📊 Telemetry files:")
                for telemetry_file in circuit_data['telemetry_files']:
                    vehicles = telemetry_file.get('unique_vehicles', [])
                    vehicle_count = telemetry_file.get('vehicle_count', 0)
                    laps = telemetry_file.get('unique_laps', [])
                    lap_count = telemetry_file.get('lap_count', 0)
                    
                    print(f"         ├── {telemetry_file['name']}")
                    print(f"         │   └── Vehicles: {vehicle_count}, Laps: {lap_count}, Format: {telemetry_file.get('format', 'unknown')}")
        
        # Find the best circuit for analysis
        self._recommend_best_circuits()
        
        # Save detailed report
        self._save_detailed_report()
    
    def _recommend_best_circuits(self):
        """Recommend the best circuits for analysis based on data quality"""
        print(f"\n🎯 RECOMMENDED CIRCUITS FOR ANALYSIS:")
        print(f"{'='*70}")
        
        circuit_scores = {}
        
        for circuit_name, circuit_data in self.all_circuits_data.items():
            score = 0
            
            # Score based on telemetry files
            for telemetry_file in circuit_data['telemetry_files']:
                score += telemetry_file.get('vehicle_count', 0) * 10
                score += telemetry_file.get('lap_count', 0) * 5
                score += 20 if telemetry_file.get('format') == 'long' else 10
            
            # Bonus for multiple telemetry files
            score += len(circuit_data['telemetry_files']) * 15
            
            # Bonus for lap timing files
            score += len(circuit_data['lap_files']) * 10
            
            circuit_scores[circuit_name] = score
        
        # Sort circuits by score
        sorted_circuits = sorted(circuit_scores.items(), key=lambda x: x[1], reverse=True)
        
        for i, (circuit_name, score) in enumerate(sorted_circuits[:5], 1):
            circuit_data = self.all_circuits_data[circuit_name]
            telemetry_count = len(circuit_data['telemetry_files'])
            
            print(f"{i}. {circuit_name.upper()} (Score: {score})")
            print(f"   📊 {telemetry_count} telemetry files")
            
            if circuit_data['telemetry_files']:
                best_file = max(circuit_data['telemetry_files'], 
                              key=lambda x: x.get('vehicle_count', 0) * 10 + x.get('lap_count', 0) * 5)
                vehicles = best_file.get('vehicle_count', 0)
                laps = best_file.get('lap_count', 0)
                print(f"   🚗 Best file: {best_file['name']}")
                print(f"   📈 Vehicles: {vehicles}, Laps: {laps}")
    
    def _save_detailed_report(self):
        """Save detailed exploration report"""
        output_dir = Path('docs')
        output_dir.mkdir(exist_ok=True)
        
        # Convert Path objects to strings for JSON serialization
        serializable_data = {}
        for circuit_name, circuit_data in self.all_circuits_data.items():
            serializable_data[circuit_name] = {
                'path': circuit_data['path'],
                'total_files': circuit_data['total_files'],
                'file_types': circuit_data['file_types'],
                'telemetry_files': circuit_data['telemetry_files'],
                'lap_files': circuit_data['lap_files'],
                'results_files': circuit_data['results_files'],
                'subfolders': circuit_data['subfolders']
            }
        
        with open(output_dir / 'comprehensive_exploration_report.json', 'w') as f:
            json.dump(serializable_data, f, indent=2)
        
        print(f"\n💾 Detailed report saved to: docs/comprehensive_exploration_report.json")

def main():
    """Run the comprehensive exploration"""
    print("🚀 COMPREHENSIVE GR CUP DATA EXPLORER")
    print("=" * 70)
    
    explorer = ComprehensiveExplorer()
    all_data = explorer.explore_all_circuits_completely()
    
    print(f"\n✅ EXPLORATION COMPLETE!")
    print(f"📊 We now have a complete understanding of ALL circuits and ALL files")
    print(f"🎯 Use the recommended circuits for the best analysis results")

if __name__ == "__main__":
    main()