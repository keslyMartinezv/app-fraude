# API Contracts

Base URL: `http://backend:8000/api/v1` (Docker) / `http://localhost:8000/api/v1` (local).

Auth: Bearer JWT in `Authorization` header. Login returns `{ access_token, token_type }`.

## Auth
- POST `/auth/login` { username, password } -> { access_token, token_type, user }
- POST `/auth/register` { username, email, password, role? } -> User
- GET `/auth/me` -> User

## Users
- GET `/users` -> User[] (admin)
- GET `/users/{id}` -> User
- PUT `/users/{id}` -> User
- DELETE `/users/{id}` (admin)

## Transactions
- POST `/transactions` -> Transaction (creates + triggers analysis)
- GET `/transactions?page=&size=&status=&risk_level=&search=` -> { items, total, page, size }
- GET `/transactions/{id}` -> TransactionDetail (with latest FraudAnalysis, alerts)
- GET `/transactions/{id}/history` -> FraudAnalysis[]

## Fraud Analysis
- POST `/fraud/analyze` { transaction_id } -> FraudAnalysis
- GET `/fraud/analysis/{id}` -> FraudAnalysis

## Alerts
- GET `/alerts?page=&size=&status=&severity=` -> { items, total, page, size }
- GET `/alerts/{id}` -> Alert
- PUT `/alerts/{id}` { status, assigned_to, notes } -> Alert
- GET `/alerts/transaction/{transaction_id}` -> Alert[]

## Dashboard
- GET `/dashboard/summary` -> { total_transactions, approved, suspicious, fraudulent, risk_percentage, model_metrics }
- GET `/dashboard/trends?days=30` -> { labels, approved, suspicious, fraudulent }

## ML
- GET `/ml/models` -> ModelVersion[]
- GET `/ml/models/active` -> ModelVersion
- POST `/ml/train` { dataset_size?, algorithm? } -> ModelTraining (async-ish; runs sync for prototype)
- GET `/ml/trainings` -> ModelTraining[]
- GET `/ml/metrics` -> { precision, recall, accuracy, f1_score, false_positive_rate, confusion_matrix }
- POST `/ml/predict` { features } -> { prediction, risk_score, risk_level, factors }

## Audit
- GET `/audit-logs?page=&size=` -> { items, total, page, size }

## Health
- GET `/health` -> { status }

## Common DTOs

User: { id, username, email, role, is_active, created_at }
Transaction: { id, external_transaction_id, customer_id, amount, currency, transaction_type, transaction_date, location, country, device_id, status, created_at }
FraudAnalysis: { id, transaction_id, model_version, risk_score, risk_level, prediction, analysis_details, processing_time, created_at }
Alert: { id, transaction_id, fraud_analysis_id, severity, description, status, assigned_to, created_at }
ModelVersion: { id, model_name, version, algorithm, precision, recall, accuracy, f1_score, false_positive_rate, training_date, model_path, is_active }
ModelTraining: { id, model_version_id, dataset_name, dataset_size, training_status, metrics, started_at, completed_at }
AuditLog: { id, user_id, action, entity_type, entity_id, details, created_at }

Pagination: { items, total, page, size }
