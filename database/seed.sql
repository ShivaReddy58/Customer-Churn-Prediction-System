-- RetainIQ AI Initial Seed Data
USE retainiq_db;

-- 1. Seed Roles
INSERT INTO roles (id, role_name, role_level, description) VALUES
(1, 'SUPER_ADMIN', 1, 'Full system control, administrative features, user & role management'),
(2, 'RETENTION_MANAGER', 2, 'Team oversight, case assignment, priority queue management, analytics'),
(3, 'DATA_ANALYST', 3, 'Model training, dataset validation, evaluation metrics, feature analysis'),
(4, 'RETENTION_AGENT', 4, 'Operational case execution, customer contact, follow-ups, retention offers'),
(5, 'AUDITOR', 5, 'Read-only access to audit logs, system compliance, historical reports')
ON DUPLICATE KEY UPDATE description=VALUES(description);

-- 2. Seed Permissions
INSERT INTO permissions (id, permission_key, permission_name, description) VALUES
(1, 'MANAGE_USERS', 'Manage Users', 'Create, update, lock, and manage user accounts'),
(2, 'MANAGE_ROLES', 'Manage Roles', 'Configure roles and role permissions'),
(3, 'VIEW_ALL_CUSTOMERS', 'View All Customers', 'Access full customer database'),
(4, 'EDIT_CUSTOMERS', 'Edit Customers', 'Create and modify customer profiles'),
(5, 'RUN_PREDICTION', 'Run Prediction', 'Execute single or bulk churn predictions'),
(6, 'TRAIN_MODEL', 'Train Model', 'Train machine learning models on datasets'),
(7, 'VIEW_MODEL_METRICS', 'View Model Metrics', 'Inspect ROC-AUC, Precision, Recall, and confusion matrix'),
(8, 'CREATE_CASE', 'Create Case', 'Create new retention operational cases'),
(9, 'ASSIGN_CASE', 'Assign Case', 'Assign cases to retention agents'),
(10, 'UPDATE_CASE', 'Update Case', 'Update case status, record interactions, schedule follow-ups'),
(11, 'VIEW_REPORTS', 'View Reports', 'Export and view operational and analytical reports'),
(12, 'VIEW_AUDIT_LOGS', 'View Audit Logs', 'Inspect system security and operational audit logs'),
(13, 'MANAGE_SETTINGS', 'Manage Settings', 'Update system risk thresholds, weights, and capacities')
ON DUPLICATE KEY UPDATE permission_name=VALUES(permission_name);

-- 3. Seed Role Permissions
-- SUPER_ADMIN (Role 1): All permissions 1..13
INSERT IGNORE INTO role_permissions (role_id, permission_id) VALUES
(1, 1), (1, 2), (1, 3), (1, 4), (1, 5), (1, 6), (1, 7), (1, 8), (1, 9), (1, 10), (1, 11), (1, 12), (1, 13),
-- RETENTION_MANAGER (Role 2):
(2, 3), (2, 4), (2, 5), (2, 7), (2, 8), (2, 9), (2, 10), (2, 11), (2, 12),
-- DATA_ANALYST (Role 3):
(3, 3), (3, 5), (3, 6), (3, 7), (3, 11),
-- RETENTION_AGENT (Role 4):
(4, 3), (4, 4), (4, 5), (4, 10), (4, 11),
-- AUDITOR (Role 5):
(5, 3), (5, 7), (5, 11), (5, 12);

-- 4. Seed Departments
INSERT INTO departments (id, department_code, department_name, description) VALUES
(1, 'ADMIN', 'System Administration', 'Core system operation and administration'),
(2, 'RETENTION', 'Retention Operations', 'Customer retention and success team'),
(3, 'ANALYTICS', 'Data & AI Analytics', 'Data science and machine learning research'),
(4, 'AUDIT', 'Compliance & Audit', 'Security, risk, and compliance audit')
ON DUPLICATE KEY UPDATE department_name=VALUES(department_name);

-- 5. Seed System Settings
INSERT INTO system_settings (setting_key, setting_value, data_type, description) VALUES
('critical_risk_threshold', '0.85', 'FLOAT', 'Probability threshold for Critical Risk classification'),
('high_risk_threshold', '0.65', 'FLOAT', 'Probability threshold for High Risk classification'),
('medium_risk_threshold', '0.40', 'FLOAT', 'Probability threshold for Medium Risk classification'),
('priority_churn_weight', '0.45', 'FLOAT', 'Weight of Churn Risk in priority calculation'),
('priority_value_weight', '0.25', 'FLOAT', 'Weight of Customer Value in priority calculation'),
('priority_contract_weight', '0.10', 'FLOAT', 'Weight of Contract Type in priority calculation'),
('priority_complaint_weight', '0.10', 'FLOAT', 'Weight of Complaints in priority calculation'),
('priority_payment_weight', '0.10', 'FLOAT', 'Weight of Payment Method in priority calculation'),
('max_agent_active_cases', '10', 'INT', 'Maximum active cases assigned to an agent before warning')
ON DUPLICATE KEY UPDATE setting_value=VALUES(setting_value);

-- 6. Seed Offers
INSERT INTO offers (id, offer_code, offer_name, description, offer_type, discount_value) VALUES
(1, 'ANNUAL10', 'Annual Plan Incentive', '10% recurring discount for upgrading to an annual contract', 'DISCOUNT', 10.00),
(2, 'SUPPORT3M', 'VIP Tech Support Bundle', '3 months of premium 24/7 technical support at no extra cost', 'SERVICE', 0.00),
(3, 'LOYALTY15', 'Loyalty Retention Credit', '$15 monthly invoice credit for 12 months', 'CREDIT', 15.00)
ON DUPLICATE KEY UPDATE offer_name=VALUES(offer_name);
