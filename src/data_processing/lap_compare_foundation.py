from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import plotly.express as px
from data_processor import GRCupDataProcessor

class LapCompareFoundation:
    def __init__(self, circuit_name: str):
        self.processor = GRCupDataProcessor()
        self.circuit_name = circuit_name
        self.circuit_data = None
        self.telemetry_df = None
        
    def load_circuit_data(self, sample_size: int = 10000):
        """Load and prepare data for the target circuit"""
        print(f"🏁 LOADING DATA FOR {self.circuit_name.upper()}")
        print("=" * 50)
        
        # Get circuit analysis
        self.circuit_data = self.processor.analyze_circuit(self.circuit_name)
        
        if not self.circuit_data:
            print(f"❌ Could not load data for {self.circuit_name}")
            return False
        
        # Load telemetry data
        telemetry_files = self.processor._find_files_by_type(
            self.processor.structure[self.circuit_name], 
            'telemetry'
        )
        
        if not telemetry_files:
            print(f"❌ No telemetry files found for {self.circuit_name}")
            return False
        
        # Use first telemetry file
        first_telemetry = telemetry_files[0]
        print(f"📖 Loading {sample_size} rows from {first_telemetry.name}...")
        
        try:
            self.telemetry_df = pd.read_csv(first_telemetry, nrows=sample_size)
            print(f"✅ Loaded {len(self.telemetry_df)} rows")
            
            # Basic data preparation
            self._prepare_telemetry_data()
            
            return True
            
        except Exception as e:
            print(f"❌ Error loading telemetry: {e}")
            return False
    
    def _prepare_telemetry_data(self):
        """Prepare telemetry data for analysis"""
        print("🔧 Preparing telemetry data...")
        
        # Sort by CarID and timestamp (if available)
        if 'CarID' in self.telemetry_df.columns:
            self.telemetry_df = self.telemetry_df.sort_values('CarID')
        
        # Calculate cumulative distance (approximate)
        if 'Speed' in self.telemetry_df.columns:
            # Assuming constant time intervals, calculate approximate distance
            self.telemetry_df['time_delta'] = 0.1  # Assume 0.1s intervals
            self.telemetry_df['distance_delta'] = self.telemetry_df['Speed'] * self.telemetry_df['time_delta'] / 3.6  # km/h to m/s
            self.telemetry_df['cumulative_distance'] = self.telemetry_df.groupby('CarID')['distance_delta'].cumsum()
        
        print("✅ Data preparation complete")
    
    def create_speed_distance_plot(self, car_id: int = None):
        """Create a basic speed-distance plot (foundation for track map)"""
        if self.telemetry_df is None:
            print("❌ No telemetry data loaded!")
            return
        
        # Select a car for demonstration
        if car_id is None:
            car_id = self.telemetry_df['CarID'].iloc[0] if 'CarID' in self.telemetry_df.columns else None
        
        if car_id is None:
            print("❌ No CarID found in data!")
            return
        
        car_data = self.telemetry_df[self.telemetry_df['CarID'] == car_id]
        
        if len(car_data) == 0:
            print(f"❌ No data found for car {car_id}")
            return
        
        print(f"📈 Creating speed-distance plot for Car {car_id}...")
        
        # Create the plot
        plt.figure(figsize=(12, 6))
        
        plt.plot(car_data['cumulative_distance'], car_data['Speed'], 
                linewidth=2, label=f'Car {car_id}')
        
        plt.xlabel('Distance (m)')
        plt.ylabel('Speed (km/h)')
        plt.title(f'Speed-Distance Profile - {self.circuit_name} - Car {car_id}')
        plt.legend()
        plt.grid(True, alpha=0.3)
        
        # Save the plot
        output_dir = Path('docs')
        output_dir.mkdir(exist_ok=True)
        plot_path = output_dir / f'speed_distance_{self.circuit_name}_car{car_id}.png'
        plt.savefig(plot_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        print(f"💾 Plot saved to {plot_path}")
        
        return plot_path
    
    def demonstrate_lap_comparison(self):
        """Demonstrate the concept of lap comparison"""
        if self.telemetry_df is None:
            print("❌ No telemetry data loaded!")
            return
        
        print(f"\n🎯 DEMONSTRATING LAP COMPARISON CONCEPT")
        print("=" * 50)
        
        # Get two different cars for comparison
        unique_cars = self.telemetry_df['CarID'].unique()
        if len(unique_cars) < 2:
            print("⚠️  Need at least 2 cars for comparison")
            return
        
        car1, car2 = unique_cars[:2]
        
        print(f"🔍 Comparing Car {car1} vs Car {car2}")
        
        # Create comparison plot
        plt.figure(figsize=(14, 8))
        
        # Plot both cars
        car1_data = self.telemetry_df[self.telemetry_df['CarID'] == car1]
        car2_data = self.telemetry_df[self.telemetry_df['CarID'] == car2]
        
        plt.plot(car1_data['cumulative_distance'], car1_data['Speed'], 
                linewidth=2, label=f'Car {car1}', color='blue')
        plt.plot(car2_data['cumulative_distance'], car2_data['Speed'], 
                linewidth=2, label=f'Car {car2}', color='red')
        
        plt.xlabel('Distance (m)')
        plt.ylabel('Speed (km/h)')
        plt.title(f'Lap Comparison - {self.circuit_name}\nCar {car1} vs Car {car2}')
        plt.legend()
        plt.grid(True, alpha=0.3)
        
        # Save comparison plot
        output_dir = Path('docs')
        plot_path = output_dir / f'lap_comparison_{self.circuit_name}.png'
        plt.savefig(plot_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        print(f"💾 Comparison plot saved to {plot_path}")
        print("🎉 Lap Compare Tool foundation is working!")

def main():
    """Run the foundation demonstration"""
    print("🚀 LAP COMPARE TOOL - FOUNDATION")
    print("=" * 50)
    
    # Use the first circuit from our data
    processor = GRCupDataProcessor()
    circuits = list(processor.structure.keys())
    
    if not circuits:
        print("❌ No circuits found!")
        return
    
    target_circuit = circuits[0]
    print(f"🎯 Using circuit: {target_circuit}")
    
    # Initialize the foundation
    foundation = LapCompareFoundation(target_circuit)
    
    # Load data
    if foundation.load_circuit_data(sample_size=5000):
        # Create basic visualizations
        foundation.create_speed_distance_plot()
        foundation.demonstrate_lap_comparison()
        
        print(f"\n✅ SUCCESS! Lap Compare Tool foundation is ready.")
        print(f"📊 Next: Implement golden lap comparison and delta calculations")
    else:
        print(f"❌ Failed to initialize foundation")

if __name__ == "__main__":
    main()