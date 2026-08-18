from sqlalchemy import func
from extensions import db
from models_db.user import User
from models_db.role import Role
from models_db.retention_case import RetentionCase
from models_db.system_setting import SystemSetting

def get_agent_active_cases_count(agent_id):
    return RetentionCase.query.filter(
        RetentionCase.assigned_agent_id == agent_id,
        RetentionCase.status.in_(["ASSIGNED", "CONTACTED", "FOLLOW_UP", "OFFERED", "ESCALATED"])
    ).count()

def get_max_agent_capacity():
    s = SystemSetting.query.filter_by(setting_key="max_agent_active_cases").first()
    if s:
        try:
            return int(s.setting_value)
        except (ValueError, TypeError):
            pass
    return 10

def get_available_retention_agents():
    """
    Returns list of all active Retention Agents with their tier, active cases count, and capacity.
    """
    role = Role.query.filter_by(role_name="RETENTION_AGENT").first()
    if not role:
        return []
        
    agents = User.query.filter_by(role_id=role.id, status="ACTIVE").all()
    max_cap = get_max_agent_capacity()
    
    res = []
    for ag in agents:
        active_count = get_agent_active_cases_count(ag.id)
        workload_pct = min(100.0, round((active_count / float(max_cap)) * 100, 1))
        res.append({
            "id": ag.id,
            "employee_id": ag.employee_id,
            "full_name": ag.full_name,
            "email": ag.email,
            "priority_tier": ag.priority_tier or "C",
            "active_cases": active_count,
            "max_capacity": max_cap,
            "workload_percentage": workload_pct,
            "available": active_count < max_cap
        })
    return res

def find_best_agent_for_priority(priority_level):
    """
    Smart auto-assignment algorithm matching customer priority level with agent tier & lowest workload.
    """
    agents = get_available_retention_agents()
    if not agents:
        return None, "No active retention agents available."
        
    tier_preferences = {
        "CRITICAL": ["A", "B", "C"],
        "HIGH": ["A", "B", "C"],
        "MEDIUM": ["B", "C", "A"],
        "LOW": ["C", "B", "A"]
    }
    preferred_tiers = tier_preferences.get(priority_level, ["A", "B", "C"])
    
    # Try finding in preferred tiers first
    for tier in preferred_tiers:
        matching_tier_agents = [ag for ag in agents if ag["priority_tier"] == tier and ag["available"]]
        if matching_tier_agents:
            # Pick lowest active cases
            matching_tier_agents.sort(key=lambda a: a["active_cases"])
            best = matching_tier_agents[0]
            return best, f"Assigned based on Tier {tier} compatibility and lowest active workload ({best['active_cases']}/{best['max_capacity']} cases)."
            
    # If all in preferred tiers are at capacity, check any available agent
    any_available = [ag for ag in agents if ag["available"]]
    if any_available:
        any_available.sort(key=lambda a: a["active_cases"])
        best = any_available[0]
        return best, f"Assigned to available agent {best['full_name']} with capacity {best['active_cases']}/{best['max_capacity']}."
        
    # If all agents are at 100% capacity, pick agent with fewest cases anyway
    agents.sort(key=lambda a: a["active_cases"])
    return agents[0], "Warning: All agents at or above capacity. Selected least overloaded agent."
