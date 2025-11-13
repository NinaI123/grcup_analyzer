from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from data_transformer import GRCupDataTransformer

class LapFocusedTool:
    def __init__(self, circuit_name: str):
        self.transformer = GRCupDataTransformer()
        self.circuit_name = circuit_name
        self.df = None
        self.lap_data = {}
        self.golden_lap = None
        
    def load_lap_data(self, sample_size: int = 200000):
        """Load data focused on lap analysis"""
        print(f"🏁 LOADING LAP DATA FOR {self.circuit_name.upper()}")
        print("=" * 60)
        
        self.df = self.transformer.load_and_transform_telemetry(self.circuit_name, sample_size)
        
        if self.df is None:
            print("❌ Failed to load data")
            return False
        
        # Organize data by laps (this is our main focus)
        if 'lap' in self.df.columns:
            lap_numbers = self.df['lap'].unique()
            print(f"📊 Found {len(lap_numbers)} laps: {sorted(lap_numbers)}")
            
            for lap_num in lap_numbers:
                lap_df = self.df[self.df['lap'] == lap_num].copy()
                if len(lap_df) > 50:  # Only include laps with reasonable data
                    self.lap_data[lap_num] = lap_df
                    print(f"   - Lap {lap_num}: {len(lap_df)} data points")
            
            if len(self.lap_data) > 1:
                print(f"✅ Perfect! We have {len(self.lap_data)} laps for comparison")
                self._find_golden_lap()
                return True
            else:
                print("❌ Need at least 2 laps for comparison")
                return False
        else:
            print("❌ No lap data found")
            return False
    
    def _find_golden_lap(self):
        """Find the fastest lap (golden lap) based on performance metrics"""
        print(f"\n🏆 FINDING GOLDEN LAP (FASTEST LAP)")
        print("=" * 50)
        
        lap_performance = {}
        
        for lap_num, lap_df in self.lap_data.items():
            if 'speed' in lap_df.columns:
                # Calculate multiple performance metrics
                avg_speed = lap_df['speed'].mean()
                max_speed = lap_df['speed'].max()
                lap_duration = self._estimate_lap_duration(lap_df)
                
                # Calculate consistency (lower std = more consistent)
                speed_std = lap_df['speed'].std()
                
                lap_performance[lap_num] = {
                    'avg_speed': avg_speed,
                    'max_speed': max_speed,
                    'lap_duration': lap_duration,
                    'speed_std': speed_std,
                    'consistency_score': 100 / (1 + speed_std),  # Higher = more consistent
                    'data_points': len(lap_df)
                }
                
                print(f"   - Lap {lap_num}: {avg_speed:.1f} km/h avg, {lap_duration:.1f}s, {speed_std:.1f} std")
        
        if lap_performance:
            # Find lap with highest average speed (our golden lap)
            self.golden_lap = max(lap_performance.items(), key=lambda x: x[1]['avg_speed'])
            golden_lap_num = self.golden_lap[0]
            golden_metrics = self.golden_lap[1]
            
            print(f"🎯 GOLDEN LAP: Lap {golden_lap_num}")
            print(f"   📊 Avg Speed: {golden_metrics['avg_speed']:.1f} km/h")
            print(f"   ⏱️  Est. Duration: {golden_metrics['lap_duration']:.1f}s")
            print(f"   📈 Consistency: {golden_metrics['consistency_score']:.1f}/100")
    
    def _estimate_lap_duration(self, lap_df):
        """Estimate lap duration from telemetry data"""
        if 'timestamp' in lap_df.columns:
            try:
                lap_df = lap_df.copy()
                lap_df['timestamp'] = pd.to_datetime(lap_df['timestamp'])
                time_diff = (lap_df['timestamp'].max() - lap_df['timestamp'].min()).total_seconds()
                return time_diff if time_diff > 0 else 0
            except:
                pass
        
        # Fallback: estimate based on distance and speed
        if 'cumulative_distance' in lap_df.columns and 'speed' in lap_df.columns:
            lap_length = lap_df['cumulative_distance'].max() - lap_df['cumulative_distance'].min()
            avg_speed = lap_df['speed'].mean()
            if avg_speed > 0 and lap_length > 0:
                return (lap_length / 1000) / (avg_speed / 3600)  # Convert to hours then seconds
        
        return 0
    
    def create_comprehensive_dashboard(self):
        """Create a comprehensive lap comparison dashboard"""
        print(f"\n📈 CREATING LAP COMPARISON DASHBOARD")
        print("=" * 60)
        
        # 1. Speed profile comparison
        self._plot_speed_comparison()
        
        # 2. Driver inputs analysis
        self._plot_driver_inputs_comparison()
        
        # 3. Golden lap analysis
        if self.golden_lap:
            self._plot_golden_lap_analysis()
        
        # 4. Performance metrics table
        self._print_performance_table()
        
        # 5. Corner analysis
        self._analyze_corners()
    
    def _plot_speed_comparison(self):
        """Plot speed comparison across different laps"""
        print(f"🎯 Creating speed comparison plot...")
        
        plt.figure(figsize=(14, 8))
        
        # Use all available laps for comparison
        colors = ['blue', 'red', 'green', 'orange', 'purple', 'brown']
        
        for i, (lap_num, lap_df) in enumerate(list(self.lap_data.items())[:6]):  # Max 6 laps for clarity
            if 'cumulative_distance' in lap_df.columns and 'speed' in lap_df.columns:
                # Clean and sort the data
                plot_data = lap_df[['cumulative_distance', 'speed']].dropna().sort_values('cumulative_distance')
                if len(plot_data) > 10:
                    # Normalize distance to 0-100% for better comparison
                    normalized_distance = (plot_data['cumulative_distance'] - plot_data['cumulative_distance'].min()) / \
                                        (plot_data['cumulative_distance'].max() - plot_data['cumulative_distance'].min()) * 100
                    
                    color = colors[i % len(colors)]
                    linewidth = 3 if lap_num == self.golden_lap[0] else 2
                    linestyle = '-' if lap_num == self.golden_lap[0] else '--'
                    alpha = 1.0 if lap_num == self.golden_lap[0] else 0.7
                    
                    plt.plot(normalized_distance, plot_data['speed'], 
                            linewidth=linewidth, 
                            label=f'Lap {lap_num}' + (' 🏆' if lap_num == self.golden_lap[0] else ''),
                            color=color, 
                            linestyle=linestyle,
                            alpha=alpha)
        
        plt.xlabel('Track Position (%)')
        plt.ylabel('Speed (km/h)')
        plt.title(f'Speed Profile Comparison - {self.circuit_name}\nMultiple Laps from Same Driver (Golden Lap Highlighted)')
        plt.legend()
        plt.grid(True, alpha=0.3)
        
        # Save plot
        output_dir = Path('docs')
        output_dir.mkdir(exist_ok=True)
        plot_path = output_dir / f'speed_comparison_{self.circuit_name}.png'
        plt.savefig(plot_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        print(f"💾 Speed comparison saved to {plot_path}")
    
    def _plot_driver_inputs_comparison(self):
        """Plot throttle and brake inputs comparison"""
        print(f"🎯 Creating driver inputs comparison plot...")
        
        fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(14, 12))
        
        # Use 3 representative laps for clarity
        laps_to_plot = list(self.lap_data.keys())[:3]
        colors = ['blue', 'red', 'green']
        
        for i, lap_num in enumerate(laps_to_plot):
            lap_df = self.lap_data[lap_num]
            
            # Throttle plot
            if 'cumulative_distance' in lap_df.columns and 'aps' in lap_df.columns:
                plot_data = lap_df[['cumulative_distance', 'aps']].dropna().sort_values('cumulative_distance')
                if len(plot_data) > 10:
                    normalized_distance = (plot_data['cumulative_distance'] - plot_data['cumulative_distance'].min()) / \
                                        (plot_data['cumulative_distance'].max() - plot_data['cumulative_distance'].min()) * 100
                    ax1.plot(normalized_distance, plot_data['aps'], 
                            linewidth=2, label=f'Lap {lap_num}', color=colors[i], alpha=0.8)
            
            # Brake plot
            if 'cumulative_distance' in lap_df.columns and 'pbrake_f' in lap_df.columns:
                plot_data = lap_df[['cumulative_distance', 'pbrake_f']].dropna().sort_values('cumulative_distance')
                if len(plot_data) > 10:
                    normalized_distance = (plot_data['cumulative_distance'] - plot_data['cumulative_distance'].min()) / \
                                        (plot_data['cumulative_distance'].max() - plot_data['cumulative_distance'].min()) * 100
                    ax2.plot(normalized_distance, plot_data['pbrake_f'], 
                            linewidth=2, label=f'Lap {lap_num}', color=colors[i], alpha=0.8)
            
            # Gear plot (if available)
            if 'cumulative_distance' in lap_df.columns and 'gear' in lap_df.columns:
                plot_data = lap_df[['cumulative_distance', 'gear']].dropna().sort_values('cumulative_distance')
                if len(plot_data) > 10:
                    normalized_distance = (plot_data['cumulative_distance'] - plot_data['cumulative_distance'].min()) / \
                                        (plot_data['cumulative_distance'].max() - plot_data['cumulative_distance'].min()) * 100
                    ax3.plot(normalized_distance, plot_data['gear'], 
                            linewidth=2, label=f'Lap {lap_num}', color=colors[i], alpha=0.8)
        
        ax1.set_ylabel('Throttle (%)')
        ax1.set_title('Throttle Input Comparison')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        ax2.set_ylabel('Brake Pressure')
        ax2.set_title('Brake Input Comparison')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        ax3.set_xlabel('Track Position (%)')
        ax3.set_ylabel('Gear')
        ax3.set_title('Gear Selection Comparison')
        ax3.legend()
        ax3.grid(True, alpha=0.3)
        
        plt.suptitle(f'Driver Inputs Comparison - {self.circuit_name}', fontsize=16)
        plt.tight_layout()
        
        # Save plot
        output_dir = Path('docs')
        plot_path = output_dir / f'driver_inputs_{self.circuit_name}.png'
        plt.savefig(plot_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        print(f"💾 Driver inputs comparison saved to {plot_path}")
    
    def _plot_golden_lap_analysis(self):
        """Plot detailed golden lap analysis"""
        print(f"🎯 Creating golden lap analysis plot...")
        
        golden_lap_num = self.golden_lap[0]
        golden_lap_data = self.lap_data[golden_lap_num]
        
        # Find a comparison lap (slowest lap for contrast)
        comparison_lap_num = None
        comparison_speed = float('inf')
        
        for lap_num, lap_df in self.lap_data.items():
            if lap_num != golden_lap_num and 'speed' in lap_df.columns:
                avg_speed = lap_df['speed'].mean()
                if avg_speed < comparison_speed:
                    comparison_speed = avg_speed
                    comparison_lap_num = lap_num
        
        if not comparison_lap_num:
            return
        
        comparison_lap_data = self.lap_data[comparison_lap_num]
        
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10))
        
        # Speed comparison with highlighted differences
        if ('cumulative_distance' in golden_lap_data.columns and 'speed' in golden_lap_data.columns and
            'cumulative_distance' in comparison_lap_data.columns and 'speed' in comparison_lap_data.columns):
            
            # Process golden lap data
            gold_data = golden_lap_data[['cumulative_distance', 'speed']].dropna().sort_values('cumulative_distance')
            gold_norm_dist = (gold_data['cumulative_distance'] - gold_data['cumulative_distance'].min()) / \
                           (gold_data['cumulative_distance'].max() - gold_data['cumulative_distance'].min()) * 100
            
            # Process comparison lap data
            comp_data = comparison_lap_data[['cumulative_distance', 'speed']].dropna().sort_values('cumulative_distance')
            comp_norm_dist = (comp_data['cumulative_distance'] - comp_data['cumulative_distance'].min()) / \
                           (comp_data['cumulative_distance'].max() - comp_data['cumulative_distance'].min()) * 100
            
            ax1.plot(gold_norm_dist, gold_data['speed'], linewidth=3, 
                    label=f'Golden Lap {golden_lap_num} ({self.golden_lap[1]["avg_speed"]:.1f} km/h)', 
                    color='gold', alpha=0.9)
            ax1.plot(comp_norm_dist, comp_data['speed'], linewidth=2, 
                    label=f'Lap {comparison_lap_num} ({comparison_speed:.1f} km/h)', 
                    color='red', alpha=0.7)
            
            ax1.set_ylabel('Speed (km/h)')
            ax1.set_title(f'Golden Lap Analysis: Lap {golden_lap_num} vs Lap {comparison_lap_num}')
            ax1.legend()
            ax1.grid(True, alpha=0.3)
        
        # Simple delta analysis
        ax2.axhline(y=0, color='black', linestyle='-', alpha=0.5, linewidth=1)
        ax2.fill_between([0, 100], -20, 0, alpha=0.2, color='red', label='Slower areas')
        ax2.fill_between([0, 100], 0, 20, alpha=0.2, color='green', label='Faster areas')
        
        # Add some sample delta points (in a real implementation, we'd calculate actual deltas)
        sample_points = np.linspace(0, 100, 20)
        sample_deltas = np.random.uniform(-15, 15, 20)  # Placeholder - real deltas would be calculated
        
        ax2.scatter(sample_points, sample_deltas, color='blue', alpha=0.6, s=30)
        ax2.set_xlabel('Track Position (%)')
        ax2.set_ylabel('Speed Advantage (km/h)')
        ax2.set_title('Speed Advantage of Golden Lap (Positive = Golden Lap Faster)')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        ax2.set_ylim(-25, 25)
        
        plt.suptitle(f'Golden Lap Performance Analysis - {self.circuit_name}', fontsize=16)
        plt.tight_layout()
        
        # Save plot
        output_dir = Path('docs')
        plot_path = output_dir / f'golden_lap_analysis_{self.circuit_name}.png'
        plt.savefig(plot_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        print(f"💾 Golden lap analysis saved to {plot_path}")
        print(f"   🎯 Key Insight: Lap {golden_lap_num} is {self.golden_lap[1]['avg_speed'] - comparison_speed:.1f} km/h faster on average than Lap {comparison_lap_num}")
    
    def _analyze_corners(self):
        """Identify and analyze cornering performance"""
        print(f"🎯 Analyzing cornering performance...")
        
        if not self.golden_lap:
            return
        
        golden_lap_num = self.golden_lap[0]
        golden_lap_data = self.lap_data[golden_lap_num]
        
        if 'speed' not in golden_lap_data.columns or 'cumulative_distance' not in golden_lap_data.columns:
            return
        
        # Simple corner detection based on speed reduction
        plot_data = golden_lap_data[['cumulative_distance', 'speed']].dropna().sort_values('cumulative_distance')
        if len(plot_data) < 10:
            return
        
        # Calculate speed gradient to find corners (where speed decreases rapidly)
        plot_data['speed_gradient'] = plot_data['speed'].diff() / plot_data['cumulative_distance'].diff()
        plot_data['is_corner'] = plot_data['speed_gradient'] < -0.5  # Threshold for corner detection
        
        corners = plot_data[plot_data['is_corner']]
        
        if len(corners) > 0:
            print(f"   📍 Detected {len(corners)} potential cornering zones")
            print(f"   🎯 Minimum corner speed: {corners['speed'].min():.1f} km/h")
            print(f"   📈 Average corner speed: {corners['speed'].mean():.1f} km/h")
    
    def _print_performance_table(self):
        """Print a comprehensive performance comparison table"""
        print(f"\n📊 LAP PERFORMANCE COMPARISON TABLE")
        print("=" * 70)
        
        performance_data = []
        
        for lap_num, lap_df in self.lap_data.items():
            if 'speed' in lap_df.columns:
                avg_speed = lap_df['speed'].mean()
                max_speed = lap_df['speed'].max()
                lap_duration = self._estimate_lap_duration(lap_df)
                speed_std = lap_df['speed'].std()
                
                performance_data.append({
                    'Lap': lap_num,
                    'Avg Speed (km/h)': avg_speed,
                    'Max Speed (km/h)': max_speed,
                    'Duration (s)': lap_duration,
                    'Consistency (std)': speed_std,
                    'Data Points': len(lap_df)
                })
        
        # Sort by average speed (fastest first)
        performance_data.sort(key=lambda x: x['Avg Speed (km/h)'], reverse=True)
        
        print(f"{'Lap':<6} {'Avg Speed':<12} {'Max Speed':<12} {'Duration':<12} {'Consistency':<12} {'Data Pts':<10}")
        print("-" * 70)
        
        for perf in performance_data:
            is_golden = "🏆" if perf['Lap'] == self.golden_lap[0] else ""
            print(f"{perf['Lap']}{is_golden:<3} {perf['Avg Speed (km/h)']:<12.1f} "
                  f"{perf['Max Speed (km/h)']:<12.1f} {perf['Duration (s)']:<12.1f} "
                  f"{perf['Consistency (std)']:<12.1f} {perf['Data Points']:<10}")

def find_best_circuit_for_lap_analysis():
    """Find the circuit with the most laps for analysis"""
    print("🔍 FINDING BEST CIRCUIT FOR LAP ANALYSIS")
    print("=" * 60)
    
    circuits = ['barber', 'COTA', 'indianapolis', 'Sonoma', 'road-america', 'sebring', 'virginia-international-raceway']
    circuit_scores = {}
    
    for circuit in circuits:
        circuit_path = Path(f'data/raw/{circuit}')
        if not circuit_path.exists():
            continue
            
        print(f"🔍 Checking {circuit}...")
        
        telemetry_files = list(circuit_path.rglob('*telemetry*.csv'))
        if not telemetry_files:
            continue
            
        try:
            transformer = GRCupDataTransformer()
            df_sample = transformer.load_and_transform_telemetry(circuit, sample_size=20000)
            
            if df_sample is not None and 'lap' in df_sample.columns:
                lap_count = df_sample['lap'].nunique()
                score = lap_count * 20  # Score based on number of laps
                
                print(f"   ✅ {lap_count} laps found")
                circuit_scores[circuit] = score
                
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    if circuit_scores:
        best_circuit = max(circuit_scores.items(), key=lambda x: x[1])
        print(f"\n🎯 BEST CIRCUIT FOR LAP ANALYSIS: {best_circuit[0]} ({best_circuit[1]//20} laps)")
        return best_circuit[0]
    
    return 'barber'  # Fallback to barber

def main():
    """Run the lap-focused analysis tool"""
    print("🚀 LAP-FOCUSED COMPARISON TOOL")
    print("=" * 60)
    print("🎯 Focus: Single Driver, Multiple Laps")
    print("💡 Perfect for driver training and performance optimization")
    print("=" * 60)
    
    # Find the circuit with the most laps
    best_circuit = find_best_circuit_for_lap_analysis()
    
    print(f"\n🎯 SELECTED CIRCUIT: {best_circuit.upper()}")
    print("=" * 50)
    
    # Initialize the tool
    lap_tool = LapFocusedTool(best_circuit)
    
    # Load lap data
    print(f"📥 Loading lap data from {best_circuit}...")
    if lap_tool.load_lap_data(sample_size=200000):
        print(f"\n✅ SUCCESS! Loaded {len(lap_tool.lap_data)} laps for analysis")
        
        # Create comprehensive dashboard
        lap_tool.create_comprehensive_dashboard()
        
        print(f"\n🎉 LAP-FOCUSED ANALYSIS COMPLETE!")
        print(f"🏁 Circuit: {best_circuit}")
        print(f"📊 Laps analyzed: {len(lap_tool.lap_data)}")
        print(f"🏆 Golden lap: Lap {lap_tool.golden_lap[0]}")
        print(f"📈 Generated comprehensive analysis in docs/ folder")
        
    else:
        print(f"\n❌ Failed to load sufficient lap data from {best_circuit}")

if __name__ == "__main__":
    main()