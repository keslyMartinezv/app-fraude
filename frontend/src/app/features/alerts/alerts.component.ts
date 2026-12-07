import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { AlertService } from '../../core/services/alert.service';
import { Alert, PageResponse } from '../../core/models';
import { PaginationComponent } from '../../shared/components/pagination/pagination.component';
import { RiskBadgeComponent } from '../../shared/components/risk-badge/risk-badge.component';

@Component({
  selector: 'app-alerts',
  standalone: true,
  imports: [CommonModule, FormsModule, PaginationComponent, RiskBadgeComponent],
  template: `
    <div class="row" style="justify-content:space-between;margin-bottom:4px;">
      <h2 style="margin:0;">Alertas</h2>
      <span class="muted">{{total}} alertas</span>
    </div>
    <div class="card">
      <div class="row">
        <select [(ngModel)]="filters.status">
          <option value="">Todos los estados</option>
          <option value="open">Abierta</option>
          <option value="in_review">En revisión</option>
          <option value="resolved">Resuelta</option>
          <option value="closed">Cerrada</option>
        </select>
        <select [(ngModel)]="filters.severity">
          <option value="">Toda severidad</option>
          <option value="low">Baja</option>
          <option value="medium">Media</option>
          <option value="high">Alta</option>
          <option value="critical">Crítica</option>
        </select>
        <button class="primary" (click)="load(1)">Filtrar</button>
      </div>
    </div>
    <div class="card" style="padding:0;overflow:hidden;">
      <div class="table-wrap">
        <table>
          <thead>
            <tr><th>Severidad</th><th>Estado</th><th>Descripción</th><th>Asignado</th><th>Creada</th><th>Acción</th></tr>
          </thead>
          <tbody>
            <tr *ngFor="let a of items">
              <td><app-risk-badge [value]="a.severity"></app-risk-badge></td>
              <td>
                <select [(ngModel)]="a.status" style="padding:6px 8px;">
                  <option value="open">open</option>
                  <option value="in_review">in_review</option>
                  <option value="resolved">resolved</option>
                  <option value="closed">closed</option>
                </select>
              </td>
              <td style="max-width:320px;">{{a.description}}</td>
              <td><input [(ngModel)]="a.assigned_to" style="width:120px;padding:6px 8px;" placeholder="user id"></td>
              <td>{{a.created_at | date:'short'}}</td>
              <td><button class="secondary" (click)="save(a)" style="padding:6px 12px;">Save</button></td>
            </tr>
            <tr *ngIf="items.length === 0">
              <td colspan="6" style="text-align:center;color:var(--muted);padding:32px;">No se encontraron alertas</td>
            </tr>
          </tbody>
        </table>
      </div>
      <div style="padding:12px 16px;">
        <app-pagination [page]="page" [size]="size" [total]="total" (pageChange)="load($event)"></app-pagination>
      </div>
    </div>
  `
})
export class AlertsComponent implements OnInit {
  items: Alert[] = [];
  page = 1; size = 20; total = 0;
  filters: any = { status: '', severity: '' };

  constructor(private svc: AlertService) {}
  ngOnInit() { this.load(1); }
  load(p: number) {
    this.page = p;
    this.svc.list({ page: p, size: this.size, status: this.filters.status, severity: this.filters.severity }).subscribe((r: PageResponse<Alert>) => {
      this.items = r.items; this.total = r.total; this.page = r.page;
    });
  }
  save(a: Alert) {
    this.svc.update(a.id, { status: a.status, assigned_to: a.assigned_to, notes: '' }).subscribe(() => this.load(this.page));
  }
}