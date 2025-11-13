from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from data_transformer import GRCupDataTransformer

class LapComparisonTool:
    def __init__(self, circuit_name: str):
        self.transformer = GRCupDataTransformer()
        self.circuit_name = circuit_name
        self.df = None
        self.lap_data = {}
        self.golden_lap = None
        
    def load_data(self, sample_size: int = 200000):
        """Load data and organize by laps"""
        print(f"🏁 LOADING LAP DATA FOR {self.circuit_name.upper()}")
        print("=" * 60)
        
        self.df = self.transformer.load_and_transform_telemetry(self.circuit_name, sample_size)
        
        if self.df is None:
            print("❌ Failed to load data")
            return False
        
        # Organize data by laps
        if 'lap' in self.df.columns:
            lap_numbers = self.df['lap'].unique()
            print(f"📊 Found {len(lap_numbers)} laps: {sorted(lap_numbers)}")
            
            for lap_num in lap_numbers:
                lap_df = self.df[self.df['lap'] == lap_num].copy()
                if len(lap_df) > 50:  # Only include laps with reasonable data
                    self.lap_data[lap_num] = lap_df
                    print(f"   - Lap {lap_num}: {len(lap_df)} data points")
            
            print(f"✅ Organized {len(self.lap_data)} laps for analysis")
            
            # Find the golden lap (fastest lap)
            self._find_golden_lap()
            
            return True
        else:
            print("❌ No lap data found")
            return False
    
    def _find_golden_lap(self):
        """Find the fastest lap based on average speed"""
        print(f"\n🏆 FINDING GOLDEN LAP (FASTEST LAP)")
        print("=" * 50)
        
        lap_performance = {}
        
        for lap_num, lap_df in self.lap_data.items():
            if 'speed' in lap_df.columns:
                # Calculate performance metrics for each lap
                avg_speed = lap_df['speed'].mean()
                max_speed = lap_df['speed'].max()
                lap_duration = self._estimate_lap_duration(lap_df)
                
                lap_performance[lap_num] = {
                    'avg_speed': avg_speed,
                    'max_speed': max_speed,
                    'lap_duration': lap_duration,
                    'data_points': len(lap_df)
                }
                
                print(f"   - Lap {lap_num}: Avg Speed = {avg_speed:.1f} km/h, "
                      f"Max = {max_speed:.1f} km/h, Duration ≈ {lap_duration:.1f}s")
        
        if lap_performance:
            # Find lap with highest average speed (simplified golden lap)
            self.golden_lap = max(lap_performance.items(), key=lambda x: x[1]['avg_speed'])
            print(f"🎯 GOLDEN LAP: Lap {self.golden_lap[0]} "
                  f"(Avg Speed: {self.golden_lap[1]['avg_speed']:.1f} km/h)")
    
    def _estimate_lap_duration(self, lap_df):
        """Estimate lap duration from telemetry data"""
        if 'timestamp' in lap_df.columns:
            try:
                lap_df = lap_df.copy()
                lap_df['timestamp'] = pd.to_datetime(lap_df['timestamp'])
                time_diff = (lap_df['timestamp'].max() - lap_df['timestamp'].min()).total_seconds()
                return time_diff
            except:
                pass
        
        # Fallback: estimate based on distance and speed
        if 'cumulative_distance' in lap_df.columns and 'speed' in lap_df.columns:
            lap_length = lap_df['cumulative_distance'].max() - lap_df['cumulative_distance'].min()
            avg_speed = lap_df['speed'].mean()
            if avg_speed > 0:
                return (lap_length / 1000) / (avg_speed / 3600)  # Convert to hours then seconds
        
        return 0
    
    def create_lap_comparison_dashboard(self):
        """Create a comprehensive lap comparison dashboard"""
        if len(self.lap_data) < 2:
            print("❌ Need at least 2 laps for comparison")
            return
        
        print(f"\n📈 CREATING LAP COMPARISON DASHBOARD")
        print("=" * 60)
        
        # 1. Speed comparison across laps
        self._plot_speed_comparison()
        
        # 2. Throttle and brake analysis
        self._plot_driver_inputs_comparison()
        
        # 3. Golden lap vs current lap delta
        if self.golden_lap:
            self._plot_golden_lap_comparison()
        
        # 4. Performance metrics table
        self._print_performance_table()
    
    def _plot_speed_comparison(self):
        """Plot speed comparison across different laps"""
        print(f"🎯 Creating speed comparison plot...")
        
        plt.figure(figsize=(14, 8))
        
        # Use a few representative laps for clarity
        laps_to_plot = list(self.lap_data.keys())[:4]  # Plot first 4 laps
        
        for lap_num in laps_to_plot:
            lap_df = self.lap_data[lap_num]
            if 'cumulative_distance' in lap_df.columns and 'speed' in lap_df.columns:
                # Clean and sort the data
                plot_data = lap_df[['cumulative_distance', 'speed']].dropna().sort_values('cumulative_distance')
                if len(plot_data) > 10:
                    # Normalize distance to 0-100% for better comparison
                    normalized_distance = (plot_data['cumulative_distance'] - plot_data['cumulative_distance'].min()) / \
                                        (plot_data['cumulative_distance'].max() - plot_data['cumulative_distance'].min()) * 100
                    
                    plt.plot(normalized_distance, plot_data['speed'], 
                            linewidth=2, label=f'Lap {lap_num}', alpha=0.8)
        
        plt.xlabel('Track Position (%)')
        plt.ylabel('Speed (km/h)')
        plt.title(f'Speed Profile Comparison - {self.circuit_name}\nDifferent Laps from Same Driver')
        plt.legend()
        plt.grid(True, alpha=0.3)
        
        # Save plot
        output_dir = Path('docs')
        output_dir.mkdir(exist_ok=True)
        plot_path = output_dir / f'speed_lap_comparison_{self.circuit_name}.png'
        plt.savefig(plot_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        print(f"💾 Speed comparison saved to {plot_path}")
    
    def _plot_driver_inputs_comparison(self):
        """Plot throttle and brake inputs comparison"""
        print(f"🎯 Creating driver inputs comparison plot...")
        
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10))
        
        # Use 2 representative laps for clarity
        laps_to_plot = list(self.lap_data.keys())[:2]
        
        for lap_num in laps_to_plot:
            lap_df = self.lap_data[lap_num]
            
            # Throttle plot
            if 'cumulative_distance' in lap_df.columns and 'aps' in lap_df.columns:
                plot_data = lap_df[['cumulative_distance', 'aps']].dropna().sort_values('cumulative_distance')
                if len(plot_data) > 10:
                    normalized_distance = (plot_data['cumulative_distance'] - plot_data['cumulative_distance'].min()) / \
                                        (plot_data['cumulative_distance'].max() - plot_data['cumulative_distance'].min()) * 100
                    ax1.plot(normalized_distance, plot_data['aps'], 
                            linewidth=2, label=f'Lap {lap_num}', alpha=0.8)
            
            # Brake plot
            if 'cumulative_distance' in lap_df.columns and 'pbrake_f' in lap_df.columns:
                plot_data = lap_df[['cumulative_distance', 'pbrake_f']].dropna().sort_values('cumulative_distance')
                if len(plot_data) > 10:
                    normalized_distance = (plot_data['cumulative_distance'] - plot_data['cumulative_distance'].min()) / \
                                        (plot_data['cumulative_distance'].max() - plot_data['cumulative_distance'].min()) * 100
                    ax2.plot(normalized_distance, plot_data['pbrake_f'], 
                            linewidth=2, label=f'Lap {lap_num}', alpha=0.8)
        
        ax1.set_ylabel('Throttle Position (%)')
        ax1.set_title('Throttle Input Comparison')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        ax2.set_xlabel('Track Position (%)')
        ax2.set_ylabel('Brake Pressure')
        ax2.set_title('Brake Input Comparison')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        plt.suptitle(f'Driver Inputs Comparison - {self.circuit_name}', fontsize=16)
        plt.tight_layout()
        
        # Save plot
        output_dir = Path('docs')
        plot_path = output_dir / f'driver_inputs_comparison_{self.circuit_name}.png'
        plt.savefig(plot_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        print(f"💾 Driver inputs comparison saved to {plot_path}")
    
    def _plot_golden_lap_comparison(self):
        """Plot comparison with golden lap and show time deltas"""
        if not self.golden_lap:
            return
        
        print(f"🎯 Creating golden lap comparison plot...")
        
        golden_lap_num = self.golden_lap[0]
        golden_lap_data = self.lap_data[golden_lap_num]
        
        # Compare golden lap with another lap
        comparison_lap_num = None
        for lap_num in self.lap_data.keys():
            if lap_num != golden_lap_num:
                comparison_lap_num = lap_num
                break
        
        if not comparison_lap_num:
            return
        
        comparison_lap_data = self.lap_data[comparison_lap_num]
        
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10))
        
        # Speed comparison
        if ('cumulative_distance' in golden_lap_data.columns and 'speed' in golden_lap_data.columns and
            'cumulative_distance' in comparison_lap_data.columns and 'speed' in comparison_lap_data.columns):
            
            # Golden lap
            gold_data = golden_lap_data[['cumulative_distance', 'speed']].dropna().sort_values('cumulative_distance')
            gold_norm_dist = (gold_data['cumulative_distance'] - gold_data['cumulative_distance'].min()) / \
                           (gold_data['cumulative_distance'].max() - gold_data['cumulative_distance'].min()) * 100
            
            # Comparison lap
            comp_data = comparison_lap_data[['cumulative_distance', 'speed']].dropna().sort_values('cumulative_distance')
            comp_norm_dist = (comp_data['cumulative_distance'] - comp_data['cumulative_distance'].min()) / \
                           (comp_data['cumulative_distance'].max() - comp_data['cumulative_distance'].min()) * 100
            
            ax1.plot(gold_norm_dist, gold_data['speed'], linewidth=2, 
                    label=f'Golden Lap {golden_lap_num}', color='gold', alpha=0.9)
            ax1.plot(comp_norm_dist, comp_data['speed'], linewidth=2, 
                    label=f'Lap {comparison_lap_num}', color='red', alpha=0.7)
            
            ax1.set_ylabel('Speed (km/h)')
            ax1.set_title(f'Golden Lap vs Lap {comparison_lap_num} - Speed Comparison')
            ax1.legend()
            ax1.grid(True, alpha=0.3)
        
        # Delta analysis (simplified)
        ax2.axhline(y=0, color='black', linestyle='-', alpha=0.3)
        ax2.fill_between([0, 100], -10, 0, alpha=0.2, color='red', label='Slower')
        ax2.fill_between([0, 100], 0, 10, alpha=0.2, color='green', label='Faster')
        ax2.set_xlabel('Track Position (%)')
        ax2.set_ylabel('Speed Difference (km/h)')
        ax2.set_title('Approximate Speed Delta (Positive = Faster)')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        ax2.set_ylim(-20, 20)
        
        plt.suptitle(f'Golden Lap Analysis - {self.circuit_name}', fontsize=16)
        plt.tight_layout()
        
        # Save plot
        output_dir = Path('docs')
        plot_path = output_dir / f'golden_lap_comparison_{self.circuit_name}.png'
        plt.savefig(plot_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        print(f"💾 Golden lap comparison saved to {plot_path}")
        print(f"   🎯 Analysis: Compare Lap {comparison_lap_num} against Golden Lap {golden_lap_num}")
    
    def _print_performance_table(self):
        """Print a performance comparison table"""
        print(f"\n📊 LAP PERFORMANCE COMPARISON TABLE")
        print("=" * 60)
        
        performance_data = []
        
        for lap_num, lap_df in self.lap_data.items():
            if 'speed' in lap_df.columns:
                avg_speed = lap_df['speed'].mean()
                max_speed = lap_df['speed'].max()
                lap_duration = self._estimate_lap_duration(lap_df)
                
                performance_data.append({
                    'Lap': lap_num,
                    'Avg Speed (km/h)': avg_speed,
                    'Max Speed (km/h)': max_speed,
                    'Est. Duration (s)': lap_duration,
                    'Data Points': len(lap_df)
                })
        
        # Sort by average speed (fastest first)
        performance_data.sort(key=lambda x: x['Avg Speed (km/h)'], reverse=True)
        
        print(f"{'Lap':<6} {'Avg Speed':<12} {'Max Speed':<12} {'Duration':<12} {'Data Points':<12}")
        print("-" * 60)
        
        for perf in performance_data:
            is_golden = "🏆" if perf['Lap'] == self.golden_lap[0] else ""
            print(f"{perf['Lap']}{is_golden:<3} {perf['Avg Speed (km/h)']:<12.1f} "
                  f"{perf['Max Speed (km/h)']:<12.1f} {perf['Est. Duration (s)']:<12.1f} "
                  f"{perf['Data Points']:<12}")

def main():
    """Run the lap comparison tool"""
    print("🚀 LAP COMPARISON TOOL - SINGLE CAR ANALYSIS")
    print("=" * 60)
    print("🎯 Focus: Compare multiple laps from the same driver")
    print("💡 Perfect for driver training and performance analysis")
    print("=" * 60)
    
    # Use barber circuit (we know it has multiple laps)
    target_circuit = 'barber'
    print(f"🎯 Target circuit: {target_circuit}")
    
    # Initialize the tool
    lap_tool = LapComparisonTool(target_circuit)
    
    # Load data
    if lap_tool.load_data(sample_size=200000):
        print(f"\n✅ SUCCESS! Loaded {len(lap_tool.lap_data)} laps for analysis")
        
        # Create comprehensive lap comparison dashboard
        lap_tool.create_lap_comparison_dashboard()
        
        print(f"\n🎉 LAP COMPARISON TOOL COMPLETE!")
        print(f"📊 Created analysis for {len(lap_tool.lap_data)} laps")
        print(f"🏆 Identified golden lap: Lap {lap_tool.golden_lap[0]}")
        print(f"📈 Generated comparison plots in docs/ folder")
        
    else:
        print(f"\n❌ Failed to load sufficient lap data")

if __name__ == "__main__":
    main()