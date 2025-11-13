from pathlib import Path
import pandas as pd
import numpy as np
import json
from typing import Dict, List, Optional

class FixedDataProcessor:
    def __init__(self):
        self.project_root = Path.cwd()
        self.raw_data_path = self.project_root / 'data' / 'raw'
        
        # These will be updated after investigation
        self.car_id_column = None  # Will be set after we find the actual column
        self.speed_column = 'Speed'  # This seems to exist based on earlier output
        self.gear_column = 'Gear'    # This seems to exist
        
    def discover_actual_columns(self):
        """Discover the actual column names in the data"""
        print("🔍 DISCOVERING ACTUAL COLUMNS")
        print("=" * 50)
        
        # Find first telemetry file
        telemetry_files = list(self.raw_data_path.rglob('*telemetry*.csv'))
        if not telemetry_files:
            print("❌ No telemetry files found!")
            return False
        
        first_file = telemetry_files[0]
        df_sample = pd.read_csv(first_file, nrows=10)
        
        print(f"📊 Columns in {first_file.name}:")
        for col in df_sample.columns:
            print(f"  - {col} ({df_sample[col].dtype})")
        
        # Try to identify car ID column
        potential_id_cols = []
        for col in df_sample.columns:
            col_lower = col.lower()
            if any(keyword in col_lower for keyword in ['car', 'vehicle', 'id', 'driver', 'number']):
                potential_id_cols.append(col)
            elif df_sample[col].dtype in ['int64', 'object'] and df_sample[col].nunique() < 100:
                # Could be an identifier if it has limited unique values
                potential_id_cols.append(col)
        
        if potential_id_cols:
            print(f"\n🚗 Potential car ID columns: {potential_id_cols}")
            # Use the first one for now
            self.car_id_column = potential_id_cols[0]
            print(f"🎯 Using '{self.car_id_column}' as car identifier")
        else:
            print(f"⚠️  No car ID column found. Using index-based approach.")
            self.car_id_column = None
        
        return True
    
    def load_telemetry_data(self, circuit_name: str, sample_size: int = 5000):
        """Load telemetry data with correct column mapping"""
        circuit_path = self.raw_data_path / circuit_name
        
        if not circuit_path.exists():
            print(f"❌ Circuit {circuit_name} not found!")
            return None
        
        telemetry_files = list(circuit_path.rglob('*telemetry*.csv'))
        if not telemetry_files:
            print(f"❌ No telemetry files found for {circuit_name}")
            return None
        
        first_file = telemetry_files[0]
        print(f"📖 Loading {sample_size} rows from {first_file.name}...")
        
        try:
            df = pd.read_csv(first_file, nrows=sample_size)
            print(f"✅ Loaded {len(df)} rows, {len(df.columns)} columns")
            
            # If no car ID column, create one based on data patterns
            if self.car_id_column is None:
                df = self._infer_car_identification(df)
            else:
                print(f"🚗 Using '{self.car_id_column}' for car identification")
                if self.car_id_column in df.columns:
                    unique_cars = df[self.car_id_column].nunique()
                    print(f"🚗 Found {unique_cars} unique cars")
                else:
                    print(f"⚠️  Car ID column '{self.car_id_column}' not found!")
                    df = self._infer_car_identification(df)
            
            return df
            
        except Exception as e:
            print(f"❌ Error loading data: {e}")
            return None
    
    def _infer_car_identification(self, df: pd.DataFrame) -> pd.DataFrame:
        """Infer car identification when no explicit car ID column exists"""
        print("🔍 Inferring car identification from data patterns...")
        
        # Strategy 1: Look for columns with limited unique values that could be car IDs
        potential_id_cols = []
        for col in df.columns:
            if df[col].nunique() < 50 and df[col].nunique() > 1:  # Reasonable number of cars
                potential_id_cols.append((col, df[col].nunique()))
        
        if potential_id_cols:
            # Use the column with the most appropriate number of unique values
            potential_id_cols.sort(key=lambda x: abs(x[1] - 20))  # Prefer around 20 unique values
            best_col = potential_id_cols[0][0]
            print(f"🎯 Inferred car ID from column '{best_col}' with {potential_id_cols[0][1]} unique values")
            df['CarID'] = df[best_col]
            return df
        
        # Strategy 2: If no good column, use sequential grouping based on data patterns
        print("⚠️  No suitable column found. Using sequential grouping...")
        
        # Create a simple sequential ID (this is a fallback)
        df['CarID'] = 0  # Default to single car
        
        return df
    
    def create_basic_analysis(self, circuit_name: str):
        """Create basic analysis with the actual data structure"""
        print(f"\n🏁 BASIC ANALYSIS: {circuit_name.upper()}")
        print("=" * 50)
        
        df = self.load_telemetry_data(circuit_name, 3000)
        
        if df is None:
            print("❌ Could not load data for analysis")
            return
        
        # Basic analysis
        print(f"📊 Dataset shape: {df.shape}")
        print(f"📋 Available columns: {list(df.columns)}")
        
        # Check for key telemetry columns
        telemetry_cols = ['Speed', 'Gear', 'ath', 'aps', 'pbrake_f', 'pbrake_r']
        found_telemetry = [col for col in telemetry_cols if col in df.columns]
        print(f"🎯 Found telemetry columns: {found_telemetry}")
        
        # Basic statistics
        if 'Speed' in df.columns:
            print(f"🎯 Speed stats: {df['Speed'].min():.1f} - {df['Speed'].max():.1f} (mean: {df['Speed'].mean():.1f})")
        
        if 'CarID' in df.columns:
            car_count = df['CarID'].nunique()
            print(f"🚗 Unique cars: {car_count}")
            if car_count > 0:
                print(f"🚗 Car IDs: {df['CarID'].unique()}")
        
        # Create a simple visualization
        self._create_simple_plot(df, circuit_name)
        
        return df
    
    def _create_simple_plot(self, df: pd.DataFrame, circuit_name: str):
        """Create a simple plot to demonstrate the data"""
        try:
            import matplotlib.pyplot as plt
            
            # Use the first 1000 points for the plot
            plot_data = df.head(1000).copy()
            
            # Create a simple speed profile (using index as x-axis for now)
            plt.figure(figsize=(12, 6))
            
            if 'Speed' in plot_data.columns:
                plt.plot(plot_data.index, plot_data['Speed'], linewidth=1)
                plt.xlabel('Data Point Index')
                plt.ylabel('Speed (km/h)')
                plt.title(f'Speed Profile - {circuit_name}')
                plt.grid(True, alpha=0.3)
                
                # Save plot
                plot_path = Path('docs') / f'speed_profile_{circuit_name}.png'
                plot_path.parent.mkdir(exist_ok=True)
                plt.savefig(plot_path, dpi=150, bbox_inches='tight')
                plt.close()
                
                print(f"💾 Basic speed plot saved to {plot_path}")
            
        except ImportError:
            print("⚠️  matplotlib not available for plotting")
        except Exception as e:
            print(f"⚠️  Could not create plot: {e}")

def main():
    """Run the fixed data processor"""
    print("🚀 FIXED DATA PROCESSOR")
    print("=" * 50)
    
    processor = FixedDataProcessor()
    
    # First, discover the actual column structure
    if not processor.discover_actual_columns():
        return
    
    # Process the first available circuit
    circuits = ['barber', 'COTA', 'indianapolis', 'Sonoma']
    target_circuit = None
    
    for circuit in circuits:
        circuit_path = Path(f'data/raw/{circuit}')
        if circuit_path.exists():
            target_circuit = circuit
            break
    
    if target_circuit:
        print(f"\n🎯 Processing circuit: {target_circuit}")
        df = processor.create_basic_analysis(target_circuit)
        
        if df is not None:
            print(f"\n✅ SUCCESS! Data processing is working.")
            print(f"📊 Next: We can now build the lap compare tool with the correct data structure")
        else:
            print(f"\n❌ Failed to process data for {target_circuit}")
    else:
        print("❌ No valid circuits found!")

if __name__ == "__main__":
    main()