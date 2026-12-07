import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { AuditService } from '../../core/services/audit.service';
import { AuditLog, PageResponse } from '../../core/models';
import { PaginationComponent } from '../../shared/components/pagination/pagination.component';

@Component({
  selector: 'app-reports',
  standalone: true,
  imports: [CommonModule, PaginationComponent],
  template: `
    <div class="row" style="justify-content:space-between;margin-bottom:4px;">
      <h2 style="margin:0;">Reportes / Auditoría</h2>
      <span class="muted">{{total}} registros</span>
    </div>
    <div class="card" style="padding:0;overflow:hidden;">
      <div class="table-wrap">
        <table>
        <thead><tr><th>Fecha</th><th>Acción</th><th>Entidad</th><th>Usuario</th><th>Detalles</th></tr></thead>
        <tbody>
          <tr *ngFor="let a of items">
            <td>{{a.created_at | date:'short'}}</td>
            <td>{{a.action}}</td>
            <td>{{a.entity_type}} {{a.entity_id}}</td>
            <td>{{a.user_id}}</td>
            <td><pre style="margin:0;max-width:300px;overflow:auto">{{a.details | json}}</pre></td>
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
export class ReportsComponent implements OnInit {
  items: AuditLog[] = [];
  page = 1; size = 20; total = 0;
  constructor(private svc: AuditService) {}
  ngOnInit() { this.load(1); }
  load(p: number) {
    this.page = p;
    this.svc.list({ page: p, size: this.size }).subscribe((r: PageResponse<AuditLog>) => {
      this.items = r.items; this.total = r.total; this.page = r.page;
    });
  }
}