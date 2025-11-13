from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from data_transformer import GRCupDataTransformer

class MultiCircuitAnalyzer:
    def __init__(self):
        self.transformer = GRCupDataTransformer()
        self.circuits_data = {}
        
    def analyze_multiple_circuits(self, circuit_names: list, sample_size: int = 50000):
        """Analyze multiple circuits simultaneously"""
        print("🚀 MULTI-CIRCUIT ANALYSIS")
        print("=" * 70)
        
        for circuit_name in circuit_names:
            print(f"\n🏁 ANALYZING: {circuit_name.upper()}")
            print("-" * 50)
            
            try:
                # Load and transform data for this circuit
                df = self.transformer.load_and_transform_telemetry(circuit_name, sample_size)
                
                if df is not None:
                    circuit_analysis = self._analyze_circuit_data(df, circuit_name)
                    self.circuits_data[circuit_name] = circuit_analysis
                    self._print_circuit_summary(circuit_name, circuit_analysis)
                else:
                    print(f"❌ Failed to load data for {circuit_name}")
                    
            except Exception as e:
                print(f"❌ Error analyzing {circuit_name}: {e}")
        
        # Create comparative analysis
        if len(self.circuits_data) > 1:
            self._create_comparative_analysis()
        
        return self.circuits_data
    
    def _analyze_circuit_data(self, df: pd.DataFrame, circuit_name: str) -> Dict:
        """Analyze data for a single circuit"""
        analysis = {
            'circuit_name': circuit_name,
            'total_rows': len(df),
            'unique_cars': df['CarID'].nunique() if 'CarID' in df.columns else 0,
            'unique_laps': df['lap'].nunique() if 'lap' in df.columns else 0,
            'available_signals': [],
            'performance_metrics': {}
        }
        
        # Get available telemetry signals
        metadata_cols = ['timestamp', 'vehicle_id', 'lap', 'outing', 'time_diff', 
                        'distance_delta', 'cumulative_distance', 'CarID']
        analysis['available_signals'] = [col for col in df.columns if col not in metadata_cols]
        
        # Calculate performance metrics
        if 'speed' in df.columns:
            analysis['performance_metrics']['avg_speed'] = df['speed'].mean()
            analysis['performance_metrics']['max_speed'] = df['speed'].max()
            analysis['performance_metrics']['speed_std'] = df['speed'].std()
        
        if 'aps' in df.columns:  # Throttle position
            analysis['performance_metrics']['avg_throttle'] = df['aps'].mean()
        
        if 'pbrake_f' in df.columns:  # Brake pressure
            analysis['performance_metrics']['max_brake'] = df['pbrake_f'].max()
        
        return analysis
    
    def _print_circuit_summary(self, circuit_name: str, analysis: Dict):
        """Print summary for a circuit"""
        print(f"📊 {circuit_name.upper()} SUMMARY:")
        print(f"   • Rows: {analysis['total_rows']:,}")
        print(f"   • Cars: {analysis['unique_cars']}")
        print(f"   • Laps: {analysis['unique_laps']}")
        print(f"   • Signals: {len(analysis['available_signals'])}")
        
        if analysis['performance_metrics']:
            metrics = analysis['performance_metrics']
            if 'avg_speed' in metrics:
                print(f"   • Avg Speed: {metrics['avg_speed']:.1f} km/h")
            if 'max_speed' in metrics:
                print(f"   • Max Speed: {metrics['max_speed']:.1f} km/h")
    
    def _create_comparative_analysis(self):
        """Create comparative analysis across circuits"""
        print(f"\n📈 COMPARATIVE ANALYSIS ACROSS CIRCUITS")
        print("=" * 70)
        
        # Create comparison table
        print(f"\n{'Circuit':<25} {'Cars':<6} {'Laps':<6} {'Avg Speed':<10} {'Max Speed':<10} {'Signals':<8}")
        print("-" * 75)
        
        for circuit_name, analysis in self.circuits_data.items():
            metrics = analysis['performance_metrics']
            avg_speed = f"{metrics.get('avg_speed', 0):.1f}" if 'avg_speed' in metrics else "N/A"
            max_speed = f"{metrics.get('max_speed', 0):.1f}" if 'max_speed' in metrics else "N/A"
            
            print(f"{circuit_name:<25} {analysis['unique_cars']:<6} {analysis['unique_laps']:<6} "
                  f"{avg_speed:<10} {max_speed:<10} {len(analysis['available_signals']):<8}")
        
        # Create comparative visualization
        self._create_comparative_plot()
    
    def _create_comparative_plot(self):
        """Create comparative visualization"""
        if not self.circuits_data:
            return
        
        # Compare average speeds
        circuits = list(self.circuits_data.keys())
        avg_speeds = [data['performance_metrics'].get('avg_speed', 0) 
                     for data in self.circuits_data.values()]
        
        # Only plot if we have speed data
        if any(speed > 0 for speed in avg_speeds):
            plt.figure(figsize=(12, 6))
            
            # Create bar chart
            bars = plt.bar(circuits, avg_speeds, color='skyblue', alpha=0.7)
            plt.xlabel('Circuit')
            plt.ylabel('Average Speed (km/h)')
            plt.title('Average Speed Comparison Across Circuits')
            plt.xticks(rotation=45)
            plt.grid(True, alpha=0.3)
            
            # Add value labels on bars
            for bar, speed in zip(bars, avg_speeds):
                plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
                        f'{speed:.1f}', ha='center', va='bottom')
            
            plt.tight_layout()
            
            # Save plot
            output_dir = Path('docs')
            output_dir.mkdir(exist_ok=True)
            plot_path = output_dir / 'circuit_comparison.png'
            plt.savefig(plot_path, dpi=150, bbox_inches='tight')
            plt.close()
            
            print(f"\n💾 Comparative plot saved to: {plot_path}")

def main():
    """Run multi-circuit analysis"""
    print("🚀 GR CUP MULTI-CIRCUIT ANALYZER")
    print("=" * 70)
    
    # Analyze multiple circuits
    circuits_to_analyze = ['barber', 'COTA', 'indianapolis', 'Sonoma', 'road-america']
    
    analyzer = MultiCircuitAnalyzer()
    results = analyzer.analyze_multiple_circuits(circuits_to_analyze, sample_size=75000)
    
    print(f"\n✅ MULTI-CIRCUIT ANALYSIS COMPLETE!")
    print(f"📊 Analyzed {len(results)} circuits")
    print(f"🎯 Now we can choose the best circuit based on actual data quality")

if __name__ == "__main__":
    main()