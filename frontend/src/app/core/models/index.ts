export interface User {
  id: string;
  username: string;
  email: string;
  role: string;
  is_active: boolean;
  created_at: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user?: User;
}

export interface Transaction {
  id: string;
  external_transaction_id: string;
  customer_id: string;
  amount: number;
  currency: string;
  transaction_type: string;
  transaction_date: string;
  location?: string;
  country?: string;
  device_id?: string;
  status: string;
  created_at: string;
}

export interface FraudAnalysis {
  id: string;
  transaction_id: string;
  model_version: string;
  risk_score: number;
  risk_level: string;
  prediction: string;
  analysis_details?: any;
  processing_time?: number;
  created_at: string;
}

export interface TransactionDetail extends Transaction {
  latest_analysis?: FraudAnalysis;
  latest_fraud_analysis?: FraudAnalysis;
  analyses?: FraudAnalysis[];
  alerts?: Alert[];
}

export interface Alert {
  id: string;
  transaction_id: string;
  fraud_analysis_id?: string;
  severity: string;
  description?: string;
  status: string;
  assigned_to?: string;
  created_at: string;
}

export interface PageResponse<T> {
  items: T[];
  total: number;
  page: number;
  size: number;
}

export interface ModelVersion {
  id: string;
  model_name: string;
  version: string;
  algorithm: string;
  precision?: number;
  recall?: number;
  accuracy?: number;
  f1_score?: number;
  false_positive_rate?: number;
  training_date?: string;
  model_path?: string;
  is_active: boolean;
}

export interface ModelTraining {
  id: string;
  model_version_id?: string;
  dataset_name?: string;
  dataset_size?: number;
  training_status: string;
  metrics?: any;
  started_at?: string;
  completed_at?: string;
}

export interface DashboardSummary {
  total_transactions: number;
  approved: number;
  suspicious: number;
  fraudulent: number;
  risk_percentage: number;
  model_metrics?: any;
}

export interface DashboardTrends {
  labels: string[];
  approved: number[];
  suspicious: number[];
  fraudulent: number[];
}

export interface MLMetrics {
  precision: number;
  recall: number;
  accuracy: number;
  f1_score: number;
  false_positive_rate: number;
  confusion_matrix: number[][];
}

export interface PredictResult {
  prediction: string;
  risk_score: number;
  risk_level: string;
  factors?: any;
}

export interface AuditLog {
  id: string;
  user_id?: string;
  action: string;
  entity_type?: string;
  entity_id?: string;
  details?: any;
  created_at: string;
}