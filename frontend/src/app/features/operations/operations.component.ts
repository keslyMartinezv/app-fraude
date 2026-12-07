import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { TransactionService } from '../../core/services/transaction.service';
import { Transaction, PageResponse } from '../../core/models';
import { PaginationComponent } from '../../shared/components/pagination/pagination.component';
import { RiskBadgeComponent } from '../../shared/components/risk-badge/risk-badge.component';

@Component({
  selector: 'app-operations',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterLink, PaginationComponent, RiskBadgeComponent],
  template: `
    <div class="row" style="justify-content:space-between;margin-bottom:4px;">
      <h2 style="margin:0;">Operaciones</h2>
      <span class="muted">{{total}} transacciones</span>
    </div>

    <div class="card">
      <div class="row" style="justify-content:space-between;">
        <h3 style="margin:0;">Nueva transacción</h3>
        <button class="secondary" (click)="showForm = !showForm">{{ showForm ? 'Ocultar' : 'Mostrar formulario' }}</button>
      </div>
      <div *ngIf="showForm" style="margin-top:12px;">
        <div class="grid grid-2">
          <div>
            <label class="muted" style="font-size:12px;">ID Externo</label>
            <input [(ngModel)]="newTx.external_transaction_id" style="width:100%;" placeholder="EXT-001">
          </div>
          <div>
            <label class="muted" style="font-size:12px;">Cliente</label>
            <input [(ngModel)]="newTx.customer_id" style="width:100%;" placeholder="CUST-001">
          </div>
          <div>
            <label class="muted" style="font-size:12px;">Monto</label>
            <input type="number" [(ngModel)]="newTx.amount" style="width:100%;" placeholder="100.00">
          </div>
          <div>
            <label class="muted" style="font-size:12px;">Moneda</label>
            <select [(ngModel)]="newTx.currency" style="width:100%;">
              <option value="USD">USD - Dólar estadounidense</option>
              <option value="CLP">CLP - Peso chileno</option>
            </select>
          </div>
          <div>
            <label class="muted" style="font-size:12px;">Tipo de operación</label>
            <select [(ngModel)]="newTx.transaction_type" style="width:100%;">
              <option value="purchase">Compra</option>
              <option value="payment">Pago</option>
              <option value="withdrawal">Retiro</option>
              <option value="transfer">Transferencia</option>
              <option value="wire_transfer">Transferencia bancaria</option>
              <option value="deposit">Depósito</option>
              <option value="online_payment">Pago en línea</option>
            </select>
          </div>
          <div>
            <label class="muted" style="font-size:12px;">País</label>
            <select [(ngModel)]="newTx.country" style="width:100%;">
              <option value="US">US - Estados Unidos</option>
              <option value="GB">GB - Reino Unido</option>
              <option value="DE">DE - Alemania</option>
              <option value="FR">FR - Francia</option>
              <option value="BR">BR - Brasil</option>
              <option value="MX">MX - México</option>
              <option value="RU">RU - Rusia (alto riesgo)</option>
              <option value="NG">NG - Nigeria (alto riesgo)</option>
              <option value="VE">VE - Venezuela (alto riesgo)</option>
            </select>
          </div>
          <div>
            <label class="muted" style="font-size:12px;">Dispositivo</label>
            <input [(ngModel)]="newTx.device_id" style="width:100%;" placeholder="dev_001">
          </div>
          <div>
            <label class="muted" style="font-size:12px;">Ubicación</label>
            <input [(ngModel)]="newTx.location" style="width:100%;" placeholder="online / branch">
          </div>
        </div>
        <div class="row" style="margin-top:12px;">
          <button class="primary" (click)="createTx()" [disabled]="creating">
            {{ creating ? 'Creando...' : 'Crear transacción' }}
          </button>
          <span class="error" *ngIf="createError">{{createError}}</span>
          <span class="success" *ngIf="createSuccess">{{createSuccess}}</span>
        </div>
        <div class="muted" style="margin-top:8px;font-size:12px;">
          💡 Para generar una transacción <strong>fraudulenta</strong>: usa un cliente con historial previo, monto muy alto, país de alto riesgo (RU, NG, VE) y dispositivo nuevo.
        </div>
      </div>
    </div>

    <div class="card">
      <div class="row">
        <input [(ngModel)]="filters.search" placeholder="Buscar por ID o cliente..." style="flex:1;min-width:200px;">
        <select [(ngModel)]="filters.status">
          <option value="">Todos los estados</option>
          <option value="pending">Pendiente</option>
          <option value="approved">Aprobada</option>
          <option value="suspicious">Sospechosa</option>
          <option value="fraudulent">Fraudulenta</option>
        </select>
        <select [(ngModel)]="filters.risk_level">
          <option value="">Todo el riesgo</option>
          <option value="low">Bajo</option>
          <option value="medium">Medio</option>
          <option value="high">Alto</option>
          <option value="critical">Crítico</option>
        </select>
        <button class="primary" (click)="load(1)">Filtrar</button>
      </div>
    </div>
    <div class="card" style="padding:0;overflow:hidden;">
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>ID Externo</th><th>Cliente</th><th>Monto</th><th>Tipo</th><th>Estado</th><th>Fecha</th><th></th>
            </tr>
          </thead>
          <tbody>
            <tr *ngFor="let t of items">
              <td><strong>{{t.external_transaction_id}}</strong></td>
              <td>{{t.customer_id}}</td>
              <td>{{t.amount}} {{t.currency}}</td>
              <td>{{t.transaction_type}}</td>
              <td><app-risk-badge [value]="t.status" type="status"></app-risk-badge></td>
              <td>{{t.transaction_date | date:'short'}}</td>
              <td><a [routerLink]="['/operations', t.id]">Ver →</a></td>
            </tr>
            <tr *ngIf="items.length === 0">
              <td colspan="7" style="text-align:center;color:var(--muted);padding:32px;">No se encontraron transacciones</td>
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
export class OperationsComponent implements OnInit {
  items: Transaction[] = [];
  page = 1; size = 20; total = 0;
  filters: any = { search: '', status: '', risk_level: '' };
  showForm = false;
  creating = false;
  createError = '';
  createSuccess = '';
  newTx: any = {
    external_transaction_id: '',
    customer_id: '',
    amount: 100,
    currency: 'USD',
    transaction_type: 'purchase',
    country: 'US',
    device_id: '',
    location: 'online'
  };

  constructor(private ts: TransactionService) {}
  ngOnInit() { this.load(1); }
  load(p: number) {
    this.page = p;
    this.ts.list({ page: p, size: this.size, status: this.filters.status, risk_level: this.filters.risk_level, search: this.filters.search }).subscribe((r: PageResponse<Transaction>) => {
      this.items = r.items; this.total = r.total; this.page = r.page;
    });
  }
  createTx() {
    this.creating = true; this.createError = ''; this.createSuccess = '';
    if (!this.newTx.external_transaction_id || !this.newTx.customer_id) {
      this.createError = 'ID externo y cliente son requeridos';
      this.creating = false;
      return;
    }
    const payload: any = {
      external_transaction_id: this.newTx.external_transaction_id,
      customer_id: this.newTx.customer_id,
      amount: this.newTx.amount,
      currency: this.newTx.currency,
      transaction_type: this.newTx.transaction_type,
      transaction_date: new Date().toISOString(),
      country: this.newTx.country,
      device_id: this.newTx.device_id || null,
      location: this.newTx.location || null
    };
    this.ts.create(payload).subscribe({
      next: (tx: any) => {
        this.creating = false;
        this.createSuccess = `Transacción creada: ${tx.status.toUpperCase()} (riesgo ${tx.status})`;
        this.load(1);
      },
      error: (e: any) => {
        this.creating = false;
        this.createError = e?.error?.detail || 'Error al crear transacción';
      }
    });
  }
}