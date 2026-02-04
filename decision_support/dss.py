"""
Decision Support System for Water Management
"""
import pandas as pd
from datetime import datetime
from enum import Enum

class AlertLevel(Enum):
    """Alert severity levels"""
    CRITICAL = "CRITICAL"
    WARNING = "WARNING"
    ALERT = "ALERT"
    NORMAL = "NORMAL"

class RationingPlan(Enum):
    """Water rationing plans"""
    NO_RATIONING = "No Rationing"
    LIGHT_RATIONING = "Light Rationing (10%)"
    MODERATE_RATIONING = "Moderate Rationing (20%)"
    SEVERE_RATIONING = "Severe Rationing (30%)"

class DecisionSupportSystem:
    """Generate alerts and recommendations for water management"""
    
    def __init__(self, supply_capacity=5000, 
                 critical_threshold=0.90,
                 warning_threshold=0.75,
                 alert_threshold=0.60):
        """
        Initialize DSS
        
        Args:
            supply_capacity: Maximum water supply capacity (L/min)
            critical_threshold: Critical usage threshold (0.90 = 90%)
            warning_threshold: Warning usage threshold (0.75 = 75%)
            alert_threshold: Alert usage threshold (0.60 = 60%)
        """
        self.supply_capacity = supply_capacity
        self.critical_threshold = critical_threshold
        self.warning_threshold = warning_threshold
        self.alert_threshold = alert_threshold
        
        # Alert history
        self.alerts_history = []
        self.recommendations_history = []
        
    def check_demand_vs_supply(self, current_demand, forecasted_demand):
        """
        Compare demand against supply capacity
        
        Args:
            current_demand: Current water demand
            forecasted_demand: Forecasted water demand
            
        Returns:
            Dictionary with demand vs supply analysis
        """
        current_utilization = (current_demand / self.supply_capacity)
        forecast_utilization = (forecasted_demand / self.supply_capacity)
        
        # Determine alert level
        if forecast_utilization >= self.critical_threshold:
            alert_level = AlertLevel.CRITICAL
        elif forecast_utilization >= self.warning_threshold:
            alert_level = AlertLevel.WARNING
        elif forecast_utilization >= self.alert_threshold:
            alert_level = AlertLevel.ALERT
        else:
            alert_level = AlertLevel.NORMAL
        
        analysis = {
            'timestamp': datetime.now(),
            'current_demand': current_demand,
            'current_utilization_percent': current_utilization * 100,
            'forecasted_demand': forecasted_demand,
            'forecasted_utilization_percent': forecast_utilization * 100,
            'supply_capacity': self.supply_capacity,
            'alert_level': alert_level,
            'demand_exceeds_supply': current_demand > self.supply_capacity,
            'forecast_exceeds_supply': forecasted_demand > self.supply_capacity
        }
        
        return analysis
    
    def generate_alert(self, demand_analysis, zone=None):
        """
        Generate alert based on demand analysis
        
        Args:
            demand_analysis: Output from check_demand_vs_supply()
            zone: Zone name
            
        Returns:
            Alert dictionary
        """
        alert_level = demand_analysis['alert_level']
        
        alert_messages = {
            AlertLevel.CRITICAL: "CRITICAL: Water demand critically high! Immediate action required.",
            AlertLevel.WARNING: "WARNING: Water demand is high. Monitor closely and prepare contingencies.",
            AlertLevel.ALERT: "ALERT: Water demand approaching capacity. Plan for potential restrictions.",
            AlertLevel.NORMAL: "Normal water demand levels. No immediate concerns."
        }
        
        alert = {
            'timestamp': demand_analysis['timestamp'],
            'zone': zone,
            'alert_level': alert_level.value,
            'message': alert_messages[alert_level],
            'current_utilization': demand_analysis['current_utilization_percent'],
            'forecasted_utilization': demand_analysis['forecasted_utilization_percent'],
            'demand_exceeds_supply': demand_analysis['demand_exceeds_supply']
        }
        
        # Store in history
        self.alerts_history.append(alert)
        
        return alert
    
    def suggest_rationing_plan(self, forecasted_utilization):
        """
        Suggest water rationing plan
        
        Args:
            forecasted_utilization: Forecasted utilization percentage (0-100)
            
        Returns:
            Rationing plan recommendation
        """
        if forecasted_utilization < 60:
            plan = RationingPlan.NO_RATIONING
        elif forecasted_utilization < 75:
            plan = RationingPlan.LIGHT_RATIONING
        elif forecasted_utilization < 85:
            plan = RationingPlan.MODERATE_RATIONING
        else:
            plan = RationingPlan.SEVERE_RATIONING
        
        recommendation = {
            'timestamp': datetime.now(),
            'forecasted_utilization': forecasted_utilization,
            'rationing_plan': plan.value,
            'implementation_details': self._get_rationing_details(plan)
        }
        
        return recommendation
    
    def _get_rationing_details(self, plan):
        """Get implementation details for rationing plan"""
        details = {
            RationingPlan.NO_RATIONING: {
                'reduction_percent': 0,
                'measures': "Normal operations. Continue standard water usage patterns.",
                'priority_sectors': ['Domestic', 'Industrial', 'Agricultural'],
                'emergency_actions': []
            },
            RationingPlan.LIGHT_RATIONING: {
                'reduction_percent': 10,
                'measures': "Reduce non-essential water use. Implement conservation campaigns.",
                'priority_sectors': ['Domestic', 'Industrial'],
                'emergency_actions': ['Reduce park irrigation', 'Limit car washing']
            },
            RationingPlan.MODERATE_RATIONING: {
                'reduction_percent': 20,
                'measures': "Mandatory 20% water reduction across all sectors.",
                'priority_sectors': ['Domestic'],
                'emergency_actions': ['Stop park irrigation', 'Restrict industrial use', 'Limit agricultural irrigation']
            },
            RationingPlan.SEVERE_RATIONING: {
                'reduction_percent': 30,
                'measures': "Severe rationing. Critical water conservation mandatory.",
                'priority_sectors': ['Domestic drinking and sanitation'],
                'emergency_actions': ['Emergency water imports', 'Full agricultural halt', 'Industrial shutdown', 'Public water distribution stations']
            }
        }
        
        return details.get(plan, {})
    
    def identify_priority_zones(self, zones_forecast, top_n=3):
        """
        Identify zones requiring priority attention
        
        Args:
            zones_forecast: Dictionary with zone forecasts
            top_n: Number of top zones to identify
            
        Returns:
            List of priority zones
        """
        zone_utilization = []
        
        for zone, demand in zones_forecast.items():
            utilization = (demand / self.supply_capacity) * 100
            zone_utilization.append({
                'zone': zone,
                'demand': demand,
                'utilization': utilization
            })
        
        # Sort by utilization
        priority_zones = sorted(zone_utilization, key=lambda x: x['utilization'], reverse=True)[:top_n]
        
        return priority_zones
    
    def generate_comprehensive_recommendation(self, all_zones_analysis):
        """
        Generate comprehensive decision support recommendation
        
        Args:
            all_zones_analysis: Dictionary with analysis for all zones
            
        Returns:
            Comprehensive recommendation dictionary
        """
        total_demand = sum(all_zones_analysis.values())
        avg_utilization = (total_demand / (self.supply_capacity * len(all_zones_analysis))) * 100
        
        # Identify priority zones
        priority_zones = self.identify_priority_zones(all_zones_analysis, top_n=3)
        
        # Suggest rationing
        rationing = self.suggest_rationing_plan(avg_utilization)
        
        recommendation = {
            'timestamp': datetime.now(),
            'total_demand': total_demand,
            'average_utilization': avg_utilization,
            'supply_capacity': self.supply_capacity,
            'priority_zones': priority_zones,
            'rationing_plan': rationing,
            'key_actions': self._generate_key_actions(avg_utilization),
            'expected_impact': self._calculate_expected_impact(rationing)
        }
        
        # Store in history
        self.recommendations_history.append(recommendation)
        
        return recommendation
    
    def _generate_key_actions(self, utilization):
        """Generate key actions based on utilization"""
        actions = []
        
        if utilization >= 85:
            actions.extend([
                "Activate emergency water sources",
                "Implement immediate demand reduction measures",
                "Prepare public communication for potential cuts",
                "Coordinate with neighboring regions for support"
            ])
        elif utilization >= 75:
            actions.extend([
                "Increase monitoring frequency to every 15 minutes",
                "Alert all water distribution stations",
                "Prepare contingency plans",
                "Notify major industrial consumers"
            ])
        elif utilization >= 60:
            actions.extend([
                "Conduct regular monitoring",
                "Implement water conservation campaigns",
                "Review and optimize distribution networks"
            ])
        else:
            actions.extend([
                "Continue routine operations",
                "Perform system maintenance",
                "Update infrastructure records"
            ])
        
        return actions
    
    def _calculate_expected_impact(self, rationing):
        """Calculate expected impact of rationing"""
        reduction = rationing.get('implementation_details', {}).get('reduction_percent', 0)
        
        return {
            'water_saved_percent': reduction,
            'affected_population_percent': 100 if reduction > 0 else 0,
            'duration_estimate': "Until demand drops below 70% of capacity",
            'expected_relief': f"Reduces utilization by approximately {reduction}%"
        }
    
    def export_alerts_to_dataframe(self):
        """Export alert history to DataFrame"""
        return pd.DataFrame(self.alerts_history) if self.alerts_history else pd.DataFrame()
    
    def export_recommendations_to_dataframe(self):
        """Export recommendation history to DataFrame"""
        return pd.DataFrame(self.recommendations_history) if self.recommendations_history else pd.DataFrame()
    
    def get_system_status(self):
        """Get current system status summary"""
        if not self.alerts_history:
            return {'status': 'No alerts generated yet', 'alert_count': 0}
        
        latest_alert = self.alerts_history[-1]
        
        return {
            'latest_alert': latest_alert,
            'total_alerts': len(self.alerts_history),
            'critical_alerts': sum(1 for a in self.alerts_history if a['alert_level'] == 'CRITICAL'),
            'warning_alerts': sum(1 for a in self.alerts_history if a['alert_level'] == 'WARNING')
        }
