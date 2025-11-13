import numpy as np
import pandas as pd
from scipy import stats
from data_transformer import GRCupDataTransformer

class RealInsightsGenerator:
    def __init__(self):
        self.transformer = GRCupDataTransformer()
    
    def generate_real_insights(self, circuit_name='barber'):
        """Generate ACTUAL data-driven insights"""
        print("🔍 GENERATING REAL DATA-DRIVEN INSIGHTS")
        print("=" * 60)
        
        # Load data
        df = self.transformer.load_and_transform_telemetry(circuit_name, 200000)
        if df is None:
            return None
        
        # Organize by laps
        lap_data = {}
        for lap_num in df['lap'].unique():
            lap_df = df[df['lap'] == lap_num].copy()
            if len(lap_df) > 100:
                lap_data[lap_num] = lap_df
        
        if len(lap_data) < 2:
            return None
        
        # Find golden lap
        golden_lap_num, golden_speed = self._find_golden_lap(lap_data)
        comparison_lap_num = self._find_comparison_lap(lap_data, golden_lap_num)
        
        if not comparison_lap_num:
            return None
        
        print(f"🏆 Analyzing Golden Lap {golden_lap_num} vs Lap {comparison_lap_num}")
        
        # Generate REAL insights
        insights = {
            'performance_analysis': self._analyze_performance(lap_data, golden_lap_num, comparison_lap_num),
            'cornering_analysis': self._analyze_cornering(lap_data[golden_lap_num], lap_data[comparison_lap_num]),
            'driver_inputs_analysis': self._analyze_driver_inputs(lap_data[golden_lap_num], lap_data[comparison_lap_num]),
            'consistency_analysis': self._analyze_consistency(lap_data)
        }
        
        return insights
    
    def _find_golden_lap(self, lap_data):
        """Find fastest lap based on actual performance"""
        best_speed = -1
        best_lap = None
        
        for lap_num, lap_df in lap_data.items():
            if 'speed' in lap_df.columns:
                avg_speed = lap_df['speed'].mean()
                if avg_speed > best_speed:
                    best_speed = avg_speed
                    best_lap = lap_num
        
        return best_lap, best_speed
    
    def _find_comparison_lap(self, lap_data, golden_lap_num):
        """Find a suitable lap for comparison"""
        for lap_num in lap_data.keys():
            if lap_num != golden_lap_num:
                return lap_num
        return None
    
    def _analyze_performance(self, lap_data, golden_lap_num, comparison_lap_num):
        """Analyze actual performance differences"""
        golden_speed = lap_data[golden_lap_num]['speed'].mean()
        comparison_speed = lap_data[comparison_lap_num]['speed'].mean()
        speed_difference = golden_speed - comparison_speed
        improvement_pct = (speed_difference / comparison_speed) * 100
        
        # Calculate lap time difference (estimated)
        avg_speed_all = np.mean([lap_df['speed'].mean() for lap_df in lap_data.values()])
        track_length_estimate = 5000  # meters (typical track)
        golden_time = track_length_estimate / (golden_speed / 3.6)  # Convert to m/s
        comparison_time = track_length_estimate / (comparison_speed / 3.6)
        time_difference = comparison_time - golden_time
        
        return {
            'golden_lap_speed': golden_speed,
            'comparison_lap_speed': comparison_speed,
            'speed_advantage_kmh': speed_difference,
            'speed_improvement_pct': improvement_pct,
            'estimated_time_advantage': time_difference,
            'performance_gap': f"Lap {golden_lap_num} is {speed_difference:.1f} km/h faster "
                             f"({improvement_pct:.1f}% improvement) than Lap {comparison_lap_num}, "
                             f"worth approximately {time_difference:.2f}s per lap"
        }
    
    def _analyze_cornering(self, golden_lap, comparison_lap):
        """Analyze actual cornering performance"""
        insights = []
        
        if 'speed' not in golden_lap.columns or 'speed' not in comparison_lap.columns:
            return ["Insufficient data for cornering analysis"]
        
        # Simple corner detection based on speed reduction
        golden_speed_std = golden_lap['speed'].std()
        comparison_speed_std = comparison_lap['speed'].std()
        
        if golden_speed_std < comparison_speed_std:
            consistency_improvement = ((comparison_speed_std - golden_speed_std) / comparison_speed_std) * 100
            insights.append(f"Golden lap shows {consistency_improvement:.1f}% better speed consistency "
                          f"(std: {golden_speed_std:.1f} vs {comparison_speed_std:.1f} km/h)")
        
        # Minimum speed analysis (indicates cornering speed)
        golden_min_speed = golden_lap['speed'].min()
        comparison_min_speed = comparison_lap['speed'].min()
        
        if golden_min_speed > comparison_min_speed:
            min_speed_advantage = golden_min_speed - comparison_min_speed
            insights.append(f"Golden lap maintains {min_speed_advantage:.1f} km/h higher minimum speed "
                          f"in corners ({golden_min_speed:.1f} vs {comparison_min_speed:.1f} km/h)")
        
        return insights if insights else ["No significant cornering differences detected"]
    
    def _analyze_driver_inputs(self, golden_lap, comparison_lap):
        """Analyze actual driver inputs"""
        insights = []
        
        # Throttle analysis
        if 'aps' in golden_lap.columns and 'aps' in comparison_lap.columns:
            golden_throttle_avg = golden_lap['aps'].mean()
            comparison_throttle_avg = comparison_lap['aps'].mean()
            
            if golden_throttle_avg > comparison_throttle_avg:
                throttle_advantage = golden_throttle_avg - comparison_throttle_avg
                insights.append(f"Golden lap uses {throttle_advantage:.1f}% more throttle on average "
                              f"({golden_throttle_avg:.1f}% vs {comparison_throttle_avg:.1f}%)")
            
            # Throttle smoothness (lower std = smoother)
            golden_throttle_std = golden_lap['aps'].std()
            comparison_throttle_std = comparison_lap['aps'].std()
            
            if golden_throttle_std < comparison_throttle_std:
                smoothness_improvement = ((comparison_throttle_std - golden_throttle_std) / comparison_throttle_std) * 100
                insights.append(f"Golden lap has {smoothness_improvement:.1f}% smoother throttle application")
        
        # Brake analysis
        if 'pbrake_f' in golden_lap.columns and 'pbrake_f' in comparison_lap.columns:
            golden_brake_max = golden_lap['pbrake_f'].max()
            comparison_brake_max = comparison_lap['pbrake_f'].max()
            
            if golden_brake_max < comparison_brake_max:
                brake_difference = comparison_brake_max - golden_brake_max
                insights.append(f"Golden lap uses {brake_difference:.1f}% less maximum brake pressure, "
                              f"suggesting better corner entry control")
        
        return insights if insights else ["No significant driver input differences detected"]
    
    def _analyze_consistency(self, lap_data):
        """Analyze lap-to-lap consistency"""
        speeds = [lap_df['speed'].mean() for lap_df in lap_data.values()]
        consistency_std = np.std(speeds)
        speed_range = max(speeds) - min(speeds)
        
        if consistency_std < 5:  # Good consistency threshold
            consistency_rating = "Excellent"
        elif consistency_std < 10:
            consistency_rating = "Good"
        else:
            consistency_rating = "Needs Improvement"
        
        return {
            'lap_to_lap_consistency': consistency_rating,
            'speed_standard_deviation': consistency_std,
            'speed_range': speed_range,
            'analysis': f"Driver shows {consistency_rating} consistency with {consistency_std:.1f} km/h "
                       f"standard deviation across {len(lap_data)} laps"
        }

def main():
    """Test the real insights generator"""
    print("🚀 REAL INSIGHTS GENERATOR")
    print("=" * 60)
    
    generator = RealInsightsGenerator()
    insights = generator.generate_real_insights('barber')
    
    if insights:
        print("\n🎯 REAL DATA-DRIVEN INSIGHTS:")
        print("=" * 50)
        
        print("\n📊 PERFORMANCE ANALYSIS:")
        for key, value in insights['performance_analysis'].items():
            if key != 'performance_gap':
                print(f"   • {key.replace('_', ' ').title()}: {value}")
        print(f"   • {insights['performance_analysis']['performance_gap']}")
        
        print("\n🔄 CORNERING ANALYSIS:")
        for insight in insights['cornering_analysis']:
            print(f"   • {insight}")
        
        print("\n🎮 DRIVER INPUTS ANALYSIS:")
        for insight in insights['driver_inputs_analysis']:
            print(f"   • {insight}")
        
        print("\n📈 CONSISTENCY ANALYSIS:")
        print(f"   • {insights['consistency_analysis']['analysis']}")
        
    else:
        print("❌ Failed to generate insights")

if __name__ == "__main__":
    main()