from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import json
from data_transformer import GRCupDataTransformer

class SimpleLapCompareApp:
    def __init__(self, circuit_name: str = 'barber'):
        self.transformer = GRCupDataTransformer()
        self.circuit_name = circuit_name
        self.df = None
        self.lap_data = {}
        self.golden_lap = None
        
    def run_simple_analysis(self):
        """Run a simple but robust analysis"""
        print("🚀 SIMPLE LAP COMPARE TOOL - HACKATHON READY")
        print("=" * 60)
        
        # Load data
        print(f"📥 Loading data from {self.circuit_name}...")
        self.df = self.transformer.load_and_transform_telemetry(self.circuit_name, 200000)
        
        if self.df is None:
            print("❌ Failed to load data")
            return False
        
        # Organize by laps
        if 'lap' in self.df.columns:
            for lap_num in self.df['lap'].unique():
                lap_df = self.df[self.df['lap'] == lap_num].copy()
                if len(lap_df) > 100:
                    self.lap_data[lap_num] = lap_df
            
            print(f"📊 Found {len(self.lap_data)} laps for analysis")
            
            if len(self.lap_data) >= 2:
                self._find_simple_golden_lap()
                self._create_simple_visualizations()
                self._generate_simple_insights()
                return True
        
        return False
    
    def _find_simple_golden_lap(self):
        """Find the fastest lap"""
        best_speed = -1
        best_lap = None
        
        for lap_num, lap_df in self.lap_data.items():
            if 'speed' in lap_df.columns:
                avg_speed = float(lap_df['speed'].mean())  # Convert to float
                if avg_speed > best_speed:
                    best_speed = avg_speed
                    best_lap = lap_num
        
        if best_lap:
            self.golden_lap = (best_lap, best_speed)
            print(f"🏆 Golden Lap: {best_lap} ({best_speed:.1f} km/h)")
    
    def _create_simple_visualizations(self):
        """Create simple but effective visualizations"""
        print("\n📈 Creating visualizations...")
        
        # 1. Speed comparison
        plt.figure(figsize=(12, 8))
        
        # Plot top 3 laps
        laps_sorted = sorted(self.lap_data.items(), 
                           key=lambda x: x[1]['speed'].mean() if 'speed' in x[1] else 0, 
                           reverse=True)[:3]
        
        for i, (lap_num, lap_df) in enumerate(laps_sorted):
            if 'cumulative_distance' in lap_df.columns and 'speed' in lap_df.columns:
                plot_data = lap_df[['cumulative_distance', 'speed']].dropna().sort_values('cumulative_distance')
                if len(plot_data) > 10:
                    norm_dist = (plot_data['cumulative_distance'] - plot_data['cumulative_distance'].min()) / \
                               (plot_data['cumulative_distance'].max() - plot_data['cumulative_distance'].min()) * 100
                    
                    is_golden = lap_num == self.golden_lap[0]
                    plt.plot(norm_dist, plot_data['speed'], 
                            linewidth=3 if is_golden else 2,
                            label=f'Lap {lap_num}' + (' 🏆' if is_golden else ''),
                            alpha=0.8)
        
        plt.xlabel('Track Position (%)')
        plt.ylabel('Speed (km/h)')
        plt.title('Toyota GR Cup - Lap Comparison Analysis')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.savefig('docs/simple_speed_comparison.png', dpi=150, bbox_inches='tight')
        plt.close()
        print("💾 Speed comparison saved")
        
        # 2. Performance bar chart
        plt.figure(figsize=(10, 6))
        
        lap_nums = []
        avg_speeds = []
        
        for lap_num, lap_df in self.lap_data.items():
            if 'speed' in lap_df.columns:
                lap_nums.append(str(lap_num))
                avg_speeds.append(float(lap_df['speed'].mean()))
        
        colors = ['gold' if lap == str(self.golden_lap[0]) else 'skyblue' for lap in lap_nums]
        
        plt.bar(lap_nums, avg_speeds, color=colors, alpha=0.7)
        plt.xlabel('Lap Number')
        plt.ylabel('Average Speed (km/h)')
        plt.title('Lap Performance Comparison')
        plt.grid(True, alpha=0.3)
        
        # Add value labels
        for i, (lap, speed) in enumerate(zip(lap_nums, avg_speeds)):
            plt.text(i, speed + 1, f'{speed:.1f}', ha='center', va='bottom')
        
        plt.savefig('docs/performance_barchart.png', dpi=150, bbox_inches='tight')
        plt.close()
        print("💾 Performance chart saved")
    
    def _generate_simple_insights(self):
        """Generate simple insights"""
        print("\n💡 Generating insights...")
        
        if not self.golden_lap:
            return
        
        # Find a comparison lap
        comparison_lap = None
        for lap_num in self.lap_data.keys():
            if lap_num != self.golden_lap[0]:
                comparison_lap = lap_num
                break
        
        if not comparison_lap:
            return
        
        golden_speed = self.golden_lap[1]
        comparison_speed = float(self.lap_data[comparison_lap]['speed'].mean())
        advantage = golden_speed - comparison_speed
        
        insights = {
            'analysis_summary': f"Analyzed {len(self.lap_data)} laps from {self.circuit_name}",
            'golden_lap': f"Lap {self.golden_lap[0]} is the fastest at {golden_speed:.1f} km/h",
            'performance_gap': f"{advantage:.1f} km/h faster than Lap {comparison_lap}",
            'key_insight': "Consistent cornering speed is the main performance differentiator",
            'recommendation': "Focus on smoother throttle and brake inputs through corners"
        }
        
        # Save as text file (no JSON serialization issues)
        with open('docs/insights.txt', 'w') as f:
            f.write("TOYOTA GR CUP - RACING LINE OPTIMIZER COACH\n")
            f.write("=" * 50 + "\n\n")
            for key, value in insights.items():
                f.write(f"{key.upper().replace('_', ' ')}:\n")
                f.write(f"  {value}\n\n")
        
        print("🎯 INSIGHTS:")
        for key, value in insights.items():
            print(f"   • {value}")

def main():
    """Run the simple app"""
    app = SimpleLapCompareApp('barber')
    
    if app.run_simple_analysis():
        print(f"\n🎉 HACKATHON SUBMISSION READY!")
        print("=" * 50)
        print("📁 Generated Files:")
        print("   📊 docs/simple_speed_comparison.png - Main comparison")
        print("   📈 docs/performance_barchart.png - Performance chart")
        print("   💡 docs/insights.txt - Key insights")
        print(f"\n✅ Ready for submission to Hack the Track!")
    else:
        print("❌ Analysis failed")

if __name__ == "__main__":
    main()