import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ActivatedRoute } from '@angular/router';
import { TransactionService } from '../../core/services/transaction.service';
import { FraudService } from '../../core/services/fraud.service';
import { AlertService } from '../../core/services/alert.service';
import { TransactionDetail, FraudAnalysis, Alert } from '../../core/models';
import { RiskBadgeComponent } from '../../shared/components/risk-badge/risk-badge.component';

@Component({
  selector: 'app-transaction-detail',
  standalone: true,
  imports: [CommonModule, RiskBadgeComponent],
  template: `
    <div class="row" style="margin-bottom:8px;"><h2 style="margin:0;">Detalle de Transacción</h2></div>
    <div class="card" *ngIf="tx">
      <div class="grid grid-2">
        <div><span class="muted">ID Externo</span><br>{{tx.external_transaction_id}}</div>
        <div><span class="muted">Cliente</span><br>{{tx.customer_id}}</div>
        <div><span class="muted">Monto</span><br>{{tx.amount}} {{tx.currency}}</div>
        <div><span class="muted">Tipo</span><br>{{tx.transaction_type}}</div>
        <div><span class="muted">Estado</span><br><app-risk-badge [value]="tx.status" type="status"></app-risk-badge></div>
        <div><span class="muted">Fecha</span><br>{{tx.transaction_date | date:'medium'}}</div>
        <div><span class="muted">Ubicación</span><br>{{tx.location}} ({{tx.country}})</div>
        <div><span class="muted">Dispositivo</span><br>{{tx.device_id}}</div>
      </div>
      <div style="margin-top:12px;">
        <button class="primary" (click)="analyze()" [disabled]="analyzing">{{ analyzing ? 'Analizando...' : 'Ejecutar análisis' }}</button>
      </div>
    </div>

    <div class="card" *ngIf="latest">
      <h3>Último Análisis de Fraude</h3>
      <div class="grid grid-2">
        <div><span class="muted">Puntaje de riesgo</span><br>{{latest.risk_score}}</div>
        <div><span class="muted">Nivel de riesgo</span><br><app-risk-badge [value]="latest.risk_level"></app-risk-badge></div>
        <div><span class="muted">Predicción</span><br>{{latest.prediction}}</div>
        <div><span class="muted">Modelo</span><br>{{latest.model_version}}</div>
        <div><span class="muted">Procesamiento</span><br>{{latest.processing_time}} ms</div>
      </div>
      <pre *ngIf="latest.analysis_details">{{latest.analysis_details | json}}</pre>
    </div>

    <div class="card" *ngIf="alerts?.length">
      <h3>Alertas</h3>
      <table>
        <thead><tr><th>Severity</th><th>Status</th><th>Description</th><th>Created</th></tr></thead>
        <tbody>
          <tr *ngFor="let a of alerts">
            <td><app-risk-badge [value]="a.severity"></app-risk-badge></td>
            <td>{{a.status}}</td>
            <td>{{a.description}}</td>
            <td>{{a.created_at | date:'short'}}</td>
          </tr>
        </tbody>
      </table>
    </div>

    <div class="card" *ngIf="history?.length">
      <h3>Historial de Análisis</h3>
      <table>
        <thead><tr><th>Fecha</th><th>Riesgo</th><th>Puntaje</th><th>Predicción</th></tr></thead>
        <tbody>
          <tr *ngFor="let h of history">
            <td>{{h.created_at | date:'short'}}</td>
            <td><app-risk-badge [value]="h.risk_level"></app-risk-badge></td>
            <td>{{h.risk_score}}</td>
            <td>{{h.prediction}}</td>
          </tr>
        </tbody>
      </table>
    </div>
  `
})
export class TransactionDetailComponent implements OnInit {
  id = '';
  tx?: TransactionDetail;
  latest?: FraudAnalysis;
  alerts: Alert[] = [];
  history: FraudAnalysis[] = [];
  analyzing = false;

  constructor(private route: ActivatedRoute, private ts: TransactionService, private fraud: FraudService, private alertsSvc: AlertService) {}

  ngOnInit() {
    this.id = this.route.snapshot.paramMap.get('id')!;
    this.load();
  }

  load() {
    this.ts.get(this.id).subscribe(t => {
      this.tx = t;
      this.latest = t.latest_analysis || t.latest_fraud_analysis;
      this.alerts = t.alerts || [];
    });
    this.ts.history(this.id).subscribe(h => this.history = h);
    this.alertsSvc.byTransaction(this.id).subscribe(a => this.alerts = a);
  }

  analyze() {
    this.analyzing = true;
    this.fraud.analyze(this.id).subscribe({
      next: (a) => { this.latest = a; this.analyzing = false; this.load(); },
      error: () => { this.analyzing = false; }
    });
  }
}