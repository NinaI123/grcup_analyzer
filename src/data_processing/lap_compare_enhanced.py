from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from data_transformer import GRCupDataTransformer

class EnhancedLapCompareTool:
    def __init__(self, circuit_name: str):
        self.transformer = GRCupDataTransformer()
        self.circuit_name = circuit_name
        self.df = None
        self.car_data = {}
        
    def load_multiple_cars_data(self, sample_size: int = 200000):
        """Load enough data to get multiple cars"""
        print(f"🏁 LOADING MULTI-CAR DATA FOR {self.circuit_name.upper()}")
        print("=" * 60)
        
        # Try with much larger sample to get multiple cars and laps
        self.df = self.transformer.load_and_transform_telemetry(self.circuit_name, sample_size)
        
        if self.df is None:
            print("❌ Failed to load data")
            return False
        
        # Check if we have multiple cars
        if 'CarID' in self.df.columns:
            car_count = self.df['CarID'].nunique()
            print(f"🚗 Found {car_count} cars in the data")
            
            # Extract data for each car
            for car_id in self.df['CarID'].unique():
                car_df = self.df[self.df['CarID'] == car_id].copy()
                self.car_data[car_id] = car_df
                
                # Also check laps for this car
                if 'lap' in car_df.columns:
                    lap_count = car_df['lap'].nunique()
                    print(f"   - Car {car_id}: {len(car_df)} data points, {lap_count} laps")
                else:
                    print(f"   - Car {car_id}: {len(car_df)} data points")
        
        # If we still have only one car, try loading even more data
        if len(self.car_data) <= 1:
            print("⚠️  Only one car found. Loading larger sample...")
            # Try loading the other telemetry file for this circuit
            return self._load_additional_telemetry_files(sample_size)
        
        return True

    def _load_additional_telemetry_files(self, sample_size: int):
        """Try loading additional telemetry files for the same circuit"""
        circuit_path = Path(f'data/raw/{self.circuit_name}')
        telemetry_files = list(circuit_path.rglob('*telemetry*.csv'))
        
        if len(telemetry_files) > 1:
            print(f"🔍 Found {len(telemetry_files)} telemetry files, loading all...")
            
            all_dfs = [self.df]  # Start with current dataframe
            
            for telemetry_file in telemetry_files[1:]:  # Skip first file (already loaded)
                try:
                    print(f"📖 Loading additional file: {telemetry_file.name}")
                    df_additional = self.transformer.load_and_transform_telemetry(
                        self.circuit_name, sample_size
                    )
                    if df_additional is not None:
                        all_dfs.append(df_additional)
                except Exception as e:
                    print(f"❌ Error loading {telemetry_file.name}: {e}")
            
            if len(all_dfs) > 1:
                # Combine all dataframes
                self.df = pd.concat(all_dfs, ignore_index=True)
                print(f"🔗 Combined {len(all_dfs)} files: {self.df.shape} total rows")
                
                # Re-extract car data
                self.car_data = {}
                if 'CarID' in self.df.columns:
                    for car_id in self.df['CarID'].unique():
                        car_df = self.df[self.df['CarID'] == car_id].copy()
                        self.car_data[car_id] = car_df
                        print(f"🚗 Car {car_id}: {len(car_df)} data points")
    
        return len(self.car_data) > 1

    def _analyze_single_car_multiple_laps(self):
        """Analyze multiple laps from a single car"""
        if self.df is None or 'lap' not in self.df.columns:
            print("❌ Cannot analyze laps - no lap data available")
            return False
        
        # Group by lap and analyze
        lap_numbers = self.df['lap'].unique()
        print(f"📊 Found {len(lap_numbers)} laps: {sorted(lap_numbers)}")
        
        # Create lap-based analysis instead of car-based
        self.lap_data = {}
        for lap_num in lap_numbers:
            lap_df = self.df[self.df['lap'] == lap_num].copy()
            if len(lap_df) > 10:  # Only include laps with reasonable data
                self.lap_data[lap_num] = lap_df
                print(f"   - Lap {lap_num}: {len(lap_df)} data points")
        
        return len(self.lap_data) > 1

    def create_enhanced_plots(self):
        """Create enhanced visualizations based on available data"""
        if hasattr(self, 'lap_data') and len(self.lap_data) > 1:
            # We have multiple laps from one car
            self._create_lap_comparison_plots()
        elif len(self.car_data) > 1:
            # We have multiple cars
            self._create_car_comparison_plots()
        else:
            print("❌ Not enough data for comparison plots")
            return
        
        # Create telemetry overview
        self._create_telemetry_overview()

    def _create_lap_comparison_plots(self):
        """Create comparison plots for multiple laps"""
        print(f"\n📈 CREATING LAP COMPARISON PLOTS")
        print("=" * 50)
        
        # Use the first few laps for comparison
        laps_to_compare = list(self.lap_data.keys())[:3]
        print(f"🔍 Comparing laps: {laps_to_compare}")
        
        # Speed comparison
        self._plot_lap_comparison('speed', laps_to_compare, 'Speed (km/h)')
        
        # Throttle comparison
        if 'aps' in self.df.columns:
            self._plot_lap_comparison('aps', laps_to_compare, 'Throttle Position (%)')
        
        # Brake comparison
        if 'pbrake_f' in self.df.columns:
            self._plot_lap_comparison('pbrake_f', laps_to_compare, 'Front Brake Pressure')

    def _plot_lap_comparison(self, signal: str, laps: list, ylabel: str):
        """Plot comparison for a specific signal across laps"""
        plt.figure(figsize=(14, 8))
        
        for lap_num in laps:
            if lap_num in self.lap_data:
                lap_df = self.lap_data[lap_num]
                if 'cumulative_distance' in lap_df.columns and signal in lap_df.columns:
                    # Remove NaN values and sort by distance
                    plot_data = lap_df[['cumulative_distance', signal]].dropna().sort_values('cumulative_distance')
                    if len(plot_data) > 10:
                        plt.plot(plot_data['cumulative_distance'], plot_data[signal], 
                                linewidth=2, label=f'Lap {lap_num}', alpha=0.8)
        
        plt.xlabel('Distance (m)')
        plt.ylabel(ylabel)
        plt.title(f'{signal.upper()} Comparison - {self.circuit_name} - Different Laps')
        plt.legend()
        plt.grid(True, alpha=0.3)
        
        # Save plot
        output_dir = Path('docs')
        output_dir.mkdir(exist_ok=True)
        plot_path = output_dir / f'{signal}_lap_comparison_{self.circuit_name}.png'
        plt.savefig(plot_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        print(f"💾 {signal} lap comparison saved to {plot_path}")

    def _create_car_comparison_plots(self):
        """Create comparison plots for multiple cars"""
        print(f"\n📈 CREATING CAR COMPARISON PLOTS")
        print("=" * 50)
        
        cars_to_compare = list(self.car_data.keys())[:3]
        print(f"🔍 Comparing cars: {cars_to_compare}")
        
        # Speed comparison
        self._plot_car_comparison('speed', cars_to_compare, 'Speed (km/h)')
        
        # Throttle comparison
        if 'aps' in self.df.columns:
            self._plot_car_comparison('aps', cars_to_compare, 'Throttle Position (%)')

    def _plot_car_comparison(self, signal: str, cars: list, ylabel: str):
        """Plot comparison for a specific signal across cars"""
        plt.figure(figsize=(14, 8))
        
        for car_id in cars:
            if car_id in self.car_data:
                car_df = self.car_data[car_id]
                if 'cumulative_distance' in car_df.columns and signal in car_df.columns:
                    # Remove NaN values and sort by distance
                    plot_data = car_df[['cumulative_distance', signal]].dropna().sort_values('cumulative_distance')
                    if len(plot_data) > 10:
                        plt.plot(plot_data['cumulative_distance'], plot_data[signal], 
                                linewidth=2, label=f'Car {car_id}', alpha=0.8)
        
        plt.xlabel('Distance (m)')
        plt.ylabel(ylabel)
        plt.title(f'{signal.upper()} Comparison - {self.circuit_name} - Different Cars')
        plt.legend()
        plt.grid(True, alpha=0.3)
        
        # Save plot
        output_dir = Path('docs')
        plot_path = output_dir / f'{signal}_car_comparison_{self.circuit_name}.png'
        plt.savefig(plot_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        print(f"💾 {signal} car comparison saved to {plot_path}")

    def _create_telemetry_overview(self):
        """Create an overview of all available telemetry signals"""
        print(f"\n📊 TELEMETRY SIGNALS OVERVIEW")
        print("=" * 50)
        
        # Get all telemetry signals (exclude metadata columns)
        metadata_cols = ['timestamp', 'vehicle_id', 'lap', 'outing', 'time_diff', 
                        'distance_delta', 'cumulative_distance', 'CarID']
        telemetry_signals = [col for col in self.df.columns if col not in metadata_cols]
        
        print(f"Available telemetry signals: {telemetry_signals}")
        
        # Create a summary plot of key signals
        key_signals = ['speed', 'aps', 'pbrake_f', 'gear']
        available_key_signals = [sig for sig in key_signals if sig in self.df.columns]
        
        if available_key_signals:
            fig, axes = plt.subplots(len(available_key_signals), 1, figsize=(14, 4*len(available_key_signals)))
            
            if len(available_key_signals) == 1:
                axes = [axes]
            
            for i, signal in enumerate(available_key_signals):
                # Use first car/lap for demonstration
                if hasattr(self, 'lap_data') and self.lap_data:
                    first_lap = list(self.lap_data.values())[0]
                    x_data = first_lap['cumulative_distance']
                    y_data = first_lap[signal]
                elif self.car_data:
                    first_car = list(self.car_data.values())[0]
                    x_data = first_car['cumulative_distance']
                    y_data = first_car[signal]
                else:
                    continue
                
                # Remove NaN values
                valid_data = pd.DataFrame({'x': x_data, 'y': y_data}).dropna()
                
                if len(valid_data) > 10:
                    axes[i].plot(valid_data['x'], valid_data['y'], linewidth=1)
                    axes[i].set_ylabel(signal.upper())
                    axes[i].grid(True, alpha=0.3)
            
            axes[-1].set_xlabel('Distance (m)')
            plt.suptitle(f'Telemetry Overview - {self.circuit_name}', fontsize=16)
            plt.tight_layout()
            
            # Save overview plot
            output_dir = Path('docs')
            plot_path = output_dir / f'telemetry_overview_{self.circuit_name}.png'
            plt.savefig(plot_path, dpi=150, bbox_inches='tight')
            plt.close()
            
            print(f"💾 Telemetry overview saved to {plot_path}")

    def analyze_performance(self):
        """Analyze performance metrics"""
        print(f"\n📈 PERFORMANCE ANALYSIS")
        print("=" * 50)
        
        if hasattr(self, 'lap_data') and self.lap_data:
            # Analyze lap performance
            print("📊 Lap Performance Analysis:")
            lap_performance = {}
            
            for lap_num, lap_df in self.lap_data.items():
                if 'speed' in lap_df.columns:
                    avg_speed = lap_df['speed'].mean()
                    max_speed = lap_df['speed'].max()
                    lap_performance[lap_num] = {
                        'avg_speed': avg_speed,
                        'max_speed': max_speed,
                        'data_points': len(lap_df)
                    }
                    print(f"   - Lap {lap_num}: Avg Speed = {avg_speed:.1f} km/h, Max = {max_speed:.1f} km/h")
            
            # Find fastest lap
            if lap_performance:
                fastest_lap = max(lap_performance.items(), key=lambda x: x[1]['avg_speed'])
                print(f"🏅 Fastest lap: Lap {fastest_lap[0]} with average speed {fastest_lap[1]['avg_speed']:.1f} km/h")
        
        elif self.car_data:
            # Analyze car performance
            print("📊 Car Performance Analysis:")
            car_performance = {}
            
            for car_id, car_df in self.car_data.items():
                if 'speed' in car_df.columns:
                    avg_speed = car_df['speed'].mean()
                    max_speed = car_df['speed'].max()
                    car_performance[car_id] = {
                        'avg_speed': avg_speed,
                        'max_speed': max_speed,
                        'data_points': len(car_df)
                    }
                    print(f"   - Car {car_id}: Avg Speed = {avg_speed:.1f} km/h, Max = {max_speed:.1f} km/h")
            
            # Find fastest car
            if car_performance:
                fastest_car = max(car_performance.items(), key=lambda x: x[1]['avg_speed'])
                print(f"🏅 Fastest car: Car {fastest_car[0]} with average speed {fastest_car[1]['avg_speed']:.1f} km/h")

def find_best_circuit():
    """Find the circuit with the best data for analysis"""
    print("🔍 FINDING BEST CIRCUIT FOR ANALYSIS")
    print("=" * 50)
    
    circuits = ['barber', 'COTA', 'indianapolis', 'Sonoma', 'road-america', 'sebring', 'virginia-international-raceway']
    circuit_scores = {}
    
    for circuit in circuits:
        circuit_path = Path(f'data/raw/{circuit}')
        if not circuit_path.exists():
            continue
            
        print(f"🔍 Checking {circuit}...")
        
        # Check for telemetry files
        telemetry_files = list(circuit_path.rglob('*telemetry*.csv'))
        if not telemetry_files:
            print(f"   ❌ No telemetry files")
            continue
            
        # Give base score for having telemetry files
        score = len(telemetry_files) * 10
        print(f"   ✅ {len(telemetry_files)} telemetry files")
        
        # Try to load a small sample to check data quality
        try:
            transformer = GRCupDataTransformer()
            df_sample = transformer.load_and_transform_telemetry(circuit, sample_size=10000)
            
            if df_sample is not None:
                # Score based on data quality
                if 'CarID' in df_sample.columns:
                    car_count = df_sample['CarID'].nunique()
                    score += car_count * 20
                    print(f"   🚗 {car_count} cars")
                
                if 'lap' in df_sample.columns:
                    lap_count = df_sample['lap'].nunique()
                    score += lap_count * 10
                    print(f"   ⏱️  {lap_count} laps")
                
                if 'speed' in df_sample.columns:
                    score += 5
                    print(f"   📊 Speed data available")
            
            circuit_scores[circuit] = score
            print(f"   📈 Total score: {score}")
            
        except Exception as e:
            print(f"   ❌ Error: {e}")
            circuit_scores[circuit] = 0
    
    if circuit_scores:
        # Find the best circuit
        best_circuit, best_score = max(circuit_scores.items(), key=lambda x: x[1])
        print(f"\n🎯 BEST CIRCUIT: {best_circuit} (score: {best_score})")
        return best_circuit
    
    print("❌ No suitable circuits found!")
    return None

def main():
    """Run the enhanced lap compare tool"""
    print("🚀 ENHANCED LAP COMPARE TOOL")
    print("=" * 60)
    print("🎯 This tool will automatically find the best circuit for analysis")
    print("=" * 60)
    
    # Find the best circuit
    best_circuit = find_best_circuit()
    
    if not best_circuit:
        print("❌ No circuits with good data found! Trying fallback...")
        # Manual fallback
        circuits = ['barber', 'indianapolis', 'COTA', 'Sonoma']
        for circuit in circuits:
            circuit_path = Path(f'data/raw/{circuit}')
            if circuit_path.exists():
                telemetry_files = list(circuit_path.rglob('*telemetry*.csv'))
                if telemetry_files:
                    best_circuit = circuit
                    print(f"🎯 Using fallback circuit: {best_circuit}")
                    break
        
        if not best_circuit:
            print("❌ No circuits with telemetry data found!")
            return
    
    print(f"\n🎯 SELECTED CIRCUIT: {best_circuit.upper()}")
    print("=" * 50)
    
    # Initialize the enhanced tool
    lap_tool = EnhancedLapCompareTool(best_circuit)
    
    # Load data with larger sample
    print(f"📥 Loading data from {best_circuit}...")
    if lap_tool.load_multiple_cars_data(sample_size=150000):
        print(f"\n✅ DATA LOADED SUCCESSFULLY!")
        
        # Check what we have
        car_count = len(lap_tool.car_data)
        lap_count = len(getattr(lap_tool, 'lap_data', {}))
        
        print(f"📊 Analysis ready:")
        print(f"   🚗 Cars: {car_count}")
        print(f"   ⏱️  Laps: {lap_count}")
        
        # Create enhanced visualizations
        print(f"\n📈 GENERATING VISUALIZATIONS...")
        lap_tool.create_enhanced_plots()
        
        # Analyze performance
        print(f"\n📊 ANALYZING PERFORMANCE...")
        lap_tool.analyze_performance()
        
        print(f"\n🎉 ENHANCED LAP COMPARE TOOL COMPLETED SUCCESSFULLY!")
        print(f"🏁 Circuit: {best_circuit}")
        print(f"📈 Generated comparison plots in docs/ folder")
        
    else:
        print(f"\n❌ Failed to load sufficient data from {best_circuit}")
        print("💡 Try running with a different circuit or check the data files")

if __name__ == "__main__":
    main()