from datetime import datetime, timedelta
from sqlalchemy import desc, asc, or_
from extensions import db
from models_db.retention_case import RetentionCase, CaseAssignment
from models_db.customer import Customer
from models_db.prediction import Prediction
from models_db.user import User
from models_db.interaction import Interaction
from models_db.followup import FollowUp
from models_db.offer import Offer, CustomerOffer
from services.audit_service import log_audit_event
from services.notification_service import create_notification
from services.assignment_service import find_best_agent_for_priority

VALID_STATUSES = [
    "NEW", "ASSIGNED", "CONTACTED", "FOLLOW_UP", "OFFERED",
    "RETAINED", "CHURNED", "ESCALATED", "CLOSED"
]

def generate_case_number():
    count = RetentionCase.query.count() + 1
    return f"CASE-{count:06d}"

def create_retention_case(customer_id_or_code, prediction_id=None, user_id=None):
    """
    Creates a new retention case for an at-risk customer.
    Avoids duplicate active open cases for the same customer.
    """
    if str(customer_id_or_code).isdigit():
        customer = Customer.query.get(int(customer_id_or_code))
    else:
        customer = Customer.query.filter_by(customer_id=str(customer_id_or_code)).first()
        
    if not customer:
        raise ValueError("Customer not found.")
        
    # Check for existing open case
    existing_case = RetentionCase.query.filter(
        RetentionCase.customer_id == customer.id,
        RetentionCase.status.notin_(["RETAINED", "CHURNED", "CLOSED"])
    ).first()
    if existing_case:
        return existing_case, False # return existing, not created
        
    # Find latest prediction if not given
    if not prediction_id:
        latest_pred = Prediction.query.filter_by(customer_id=customer.id).order_by(desc(Prediction.predicted_at)).first()
        if latest_pred:
            prediction_id = latest_pred.id
            priority_score = latest_pred.priority_score
            priority_level = latest_pred.priority_level
        else:
            priority_score = 50
            priority_level = "MEDIUM"
    else:
        pred = Prediction.query.get(prediction_id)
        if pred:
            priority_score = pred.priority_score
            priority_level = pred.priority_level
        else:
            priority_score = 50
            priority_level = "MEDIUM"
            
    due_delta = 1 if priority_level == "CRITICAL" else (2 if priority_level == "HIGH" else 5)
    due_at = datetime.utcnow() + timedelta(days=due_delta)
    
    case_num = generate_case_number()
    new_case = RetentionCase(
        case_number=case_num,
        customer_id=customer.id,
        prediction_id=prediction_id,
        assigned_by=user_id,
        priority_level=priority_level,
        priority_score=priority_score,
        status="NEW",
        opened_at=datetime.utcnow(),
        due_at=due_at
    )
    
    db.session.add(new_case)
    db.session.commit()
    
    log_audit_event(
        "CASE_CREATED",
        "CASES",
        "RetentionCase",
        new_case.id,
        None,
        new_case.to_dict(),
        user_id=user_id
    )
    return new_case, True

def assign_case_to_agent(case_id, agent_id, assigned_by_user_id, assignment_reason="Manual Manager Assignment"):
    case = RetentionCase.query.get(case_id)
    if not case:
        raise ValueError("Case not found.")
        
    agent = User.query.get(agent_id)
    if not agent or agent.status != "ACTIVE":
        raise ValueError("Target agent is inactive or does not exist.")
        
    role_name = agent.role_rel.role_name if agent.role_rel else ""
    if role_name != "RETENTION_AGENT":
        raise ValueError("Case can only be assigned to a user with RETENTION_AGENT role.")
        
    old_val = case.to_dict()
    
    # Deactivate previous active assignment history
    CaseAssignment.query.filter_by(case_id=case.id, active=True).update({
        CaseAssignment.active: False,
        CaseAssignment.unassigned_at: datetime.utcnow()
    })
    
    # Add new assignment history
    assignment_hist = CaseAssignment(
        case_id=case.id,
        agent_id=agent.id,
        assigned_by=assigned_by_user_id,
        assignment_reason=assignment_reason,
        assigned_at=datetime.utcnow(),
        active=True
    )
    db.session.add(assignment_hist)
    
    # Update case
    case.assigned_agent_id = agent.id
    case.assigned_by = assigned_by_user_id
    if case.status == "NEW":
        case.status = "ASSIGNED"
        
    db.session.commit()
    
    # Create notification for the agent
    create_notification(
        user_id=agent.id,
        title=f"New Retention Case Assigned: {case.case_number}",
        message=f"Customer {case.customer.full_name} ({case.priority_level} Priority) has been assigned to you.",
        notification_type="CASE_ASSIGNED",
        entity_type="RetentionCase",
        entity_id=case.id
    )
    
    log_audit_event(
        "CASE_ASSIGNED",
        "CASES",
        "RetentionCase",
        case.id,
        old_val,
        case.to_dict(),
        user_id=assigned_by_user_id
    )
    return case

def auto_assign_case(case_id, assigned_by_user_id):
    case = RetentionCase.query.get(case_id)
    if not case:
        raise ValueError("Case not found.")
        
    agent_info, reason = find_best_agent_for_priority(case.priority_level)
    if not agent_info:
        raise ValueError(reason)
        
    return assign_case_to_agent(case_id, agent_info["id"], assigned_by_user_id, assignment_reason=reason)

def add_case_interaction(case_id, agent_id, contact_method, customer_response, notes):
    case = RetentionCase.query.get(case_id)
    if not case:
        raise ValueError("Case not found.")
        
    valid_methods = ["PHONE", "EMAIL", "SMS", "SUPPORT_TICKET", "OTHER"]
    if contact_method not in valid_methods:
        contact_method = "PHONE"
        
    interaction = Interaction(
        case_id=case.id,
        customer_id=case.customer_id,
        agent_id=agent_id,
        contact_method=contact_method,
        customer_response=customer_response,
        notes=notes,
        interaction_at=datetime.utcnow()
    )
    db.session.add(interaction)
    
    # Auto progress status if NEW or ASSIGNED
    if case.status in ("NEW", "ASSIGNED"):
        case.status = "CONTACTED"
        
    if customer_response == "OFFER_ACCEPTED":
        case.status = "OFFERED"
    elif customer_response == "FOLLOW_UP_REQUIRED":
        case.status = "FOLLOW_UP"
    elif customer_response == "CHURNED":
        case.status = "CHURNED"
        case.closed_at = datetime.utcnow()
        case.resolution = "CHURNED"
        case.resolution_notes = notes
        case.customer.customer_status = "CHURNED"
        
    db.session.commit()
    
    log_audit_event(
        "INTERACTION_CREATED",
        "INTERACTIONS",
        "Interaction",
        interaction.id,
        None,
        interaction.to_dict(),
        user_id=agent_id
    )
    return interaction

def schedule_case_followup(case_id, customer_id, user_id, reason, scheduled_at, notes=None):
    case = RetentionCase.query.get(case_id)
    if not case:
        raise ValueError("Case not found.")
        
    if isinstance(scheduled_at, str):
        try:
            scheduled_at = datetime.fromisoformat(scheduled_at.replace("Z", "+00:00"))
        except Exception:
            scheduled_at = datetime.utcnow() + timedelta(days=1)
            
    followup = FollowUp(
        case_id=case.id,
        customer_id=customer_id or case.customer_id,
        assigned_user_id=user_id,
        reason=reason,
        scheduled_at=scheduled_at,
        status="SCHEDULED",
        notes=notes
    )
    db.session.add(followup)
    
    case.status = "FOLLOW_UP"
    db.session.commit()
    
    log_audit_event(
        "FOLLOWUP_CREATED",
        "FOLLOWUPS",
        "FollowUp",
        followup.id,
        None,
        followup.to_dict(),
        user_id=user_id
    )
    return followup

def complete_case_followup(followup_id, user_id, notes=None):
    followup = FollowUp.query.get(followup_id)
    if not followup:
        raise ValueError("FollowUp not found.")
        
    followup.status = "COMPLETED"
    followup.completed_at = datetime.utcnow()
    if notes:
        followup.notes = f"{followup.notes or ''}\n[Completion Note]: {notes}".strip()
        
    db.session.commit()
    log_audit_event(
        "FOLLOWUP_COMPLETED",
        "FOLLOWUPS",
        "FollowUp",
        followup.id,
        None,
        followup.to_dict(),
        user_id=user_id
    )
    return followup

def close_retention_case(case_id, resolution, resolution_notes, user_id):
    """
    Closes retention case with outcome (RETAINED, CHURNED, ESCALATED, CLOSED).
    """
    case = RetentionCase.query.get(case_id)
    if not case:
        raise ValueError("Case not found.")
        
    old_val = case.to_dict()
    case.status = resolution
    case.resolution = resolution
    case.resolution_notes = resolution_notes
    case.closed_at = datetime.utcnow()
    
    # Update customer status
    if resolution == "RETAINED":
        case.customer.customer_status = "RETAINED"
    elif resolution == "CHURNED":
        case.customer.customer_status = "CHURNED"
        
    db.session.commit()
    log_audit_event(
        "CASE_CLOSED",
        "CASES",
        "RetentionCase",
        case.id,
        old_val,
        case.to_dict(),
        user_id=user_id
    )
    return case
