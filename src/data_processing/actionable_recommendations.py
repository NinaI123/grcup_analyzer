import numpy as np
import pandas as pd
from real_insights_generator import RealInsightsGenerator

class ActionableRecommendations:
    def __init__(self):
        self.insights_generator = RealInsightsGenerator()
    
    def generate_actionable_plan(self, circuit_name='barber'):
        """Generate specific, actionable recommendations"""
        print("🎯 GENERATING ACTIONABLE DRIVER IMPROVEMENT PLAN")
        print("=" * 60)
        
        insights = self.insights_generator.generate_real_insights(circuit_name)
        if not insights:
            return None
        
        # Create specific recommendations based on actual data
        recommendations = {
            'immediate_focus_areas': self._get_focus_areas(insights),
            'technical_improvements': self._get_technical_improvements(insights),
            'practice_drills': self._get_practice_drills(insights),
            'performance_targets': self._get_performance_targets(insights)
        }
        
        return recommendations
    
    def _get_focus_areas(self, insights):
        """Identify the most critical areas for improvement"""
        focus_areas = []
        perf = insights['performance_analysis']
        cornering = insights['cornering_analysis']
        inputs = insights['driver_inputs_analysis']
        consistency = insights['consistency_analysis']
        
        # Throttle application is a major differentiator
        if any("throttle" in insight.lower() for insight in inputs):
            focus_areas.append({
                'priority': 'HIGH',
                'area': 'Throttle Control',
                'reason': f"Golden lap uses {self._extract_number(inputs, 'throttle')}% more throttle with better consistency",
                'impact': 'Direct speed improvement through better power application'
            })
        
        # Speed consistency
        if consistency['lap_to_lap_consistency'] == "Needs Improvement":
            focus_areas.append({
                'priority': 'HIGH', 
                'area': 'Lap Consistency',
                'reason': f"{consistency['speed_standard_deviation']:.1f} km/h variation between laps indicates inconsistency",
                'impact': 'More predictable race pace and tire management'
            })
        
        # Cornering speed
        if any("minimum speed" in insight.lower() for insight in cornering):
            focus_areas.append({
                'priority': 'MEDIUM',
                'area': 'Cornering Minimum Speed',
                'reason': 'Higher minimum speeds in corners indicate better line and car control',
                'impact': 'Better corner exit speed and overall lap time'
            })
        
        return focus_areas
    
    def _get_technical_improvements(self, insights):
        """Provide specific technical improvements"""
        improvements = []
        perf = insights['performance_analysis']
        
        # Throttle technique
        improvements.append({
            'technique': 'Progressive Throttle Application',
            'description': 'Focus on smooth, progressive throttle inputs rather than abrupt application',
            'expected_benefit': 'Better traction and more consistent corner exits',
            'measurement': 'Reduce throttle position standard deviation by 10%'
        })
        
        # Braking technique
        improvements.append({
            'technique': 'Threshold Braking', 
            'description': 'Practice braking at the maximum possible rate without locking wheels',
            'expected_benefit': 'Later braking points and better corner entry stability',
            'measurement': 'Increase minimum corner speed by 2-3 km/h'
        })
        
        # Racing line
        improvements.append({
            'technique': 'Late Apex Technique',
            'description': 'Focus on later apexes to maximize corner exit speed onto straights',
            'expected_benefit': 'Higher straight-line speeds and better overtaking opportunities', 
            'measurement': 'Improve corner exit speed by 5+ km/h'
        })
        
        return improvements
    
    def _get_practice_drills(self, insights):
        """Create specific practice exercises"""
        drills = []
        consistency = insights['consistency_analysis']
        
        if consistency['lap_to_lap_consistency'] == "Needs Improvement":
            drills.append({
                'drill': 'Consistency Training',
                'objective': 'Achieve 5 consecutive laps within 1 second of each other',
                'method': 'Focus on replicating inputs rather than outright speed',
                'success_criteria': 'Lap time standard deviation < 0.5s'
            })
        
        # Throttle control drill
        drills.append({
            'drill': 'Throttle Modulation',
            'objective': 'Improve smoothness of throttle application',
            'method': 'Practice partial throttle (50-80%) through medium-speed corners',
            'success_criteria': 'Reduce throttle position fluctuations by 15%'
        })
        
        # Braking drill
        drills.append({
            'drill': 'Brake Marker Progression',
            'objective': 'Systematically improve braking points',
            'method': 'Move brake markers 2 meters later each session until performance drops, then back off 1 meter',
            'success_criteria': 'Consistent braking within 1 meter of optimal point'
        })
        
        return drills
    
    def _get_performance_targets(self, insights):
        """Set specific, measurable performance targets"""
        perf = insights['performance_analysis']
        consistency = insights['consistency_analysis']
        
        current_speed = perf['golden_lap_speed']
        target_improvement = current_speed * 0.02  # 2% improvement target
        
        return {
            'short_term_1_week': [
                f"Reduce lap time variation to under {consistency['speed_standard_deviation'] * 0.8:.1f} km/h",
                f"Increase average throttle application to {self._get_throttle_target(insights):.1f}%",
                "Achieve 3 consecutive laps within 0.3% of golden lap time"
            ],
            'medium_term_1_month': [
                f"Improve average lap speed by 2% ({target_improvement:.1f} km/h)",
                f"Reduce speed standard deviation to under {consistency['speed_standard_deviation'] * 0.7:.1f} km/h", 
                "Master late apex technique in 2 key corners"
            ],
            'long_term_season': [
                f"Achieve consistent lap speeds within 1% of theoretical best",
                "Develop personalized data review process for each session",
                "Reduce performance gap to golden lap by 80%"
            ]
        }
    
    def _extract_number(self, insights_list, keyword):
        """Extract numerical values from insights"""
        for insight in insights_list:
            if keyword in insight.lower():
                # Simple extraction - in real implementation, use regex
                words = insight.split()
                for i, word in enumerate(words):
                    if '%' in word and words[i-1].replace('.', '').isdigit():
                        return float(words[i-1])
        return 0
    
    def _get_throttle_target(self, insights):
        """Calculate throttle improvement target"""
        inputs = insights['driver_inputs_analysis']
        for insight in inputs:
            if 'throttle' in insight.lower() and 'average' in insight.lower():
                # Extract current throttle percentage
                words = insight.split()
                for i, word in enumerate(words):
                    if word.endswith('%') and words[i-1].replace('.', '').isdigit():
                        current = float(words[i-1])
                        return min(current * 1.05, 85)  # 5% improvement, max 85%
        return 70  # Default target

def main():
    """Generate complete actionable plan"""
    print("🚀 ACTIONABLE DRIVER IMPROVEMENT PLAN")
    print("=" * 60)
    
    advisor = ActionableRecommendations()
    plan = advisor.generate_actionable_plan('barber')
    
    if plan:
        print("\n🎯 IMMEDIATE FOCUS AREAS (Priority Order):")
        print("=" * 50)
        for area in plan['immediate_focus_areas']:
            print(f"\n🔴 {area['priority']} PRIORITY: {area['area']}")
            print(f"   📋 Reason: {area['reason']}")
            print(f"   🎯 Impact: {area['impact']}")
        
        print("\n🛠️ TECHNICAL IMPROVEMENTS:")
        print("=" * 50)
        for improvement in plan['technical_improvements']:
            print(f"\n⚙️  {improvement['technique']}")
            print(f"   📝 {improvement['description']}")
            print(f"   ✅ Benefit: {improvement['expected_benefit']}")
            print(f"   📊 Target: {improvement['measurement']}")
        
        print("\n🏁 PRACTICE DRILLS:")
        print("=" * 50)
        for drill in plan['practice_drills']:
            print(f"\n🎯 {drill['drill']}")
            print(f"   🎯 Objective: {drill['objective']}")
            print(f"   📋 Method: {drill['method']}")
            print(f"   ✅ Success: {drill['success_criteria']}")
        
        print("\n📈 PERFORMANCE TARGETS:")
        print("=" * 50)
        for timeframe, targets in plan['performance_targets'].items():
            print(f"\n⏰ {timeframe.replace('_', ' ').title()}:")
            for target in targets:
                print(f"   • {target}")
        
        print("\n" + "=" * 60)
        print("🎉 COMPLETE DRIVER DEVELOPMENT PLAN GENERATED!")
        print("💡 Based on actual telemetry data analysis")
        print("🏆 Ready for implementation and tracking!")
        
    else:
        print("❌ Failed to generate improvement plan")

if __name__ == "__main__":
    main()