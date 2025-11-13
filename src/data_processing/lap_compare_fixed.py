from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from data_transformer import GRCupDataTransformer

class LapCompareTool:
    def __init__(self, circuit_name: str):
        self.transformer = GRCupDataTransformer()
        self.circuit_name = circuit_name
        self.df = None
        self.car_data = {}
        
    def load_data(self, sample_size: int = 20000):
        """Load and prepare data for the circuit"""
        print(f"🏁 LOADING DATA FOR {self.circuit_name.upper()}")
        print("=" * 50)
        
        self.df = self.transformer.load_and_transform_telemetry(self.circuit_name, sample_size)
        
        if self.df is None:
            print("❌ Failed to load data")
            return False
        
        # Extract data for each car
        if 'CarID' in self.df.columns:
            for car_id in self.df['CarID'].unique():
                car_df = self.df[self.df['CarID'] == car_id].copy()
                self.car_data[car_id] = car_df
                print(f"🚗 Car {car_id}: {len(car_df)} data points")
        
        return True
    
    def create_speed_distance_plot(self, car_ids: list = None):
        """Create speed-distance plot for specified cars"""
        if self.df is None or 'cumulative_distance' not in self.df.columns or 'Speed' not in self.df.columns:
            print("❌ Required data not available")
            return
        
        if car_ids is None:
            car_ids = list(self.car_data.keys())[:2]  # Use first 2 cars
        
        print(f"📈 Creating speed-distance plot for cars {car_ids}...")
        
        plt.figure(figsize=(14, 8))
        
        for car_id in car_ids:
            if car_id in self.car_data:
                car_df = self.car_data[car_id]
                plt.plot(car_df['cumulative_distance'], car_df['Speed'], 
                        linewidth=2, label=f'Car {car_id}', alpha=0.8)
        
        plt.xlabel('Distance (m)')
        plt.ylabel('Speed (km/h)')
        plt.title(f'Speed-Distance Profile - {self.circuit_name}')
        plt.legend()
        plt.grid(True, alpha=0.3)
        
        # Save plot
        output_dir = Path('docs')
        output_dir.mkdir(exist_ok=True)
        plot_path = output_dir / f'speed_distance_{self.circuit_name}.png'
        plt.savefig(plot_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        print(f"💾 Plot saved to {plot_path}")
        return plot_path
    
    def compare_cars_telemetry(self, car_ids: list = None):
        """Compare telemetry between multiple cars"""
        if self.df is None:
            print("❌ No data loaded")
            return
        
        if car_ids is None:
            car_ids = list(self.car_data.keys())[:2]  # Use first 2 cars
        
        if len(car_ids) < 2:
            print("❌ Need at least 2 cars for comparison")
            return
        
        print(f"🔍 Comparing telemetry for cars {car_ids}")
        
        # Create comparison plots for different telemetry signals
        signals_to_plot = ['Speed', 'Gear', 'aps', 'pbrake_f']  # Common telemetry signals
        
        for signal in signals_to_plot:
            if signal in self.df.columns:
                self._plot_telemetry_comparison(signal, car_ids)
    
    def _plot_telemetry_comparison(self, signal: str, car_ids: list):
        """Plot comparison for a specific telemetry signal"""
        plt.figure(figsize=(14, 6))
        
        for car_id in car_ids:
            if car_id in self.car_data:
                car_df = self.car_data[car_id]
                if 'cumulative_distance' in car_df.columns and signal in car_df.columns:
                    # Remove NaN values for plotting
                    plot_data = car_df[['cumulative_distance', signal]].dropna()
                    if len(plot_data) > 0:
                        plt.plot(plot_data['cumulative_distance'], plot_data[signal], 
                                linewidth=2, label=f'Car {car_id}', alpha=0.8)
        
        plt.xlabel('Distance (m)')
        plt.ylabel(signal)
        plt.title(f'{signal} Comparison - {self.circuit_name}')
        plt.legend()
        plt.grid(True, alpha=0.3)
        
        # Save plot
        output_dir = Path('docs')
        plot_path = output_dir / f'{signal}_comparison_{self.circuit_name}.png'
        plt.savefig(plot_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        print(f"💾 {signal} comparison saved to {plot_path}")
    
    def find_fastest_lap(self):
        """Find the fastest lap in the data (golden lap)"""
        if self.df is None or 'lap' not in self.df.columns or 'Speed' not in self.df.columns:
            print("❌ Required data not available for lap analysis")
            return None
        
        print(f"\n🏆 FINDING FASTEST LAP")
        print("=" * 40)
        
        # For now, we'll use a simple approach - find the car with highest average speed
        # In a real implementation, we'd calculate actual lap times
        
        car_performance = {}
        
        for car_id, car_df in self.car_data.items():
            avg_speed = car_df['Speed'].mean()
            max_speed = car_df['Speed'].max()
            car_performance[car_id] = {
                'avg_speed': avg_speed,
                'max_speed': max_speed,
                'data_points': len(car_df)
            }
            print(f"🚗 Car {car_id}: Avg Speed = {avg_speed:.1f} km/h, Max = {max_speed:.1f} km/h")
        
        # Find car with highest average speed (simplified golden lap)
        if car_performance:
            fastest_car = max(car_performance.items(), key=lambda x: x[1]['avg_speed'])
            print(f"🏅 Fastest car: Car {fastest_car[0]} with average speed {fastest_car[1]['avg_speed']:.1f} km/h")
            return fastest_car[0]
        
        return None

def main():
    """Run the fixed lap compare tool"""
    print("🚀 LAP COMPARE TOOL - FIXED")
    print("=" * 50)
    
    # Use first available circuit
    circuits = ['barber', 'COTA', 'indianapolis', 'Sonoma']
    target_circuit = None
    
    for circuit in circuits:
        circuit_path = Path(f'data/raw/{circuit}')
        if circuit_path.exists():
            target_circuit = circuit
            break
    
    if not target_circuit:
        print("❌ No valid circuits found!")
        return
    
    print(f"🎯 Target circuit: {target_circuit}")
    
    # Initialize the tool
    lap_tool = LapCompareTool(target_circuit)
    
    # Load data
    if lap_tool.load_data(sample_size=25000):
        print(f"\n✅ Data loaded successfully!")
        
        # Create visualizations
        lap_tool.create_speed_distance_plot()
        lap_tool.compare_cars_telemetry()
        
        # Find fastest lap
        fastest_car = lap_tool.find_fastest_lap()
        
        print(f"\n🎉 LAP COMPARE TOOL IS WORKING!")
        print(f"📊 Next: Implement delta calculations and golden lap comparison")
    else:
        print(f"\n❌ Failed to initialize lap compare tool")

if __name__ == "__main__":
    main()