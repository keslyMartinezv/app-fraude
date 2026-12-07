import { Injectable } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../../environments/environment';
import { AuditLog, PageResponse } from '../models';

@Injectable({ providedIn: 'root' })
export class AuditService {
  private base = `${environment.apiUrl}/audit-logs`;
  constructor(private http: HttpClient) {}
  list(params: { page?: number; size?: number } = {}): Observable<PageResponse<AuditLog>> {
    let p = new HttpParams();
    Object.entries(params).forEach(([k, v]) => { if (v !== undefined && v !== null) p = p.set(k, String(v)); });
    return this.http.get<PageResponse<AuditLog>>(this.base, { params: p });
  }
}