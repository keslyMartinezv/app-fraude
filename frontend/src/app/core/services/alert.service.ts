import { Injectable } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../../environments/environment';
import { Alert, PageResponse } from '../models';

@Injectable({ providedIn: 'root' })
export class AlertService {
  private base = `${environment.apiUrl}/alerts`;
  constructor(private http: HttpClient) {}
  list(params: { page?: number; size?: number; status?: string; severity?: string } = {}): Observable<PageResponse<Alert>> {
    let p = new HttpParams();
    Object.entries(params).forEach(([k, v]) => { if (v !== undefined && v !== null && v !== '') p = p.set(k, String(v)); });
    return this.http.get<PageResponse<Alert>>(this.base, { params: p });
  }
  get(id: string): Observable<Alert> { return this.http.get<Alert>(`${this.base}/${id}`); }
  update(id: string, body: any): Observable<Alert> { return this.http.put<Alert>(`${this.base}/${id}`, body); }
  byTransaction(txId: string): Observable<Alert[]> { return this.http.get<Alert[]>(`${this.base}/transaction/${txId}`); }
}