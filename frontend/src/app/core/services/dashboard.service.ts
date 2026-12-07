import { Injectable } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../../environments/environment';
import { DashboardSummary, DashboardTrends } from '../models';

@Injectable({ providedIn: 'root' })
export class DashboardService {
  private base = `${environment.apiUrl}/dashboard`;
  constructor(private http: HttpClient) {}
  summary(): Observable<DashboardSummary> { return this.http.get<DashboardSummary>(`${this.base}/summary`); }
  trends(days = 30): Observable<DashboardTrends> {
    const p = new HttpParams().set('days', String(days));
    return this.http.get<DashboardTrends>(`${this.base}/trends`, { params: p });
  }
}