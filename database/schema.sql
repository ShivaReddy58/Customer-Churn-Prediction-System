-- RetainIQ AI Database Schema
-- Target Database: MySQL 8.0+

CREATE DATABASE IF NOT EXISTS retainiq_db
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

USE retainiq_db;

-- 1. Roles Table
CREATE TABLE IF NOT EXISTS roles (
    id INT AUTO_INCREMENT PRIMARY KEY,
    role_name VARCHAR(50) NOT NULL UNIQUE,
    role_level INT NOT NULL UNIQUE,
    description TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 2. Permissions Table
CREATE TABLE IF NOT EXISTS permissions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    permission_key VARCHAR(100) NOT NULL UNIQUE,
    permission_name VARCHAR(100) NOT NULL,
    description TEXT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 3. Role Permissions Table
CREATE TABLE IF NOT EXISTS role_permissions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    role_id INT NOT NULL,
    permission_id INT NOT NULL,
    FOREIGN KEY (role_id) REFERENCES roles(id) ON DELETE CASCADE,
    FOREIGN KEY (permission_id) REFERENCES permissions(id) ON DELETE CASCADE,
    UNIQUE KEY uk_role_permission (role_id, permission_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 4. Departments Table
CREATE TABLE IF NOT EXISTS departments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    department_code VARCHAR(20) NOT NULL UNIQUE,
    department_name VARCHAR(100) NOT NULL,
    description TEXT,
    status VARCHAR(20) DEFAULT 'ACTIVE',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 5. Users Table
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    employee_id VARCHAR(50) NOT NULL UNIQUE,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role_id INT NOT NULL,
    department_id INT,
    priority_tier VARCHAR(10) DEFAULT NULL,
    status VARCHAR(20) DEFAULT 'ACTIVE',
    failed_login_attempts INT DEFAULT 0,
    last_login DATETIME DEFAULT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (role_id) REFERENCES roles(id),
    FOREIGN KEY (department_id) REFERENCES departments(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 6. Customers Table
CREATE TABLE IF NOT EXISTS customers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id VARCHAR(50) NOT NULL UNIQUE,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(100),
    phone VARCHAR(30),
    
    gender VARCHAR(20) DEFAULT 'Male',
    senior_citizen INT DEFAULT 0,
    partner VARCHAR(10) DEFAULT 'No',
    dependents VARCHAR(10) DEFAULT 'No',
    tenure INT DEFAULT 0,
    
    phone_service VARCHAR(10) DEFAULT 'Yes',
    multiple_lines VARCHAR(30) DEFAULT 'No',
    internet_service VARCHAR(30) DEFAULT 'DSL',
    online_security VARCHAR(30) DEFAULT 'No',
    online_backup VARCHAR(30) DEFAULT 'No',
    device_protection VARCHAR(30) DEFAULT 'No',
    tech_support VARCHAR(30) DEFAULT 'No',
    streaming_tv VARCHAR(30) DEFAULT 'No',
    streaming_movies VARCHAR(30) DEFAULT 'No',
    
    contract VARCHAR(30) DEFAULT 'Month-to-month',
    paperless_billing VARCHAR(10) DEFAULT 'Yes',
    payment_method VARCHAR(50) DEFAULT 'Electronic check',
    
    monthly_charges DECIMAL(10, 2) DEFAULT 0.00,
    total_charges DECIMAL(10, 2) DEFAULT 0.00,
    
    complaints_last_90_days INT DEFAULT 0,
    customer_value_score INT DEFAULT 50,
    customer_status VARCHAR(20) DEFAULT 'ACTIVE',
    
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_customer_id (customer_id),
    INDEX idx_customer_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 7. Model Versions Table
CREATE TABLE IF NOT EXISTS model_versions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    version_name VARCHAR(50) NOT NULL UNIQUE,
    algorithm VARCHAR(100) NOT NULL,
    model_path VARCHAR(255) NOT NULL,
    accuracy DECIMAL(5, 4) DEFAULT 0.0000,
    precision_score DECIMAL(5, 4) DEFAULT 0.0000,
    recall_score DECIMAL(5, 4) DEFAULT 0.0000,
    f1_score DECIMAL(5, 4) DEFAULT 0.0000,
    roc_auc DECIMAL(5, 4) DEFAULT 0.0000,
    training_rows INT DEFAULT 0,
    training_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT FALSE,
    created_by INT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 8. Predictions Table
CREATE TABLE IF NOT EXISTS predictions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT NOT NULL,
    model_version_id INT,
    churn_probability DECIMAL(5, 4) NOT NULL,
    predicted_class VARCHAR(20) NOT NULL,
    risk_level VARCHAR(20) NOT NULL,
    priority_score INT NOT NULL,
    priority_level VARCHAR(20) NOT NULL,
    customer_value_score INT NOT NULL,
    recommended_contact_window VARCHAR(50),
    created_by INT,
    predicted_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE CASCADE,
    FOREIGN KEY (model_version_id) REFERENCES model_versions(id) ON DELETE SET NULL,
    FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE SET NULL,
    INDEX idx_pred_customer (customer_id),
    INDEX idx_pred_risk (risk_level),
    INDEX idx_pred_priority (priority_level),
    INDEX idx_pred_date (predicted_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 9. Prediction Factors Table
CREATE TABLE IF NOT EXISTS prediction_factors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    prediction_id INT NOT NULL,
    factor_name VARCHAR(100) NOT NULL,
    factor_value VARCHAR(100),
    influence_score DECIMAL(5, 2) DEFAULT 0.00,
    influence_level VARCHAR(20) DEFAULT 'MEDIUM',
    direction VARCHAR(30) DEFAULT 'INCREASES_RISK',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (prediction_id) REFERENCES predictions(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 10. Dataset Uploads Table
CREATE TABLE IF NOT EXISTS dataset_uploads (
    id INT AUTO_INCREMENT PRIMARY KEY,
    original_filename VARCHAR(255) NOT NULL,
    stored_filename VARCHAR(255) NOT NULL,
    file_path VARCHAR(255) NOT NULL,
    file_size INT DEFAULT 0,
    total_rows INT DEFAULT 0,
    valid_rows INT DEFAULT 0,
    invalid_rows INT DEFAULT 0,
    missing_values INT DEFAULT 0,
    duplicate_rows INT DEFAULT 0,
    status VARCHAR(30) DEFAULT 'UPLOADED',
    uploaded_by INT,
    uploaded_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (uploaded_by) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 11. Retention Cases Table
CREATE TABLE IF NOT EXISTS retention_cases (
    id INT AUTO_INCREMENT PRIMARY KEY,
    case_number VARCHAR(50) NOT NULL UNIQUE,
    customer_id INT NOT NULL,
    prediction_id INT,
    assigned_agent_id INT,
    assigned_by INT,
    priority_level VARCHAR(20) DEFAULT 'MEDIUM',
    priority_score INT DEFAULT 50,
    status VARCHAR(30) DEFAULT 'NEW',
    opened_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    due_at DATETIME,
    closed_at DATETIME,
    resolution VARCHAR(50),
    resolution_notes TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE CASCADE,
    FOREIGN KEY (prediction_id) REFERENCES predictions(id) ON DELETE SET NULL,
    FOREIGN KEY (assigned_agent_id) REFERENCES users(id) ON DELETE SET NULL,
    FOREIGN KEY (assigned_by) REFERENCES users(id) ON DELETE SET NULL,
    INDEX idx_case_number (case_number),
    INDEX idx_case_status (status),
    INDEX idx_case_agent (assigned_agent_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 12. Case Assignments History Table
CREATE TABLE IF NOT EXISTS case_assignments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    case_id INT NOT NULL,
    agent_id INT NOT NULL,
    assigned_by INT NOT NULL,
    assignment_reason TEXT,
    assigned_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    unassigned_at DATETIME,
    active BOOLEAN DEFAULT TRUE,
    FOREIGN KEY (case_id) REFERENCES retention_cases(id) ON DELETE CASCADE,
    FOREIGN KEY (agent_id) REFERENCES users(id),
    FOREIGN KEY (assigned_by) REFERENCES users(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 13. Interactions Table
CREATE TABLE IF NOT EXISTS interactions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    case_id INT NOT NULL,
    customer_id INT NOT NULL,
    agent_id INT NOT NULL,
    contact_method VARCHAR(30) NOT NULL,
    customer_response VARCHAR(50) NOT NULL,
    notes TEXT,
    interaction_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (case_id) REFERENCES retention_cases(id) ON DELETE CASCADE,
    FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE CASCADE,
    FOREIGN KEY (agent_id) REFERENCES users(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 14. Follow-ups Table
CREATE TABLE IF NOT EXISTS follow_ups (
    id INT AUTO_INCREMENT PRIMARY KEY,
    case_id INT NOT NULL,
    customer_id INT NOT NULL,
    assigned_user_id INT NOT NULL,
    reason VARCHAR(255) NOT NULL,
    scheduled_at DATETIME NOT NULL,
    status VARCHAR(30) DEFAULT 'SCHEDULED',
    completed_at DATETIME,
    notes TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (case_id) REFERENCES retention_cases(id) ON DELETE CASCADE,
    FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE CASCADE,
    FOREIGN KEY (assigned_user_id) REFERENCES users(id),
    INDEX idx_followup_scheduled (scheduled_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 15. Offers Table
CREATE TABLE IF NOT EXISTS offers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    offer_code VARCHAR(50) NOT NULL UNIQUE,
    offer_name VARCHAR(100) NOT NULL,
    description TEXT,
    offer_type VARCHAR(50) NOT NULL,
    discount_value DECIMAL(10, 2) DEFAULT 0.00,
    status VARCHAR(20) DEFAULT 'ACTIVE',
    created_by INT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 16. Customer Offers Table
CREATE TABLE IF NOT EXISTS customer_offers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    case_id INT NOT NULL,
    customer_id INT NOT NULL,
    offer_id INT NOT NULL,
    offered_by INT NOT NULL,
    offered_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(30) DEFAULT 'OFFERED',
    customer_response VARCHAR(50),
    responded_at DATETIME,
    FOREIGN KEY (case_id) REFERENCES retention_cases(id) ON DELETE CASCADE,
    FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE CASCADE,
    FOREIGN KEY (offer_id) REFERENCES offers(id),
    FOREIGN KEY (offered_by) REFERENCES users(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 17. Notifications Table
CREATE TABLE IF NOT EXISTS notifications (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    title VARCHAR(150) NOT NULL,
    message TEXT NOT NULL,
    notification_type VARCHAR(50) NOT NULL,
    entity_type VARCHAR(50),
    entity_id INT,
    is_read BOOLEAN DEFAULT FALSE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    read_at DATETIME,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_notif_user (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 18. Audit Logs Table
CREATE TABLE IF NOT EXISTS audit_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    action VARCHAR(100) NOT NULL,
    module VARCHAR(50) NOT NULL,
    entity_type VARCHAR(50),
    entity_id INT,
    old_value JSON,
    new_value JSON,
    ip_address VARCHAR(45),
    user_agent VARCHAR(255),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,
    INDEX idx_audit_created (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 19. System Settings Table
CREATE TABLE IF NOT EXISTS system_settings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    setting_key VARCHAR(100) NOT NULL UNIQUE,
    setting_value VARCHAR(255) NOT NULL,
    data_type VARCHAR(30) DEFAULT 'STRING',
    description TEXT,
    updated_by INT,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (updated_by) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
