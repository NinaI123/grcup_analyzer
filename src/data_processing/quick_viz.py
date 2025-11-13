import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px

def test_basic_visualization():
    """Test if we can create basic plots with the data"""
    
    # Try to load telemetry data
    telemetry_path = '../data/raw/R1_vir_telemetry_data.csv'
    
    if not Path(telemetry_path).exists():
        print("Telemetry data not found - skipping visualization test")
        return
    
    df = pd.read_csv(telemetry_path)
    
    # Take a sample car for testing
    sample_car = df['CarID'].iloc[0] if 'CarID' in df.columns else None
    
    if sample_car:
        car_data = df[df['CarID'] == sample_car].head(1000)  # First 1000 points
        
        # Basic speed plot
        plt.figure(figsize=(12, 6))
        plt.plot(car_data['Speed'], label='Speed')
        plt.title(f'Speed Profile - Car {sample_car}')
        plt.xlabel('Time Index')
        plt.ylabel('Speed')
        plt.legend()
        plt.savefig('../../docs/speed_profile_test.png')
        plt.close()
        
        print("✅ Basic visualization test passed!")
        print("📊 Check docs/speed_profile_test.png")
    else:
        print("❌ Could not find CarID for testing")

if __name__ == "__main__":
    test_basic_visualization()