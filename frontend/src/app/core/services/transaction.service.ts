import { Injectable } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../../environments/environment';
import { Transaction, TransactionDetail, PageResponse, FraudAnalysis } from '../models';

@Injectable({ providedIn: 'root' })
export class TransactionService {
  private base = `${environment.apiUrl}/transactions`;
  constructor(private http: HttpClient) {}

  list(params: { page?: number; size?: number; status?: string; risk_level?: string; search?: string } = {}): Observable<PageResponse<Transaction>> {
    let p = new HttpParams();
    Object.entries(params).forEach(([k, v]) => { if (v !== undefined && v !== null && v !== '') p = p.set(k, String(v)); });
    return this.http.get<PageResponse<Transaction>>(this.base, { params: p });
  }

  get(id: string): Observable<TransactionDetail> {
    return this.http.get<TransactionDetail>(`${this.base}/${id}`);
  }

  history(id: string): Observable<FraudAnalysis[]> {
    return this.http.get<FraudAnalysis[]>(`${this.base}/${id}/history`);
  }

  create(payload: any): Observable<Transaction> {
    return this.http.post<Transaction>(this.base, payload);
  }
}