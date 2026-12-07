# Data Model

PostgreSQL. UUID primary keys. Timestamps UTC. Amounts Numeric(18,2).

## Entities

### users
- id UUID PK
- username VARCHAR(50) UNIQUE NOT NULL
- email VARCHAR(255) UNIQUE NOT NULL
- password_hash VARCHAR(255) NOT NULL
- role VARCHAR(20) NOT NULL (admin/analyst/viewer)
- is_active BOOLEAN DEFAULT true
- created_at TIMESTAMPTZ DEFAULT now()

### transactions
- id UUID PK
- external_transaction_id VARCHAR(100) UNIQUE NOT NULL
- customer_id VARCHAR(100) NOT NULL
- amount NUMERIC(18,2) NOT NULL
- currency VARCHAR(3) DEFAULT 'USD'
- transaction_type VARCHAR(30) NOT NULL
- transaction_date TIMESTAMPTZ NOT NULL
- location VARCHAR(255)
- country VARCHAR(2)
- device_id VARCHAR(100)
- status VARCHAR(20) DEFAULT 'pending' (pending/approved/suspicious/fraudulent)
- created_at TIMESTAMPTZ DEFAULT now()
Indexes: customer_id, transaction_date, status, external_transaction_id.

### fraud_analyses
- id UUID PK
- transaction_id UUID FK transactions.id
- model_version VARCHAR(50) NOT NULL
- risk_score NUMERIC(5,4) NOT NULL
- risk_level VARCHAR(20) NOT NULL
- prediction VARCHAR(20) NOT NULL
- analysis_details JSONB
- processing_time_ms INTEGER
- created_at TIMESTAMPTZ DEFAULT now()
Index: transaction_id, created_at.

### alerts
- id UUID PK
- transaction_id UUID FK transactions.id
- fraud_analysis_id UUID FK fraud_analyses.id
- severity VARCHAR(20) NOT NULL (low/medium/high/critical)
- description TEXT
- status VARCHAR(20) DEFAULT 'open' (open/in_review/resolved/closed)
- assigned_to UUID FK users.id NULL
- created_at TIMESTAMPTZ DEFAULT now()
Index: status, severity, created_at.

### model_versions
- id UUID PK
- model_name VARCHAR(100) NOT NULL
- version VARCHAR(50) NOT NULL
- algorithm VARCHAR(50) NOT NULL
- precision NUMERIC(5,4)
- recall NUMERIC(5,4)
- accuracy NUMERIC(5,4)
- f1_score NUMERIC(5,4)
- false_positive_rate NUMERIC(5,4)
- training_date TIMESTAMPTZ
- model_path VARCHAR(500)
- is_active BOOLEAN DEFAULT false
- UNIQUE(model_name, version)

### model_trainings
- id UUID PK
- model_version_id UUID FK model_versions.id
- dataset_name VARCHAR(100)
- dataset_size INTEGER
- training_status VARCHAR(20) DEFAULT 'pending'
- metrics JSONB
- started_at TIMESTAMPTZ
- completed_at TIMESTAMPTZ

### audit_logs
- id UUID PK
- user_id UUID FK users.id NULL
- action VARCHAR(100) NOT NULL
- entity_type VARCHAR(50)
- entity_id UUID
- details JSONB
- created_at TIMESTAMPTZ DEFAULT now()
Index: user_id, created_at, entity_type.

## Relationships
- Transaction 1..* FraudAnalysis
- Transaction 1..* Alert
- FraudAnalysis 1..1 Alert (optional)
- ModelVersion 1..* ModelTraining
- User 1..* AuditLog
- Alert assigned_to -> User
