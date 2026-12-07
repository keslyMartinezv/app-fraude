import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../../environments/environment';
import { ModelVersion, ModelTraining, MLMetrics, PredictResult } from '../models';

@Injectable({ providedIn: 'root' })
export class MlService {
  private base = `${environment.apiUrl}/ml`;
  constructor(private http: HttpClient) {}
  models(): Observable<ModelVersion[]> { return this.http.get<ModelVersion[]>(`${this.base}/models`); }
  active(): Observable<ModelVersion> { return this.http.get<ModelVersion>(`${this.base}/models/active`); }
  train(payload: { dataset_size?: number; algorithm?: string }): Observable<ModelTraining> { return this.http.post<ModelTraining>(`${this.base}/train`, payload); }
  trainings(): Observable<ModelTraining[]> { return this.http.get<ModelTraining[]>(`${this.base}/trainings`); }
  metrics(): Observable<MLMetrics> { return this.http.get<MLMetrics>(`${this.base}/metrics`); }
  predict(features: any): Observable<PredictResult> { return this.http.post<PredictResult>(`${this.base}/predict`, { features }); }
}