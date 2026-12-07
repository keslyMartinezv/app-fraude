import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../../environments/environment';
import { FraudAnalysis } from '../models';

@Injectable({ providedIn: 'root' })
export class FraudService {
  private base = `${environment.apiUrl}/fraud`;
  constructor(private http: HttpClient) {}
  analyze(transaction_id: string): Observable<FraudAnalysis> {
    return this.http.post<FraudAnalysis>(`${this.base}/analyze`, { transaction_id });
  }
  get(id: string): Observable<FraudAnalysis> {
    return this.http.get<FraudAnalysis>(`${this.base}/analysis/${id}`);
  }
}