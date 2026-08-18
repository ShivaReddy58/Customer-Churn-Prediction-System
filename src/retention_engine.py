"""
Retention Action Engine & Prescriptive Analytics
Calculates customer financial risk, counterfactual scenarios, and generates automated outreach scripts.
"""

from typing import Dict, Any, List, Tuple


def calculate_customer_risk_profile(
    probability: float,
    monthly_charges: float,
    tenure: int,
    contract: str,
    payment_method: str,
    internet_service: str,
    tech_support: str,
    online_security: str
) -> Dict[str, Any]:
    """
    Calculate comprehensive customer risk indicators, financial exposure, and prescribed actions.
    """
    # 1. Determine Risk Tier
    if probability < 0.30:
        tier = "Low"
        tier_color = "#10B981"  # Mint Emerald
        badge_class = "risk-badge-low"
    elif probability < 0.65:
        tier = "Medium"
        tier_color = "#F59E0B"  # Amber Orange
        badge_class = "risk-badge-medium"
    else:
        tier = "High"
        tier_color = "#EF4444"  # Coral Crimson
        badge_class = "risk-badge-high"

    # 2. Financial Calculations (12-Month Revenue At Risk & Estimated CLV)
    annual_revenue = monthly_charges * 12
    revenue_at_risk = annual_revenue * probability
    expected_future_months = max(1, 36 - tenure) if contract == "Month-to-month" else 48
    projected_clv = monthly_charges * expected_future_months

    # 3. Dynamic Retention Recommendations
    recommendations = []
    primary_offer = "Standard Customer Appreciation"
    discount_suggested = 0.0

    if contract == "Month-to-month":
        recommendations.append({
            "title": "Upgrade to Annual Contract (Highest Impact)",
            "impact": "High (-40% to -60% Churn Risk)",
            "action": "Offer a 1-year contract lock-in with a 10% monthly discount or 2 free months of premium add-ons.",
            "icon": "📄"
        })
        primary_offer = "1-Year Contract Lock-in with 10% Loyalty Discount"
        discount_suggested = 10.0

    if payment_method == "Electronic check":
        recommendations.append({
            "title": "Migrate to Automated Autopay",
            "impact": "Medium (-20% Churn Risk)",
            "action": "Incentivize enrollment in Credit Card or Bank Autopay with a one-time $10 account credit.",
            "icon": "💳"
        })

    if internet_service == "Fiber optic" and tech_support == "No":
        recommendations.append({
            "title": "Complimentary VIP Tech Support Bundle",
            "impact": "High (-35% Churn Risk)",
            "action": "Provide 3 months of complimentary 24/7 dedicated Tech Support to eliminate setup and bandwidth friction.",
            "icon": "🛠️"
        })

    if online_security == "No" and internet_service != "No":
        recommendations.append({
            "title": "Add Cyber Security & Backup Suite",
            "impact": "Medium (-25% Churn Risk)",
            "action": "Activate free 60-day Online Security and Cloud Backup to increase product stickiness.",
            "icon": "🔒"
        })

    if tenure < 6:
        recommendations.append({
            "title": "Early Lifecycle VIP Onboarding Call",
            "impact": "High (-30% Churn Risk)",
            "action": "Schedule a dedicated 1-on-1 check-in call with a Customer Success Manager within the next 48 hours.",
            "icon": "🤝"
        })

    if not recommendations:
        recommendations.append({
            "title": "Loyalty Tier Recognition",
            "impact": "Low (Affinity boost)",
            "action": "Customer is highly stable. Send VIP loyalty badge and award 500 bonus reward points.",
            "icon": "⭐"
        })

    return {
        "tier": tier,
        "tier_color": tier_color,
        "badge_class": badge_class,
        "annual_revenue": annual_revenue,
        "revenue_at_risk": revenue_at_risk,
        "projected_clv": projected_clv,
        "recommendations": recommendations,
        "primary_offer": primary_offer,
        "discount_suggested": discount_suggested
    }


def generate_outreach_templates(
    customer_id: str,
    probability: float,
    contract: str,
    monthly_charges: float,
    primary_offer: str,
    agent_name: str = "Marcus Brody"
) -> Dict[str, str]:
    """
    Generate personalized customer outreach email and phone calling script.
    """
    discounted_price = monthly_charges * 0.90
    
    email_subject = f"Special Customer Appreciation Offer for Account {customer_id}"
    email_body = f"""Dear Valued Customer,

Thank you for choosing Telco as your trusted service partner. We deeply appreciate your continued relationship with us.

As part of our VIP Loyalty Program, we have reviewed your account ({customer_id}) and are delighted to extend an exclusive loyalty upgrade:

✨ Exclusive Offer: {primary_offer}
💵 New Monthly Rate: ${discounted_price:.2f}/mo (down from ${monthly_charges:.2f}/mo)
🎁 Added Perks: Complimentary 24/7 VIP Priority Tech Support

To activate this special rate without any setup fees or disruption, simply reply to this email or click below:
[Claim Your Exclusive Upgrade Now]

We are committed to delivering the best connectivity and support possible.

Warm regards,
{agent_name}
Customer Success & Retention Team
Telco Global Solutions
"""

    phone_script = f"""[RETENTION AGENT CALL SCRIPT - CUSTOMER {customer_id}]

1. GREETING & RAPPORT:
   "Hello! May I please speak with the primary account holder for account {customer_id}? 
    Hi, my name is {agent_name} from Telco Priority Care. I'm reaching out today to thank you 
    for your loyalty and ensure everything is running smoothly with your connection."

2. SATISFACTION CHECK:
   "How has your experience been with our internet speed and service reliability over the past few weeks?"
   (Listen actively. Note any unresolved tickets or billing concerns).

3. VALUE PROPOSITION & OFFER:
   "Because you are a valued customer, I have pre-authorized a special account optimization for you. 
    We can lower your monthly rate from ${monthly_charges:.2f} to ${discounted_price:.2f}, while locking in 
    price protection and adding free premium Tech Support ({primary_offer})."

4. CLOSE & CONFIRM:
   "I can apply this credit directly to your next billing cycle right now with your approval. Would that work for you?"
"""

    return {
        "email_subject": email_subject,
        "email_body": email_body,
        "phone_script": phone_script
    }
