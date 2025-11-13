from pathlib import Path
import pandas as pd
import numpy as np
import json
from typing import Dict, List, Optional

class GRCupDataTransformer:
    def __init__(self):
        self.project_root = Path.cwd()
        self.raw_data_path = self.project_root / 'data' / 'raw'
        
    def load_and_transform_telemetry(self, circuit_name: str, sample_size: int = 100000):
        """Load telemetry data and transform from long to wide format"""
        print(f"🏁 TRANSFORMING TELEMETRY DATA: {circuit_name.upper()}")
        print("=" * 60)
        
        circuit_path = self.raw_data_path / circuit_name
        if not circuit_path.exists():
            print(f"❌ Circuit {circuit_name} not found!")
            return None
        
        telemetry_files = list(circuit_path.rglob('*telemetry*.csv'))
        if not telemetry_files:
            print(f"❌ No telemetry files found for {circuit_name}")
            return None
        
        # Try to load ALL telemetry files for this circuit to get more vehicles
        all_dfs = []
        
        for telemetry_file in telemetry_files:
            print(f"📖 Loading {sample_size} rows from {telemetry_file.name}...")
            
            try:
                # Load the data
                df = pd.read_csv(telemetry_file, nrows=sample_size)
                print(f"   ✅ Loaded {len(df)} rows")
                
                # Transform to wide format
                df_wide = self._transform_to_wide_format(df)
                if df_wide is not None:
                    all_dfs.append(df_wide)
                    
            except Exception as e:
                print(f"   ❌ Error with {telemetry_file.name}: {e}")
        
        if not all_dfs:
            print("❌ Failed to transform any telemetry files")
            return None
        
        # Combine all dataframes
        if len(all_dfs) > 1:
            combined_df = pd.concat(all_dfs, ignore_index=True)
            print(f"🔗 Combined {len(all_dfs)} files: {combined_df.shape} total rows")
        else:
            combined_df = all_dfs[0]
        
        return combined_df
    
    def _transform_to_wide_format(self, df_long: pd.DataFrame) -> pd.DataFrame:
        """Transform from long to wide format"""
        print("🔄 Transforming from long to wide format...")
        
        # Filter to only include relevant telemetry names
        relevant_telemetry = [
            'Speed', 'Gear', 'ath', 'aps', 'pbrake_f', 'pbrake_r', 
            'accx_can', 'accy_can', 'Steer', 'Steer_ang'
        ]
        
        # Get available telemetry names in this dataset
        available_telemetry = df_long['telemetry_name'].unique()
        print(f"📊 Available telemetry signals: {list(available_telemetry)}")
        
        # Filter to only relevant signals that exist
        signals_to_use = [sig for sig in relevant_telemetry if sig in available_telemetry]
        print(f"🎯 Using signals: {signals_to_use}")
        
        # Pivot the data
        df_wide = df_long.pivot_table(
            index=['timestamp', 'vehicle_id', 'lap', 'outing'],
            columns='telemetry_name',
            values='telemetry_value',
            aggfunc='first'  # Take first value if duplicates
        ).reset_index()
        
        print(f"✅ Transformed to wide format: {df_wide.shape}")
        print(f"📊 New columns: {list(df_wide.columns)}")
        
        # Basic data preparation
        df_wide = self._prepare_wide_data(df_wide)
        
        return df_wide
    
    def _prepare_wide_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Prepare the wide format data for analysis"""
        print("🔧 Preparing data for analysis...")
        
        # Convert timestamp to datetime
        if 'timestamp' in df.columns:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            df = df.sort_values(['vehicle_id', 'timestamp'])
        
        # Calculate cumulative distance for speed-distance plots
        if 'Speed' in df.columns:
            # Group by vehicle and calculate time differences
            df['time_diff'] = df.groupby('vehicle_id')['timestamp'].diff().dt.total_seconds()
            
            # Calculate distance traveled (Speed in km/h to m/s conversion)
            df['distance_delta'] = df['Speed'] * (df['time_diff'] / 3.6)  # km/h to m/s
            df['distance_delta'] = df['distance_delta'].fillna(0)
            
            # Calculate cumulative distance per vehicle
            df['cumulative_distance'] = df.groupby('vehicle_id')['distance_delta'].cumsum()
        
        # Add car number for easier identification
        if 'vehicle_id' in df.columns:
            # Create a numeric car ID for easier plotting
            unique_vehicles = df['vehicle_id'].unique()
            vehicle_to_id = {vehicle: i+1 for i, vehicle in enumerate(unique_vehicles)}
            df['CarID'] = df['vehicle_id'].map(vehicle_to_id)
            
            print(f"🚗 Found {len(unique_vehicles)} vehicles: {list(unique_vehicles)}")
            print(f"🚗 Car ID mapping: {vehicle_to_id}")
        
        print("✅ Data preparation complete")
        return df
    
    def analyze_transformed_data(self, circuit_name: str):
        """Analyze the transformed data structure"""
        df = self.load_and_transform_telemetry(circuit_name, 15000)
        
        if df is None:
            return None
        
        print(f"\n📊 TRANSFORMED DATA ANALYSIS")
        print("=" * 50)
        print(f"Shape: {df.shape}")
        print(f"Columns: {list(df.columns)}")
        
        # Basic statistics
        if 'CarID' in df.columns:
            car_count = df['CarID'].nunique()
            print(f"🚗 Unique cars: {car_count}")
            if car_count > 0:
                print(f"🚗 Car distribution:")
                car_dist = df['CarID'].value_counts().sort_index()
                for car_id, count in car_dist.items():
                    print(f"   - Car {car_id}: {count} data points")
        
        # Telemetry signals available
        telemetry_signals = [col for col in df.columns if col not in 
                           ['timestamp', 'vehicle_id', 'lap', 'outing', 'time_diff', 
                            'distance_delta', 'cumulative_distance', 'CarID']]
        
        print(f"📈 Available telemetry signals: {telemetry_signals}")
        
        # Signal statistics
        for signal in telemetry_signals:
            if signal in df.columns and pd.api.types.is_numeric_dtype(df[signal]):
                non_null = df[signal].notna().sum()
                if non_null > 0:
                    print(f"   - {signal}: {non_null} values, range: {df[signal].min():.2f} - {df[signal].max():.2f}")
        
        return df

def main():
    """Test the data transformer"""
    print("🚀 GR CUP DATA TRANSFORMER")
    print("=" * 50)
    
    transformer = GRCupDataTransformer()
    
    # Test with first available circuit
    circuits = ['barber', 'COTA', 'indianapolis', 'Sonoma']
    target_circuit = None
    
    for circuit in circuits:
        circuit_path = Path(f'data/raw/{circuit}')
        if circuit_path.exists():
            target_circuit = circuit
            break
    
    if target_circuit:
        print(f"🎯 Target circuit: {target_circuit}")
        df = transformer.analyze_transformed_data(target_circuit)
        
        if df is not None:
            print(f"\n✅ SUCCESS! Data transformation complete.")
            print(f"📊 Ready to build the actual Lap Compare Tool!")
            
            # Save sample of transformed data
            output_dir = Path('data/processed')
            output_dir.mkdir(exist_ok=True)
            
            sample_df = df.head(1000)
            sample_df.to_csv(output_dir / f'transformed_sample_{target_circuit}.csv', index=False)
            print(f"💾 Sample saved to: {output_dir / f'transformed_sample_{target_circuit}.csv'}")
        else:
            print(f"\n❌ Failed to transform data for {target_circuit}")
    else:
        print("❌ No valid circuits found!")

if __name__ == "__main__":
    main()