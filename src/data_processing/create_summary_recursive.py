import pandas as pd
import json
from pathlib import Path

def create_comprehensive_summary():
    """Create a comprehensive summary of all datasets across all circuits"""
    data_dir = Path('../data/raw')
    summary = {
        'circuits': {},
        'file_types': {},
        'overall_stats': {}
    }
    
    csv_files = list(data_dir.rglob('*.csv'))
    
    print(f"Processing {len(csv_files)} files across all circuits...")
    
    for file_path in csv_files:
        circuit = file_path.parent.name
        file_name = file_path.name
        
        print(f"  {circuit}/{file_name}")
        
        try:
            df = pd.read_csv(file_path)
            
            # Initialize circuit in summary if needed
            if circuit not in summary['circuits']:
                summary['circuits'][circuit] = {}
            
            # File summary
            file_summary = {
                'rows': len(df),
                'columns': list(df.columns),
                'memory_mb': df.memory_usage(deep=True).sum() / 1024**2,
                'data_types': df.dtypes.astype(str).to_dict()
            }
            
            # Add specific insights based on file content
            if 'Speed' in df.columns:
                file_summary['speed_stats'] = {
                    'min': float(df['Speed'].min()),
                    'max': float(df['Speed'].max()),
                    'mean': float(df['Speed'].mean())
                }
            
            if 'LapTime' in df.columns:
                file_summary['lap_time_stats'] = {
                    'min': float(df['LapTime'].min()),
                    'max': float(df['LapTime'].max()),
                    'mean': float(df['LapTime'].mean())
                }
            
            if 'CarID' in df.columns:
                file_summary['unique_cars'] = int(df['CarID'].nunique())
                file_summary['car_ids_sample'] = df['CarID'].unique()[:3].tolist()
            
            summary['circuits'][circuit][file_name] = file_summary
            
            # Track file types across all circuits
            file_type = file_name.split('_')[0] if '_' in file_name else 'other'
            if file_type not in summary['file_types']:
                summary['file_types'][file_type] = []
            summary['file_types'][file_type].append(f"{circuit}/{file_name}")
            
        except Exception as e:
            print(f"❌ Error with {file_path}: {e}")
    
    # Overall statistics
    summary['overall_stats'] = {
        'total_files': len(csv_files),
        'total_circuits': len(summary['circuits']),
        'file_types_count': {k: len(v) for k, v in summary['file_types'].items()}
    }
    
    # Save summary
    with open('../../docs/data_summary_comprehensive.json', 'w') as f:
        json.dump(summary, f, indent=2)
    
    print(f"\n📋 Comprehensive summary saved to docs/data_summary_comprehensive.json")
    
    # Print executive summary
    print("\n🎯 EXECUTIVE SUMMARY:")
    print(f"Total circuits: {summary['overall_stats']['total_circuits']}")
    print(f"Total files: {summary['overall_stats']['total_files']}")
    
    for circuit, files in summary['circuits'].items():
        print(f"\n🏁 {circuit.upper()}:")
        print(f"  Files: {len(files)}")
        
        # Check for telemetry data in this circuit
        telemetry_files = [f for f in files.keys() if 'telemetry' in f.lower()]
        if telemetry_files:
            print(f"  📊 Telemetry data: YES")
            for tf in telemetry_files:
                file_info = files[tf]
                print(f"     - {tf}: {file_info['rows']:,} rows, {file_info.get('unique_cars', '?')} cars")
        
        # Check for lap time data
        lap_files = [f for f in files.keys() if 'lap' in f.lower()]
        if lap_files:
            print(f"  ⏱️  Lap time data: YES")

if __name__ == "__main__":
    create_comprehensive_summary()