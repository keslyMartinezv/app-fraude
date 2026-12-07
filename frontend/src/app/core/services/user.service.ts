import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../../environments/environment';
import { User } from '../models';

@Injectable({ providedIn: 'root' })
export class UserService {
  private base = `${environment.apiUrl}/users`;
  constructor(private http: HttpClient) {}
  list(): Observable<User[]> { return this.http.get<User[]>(this.base); }
  get(id: string): Observable<User> { return this.http.get<User>(`${this.base}/${id}`); }
  update(id: string, body: any): Observable<User> { return this.http.put<User>(`${this.base}/${id}`, body); }
  delete(id: string): Observable<void> { return this.http.delete<void>(`${this.base}/${id}`); }
}