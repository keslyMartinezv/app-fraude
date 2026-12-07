import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { NgChartsModule } from 'ng2-charts';
import { ChartConfiguration, ChartData } from 'chart.js';
import { DashboardService } from '../../core/services/dashboard.service';
import { DashboardSummary, DashboardTrends } from '../../core/models';

@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [CommonModule, NgChartsModule],
  template: `
    <div class="row" style="justify-content:space-between;margin-bottom:4px;">
      <h2 style="margin:0;">Panel</h2>
      <span class="muted">Resumen de fraudes en tiempo real</span>
    </div>
    <div class="grid grid-4">
      <div class="stat-card total">
        <div class="accent-bar"></div>
        <div class="label">Total Transacciones</div>
        <div class="value">{{summary?.total_transactions ?? 0}}</div>
      </div>
      <div class="stat-card approved">
        <div class="accent-bar"></div>
        <div class="label">Aprobadas</div>
        <div class="value">{{summary?.approved ?? 0}}</div>
      </div>
      <div class="stat-card suspicious">
        <div class="accent-bar"></div>
        <div class="label">Sospechosas</div>
        <div class="value">{{summary?.suspicious ?? 0}}</div>
      </div>
      <div class="stat-card fraudulent">
        <div class="accent-bar"></div>
        <div class="label">Fraudulentas</div>
        <div class="value">{{summary?.fraudulent ?? 0}}</div>
      </div>
    </div>
    <div class="card chart-card">
      <div class="row" style="justify-content:space-between;">
        <h3 style="margin:0;">Tendencias (últimos 30 días)</h3>
        <span class="badge badge-suspicious">Riesgo: {{summary?.risk_percentage ?? 0}}%</span>
      </div>
      <div class="chart-wrap">
        <canvas baseChart [data]="trendData" [options]="lineOptions" [type]="'line'"></canvas>
      </div>
    </div>
    <div class="card" *ngIf="summary?.model_metrics">
      <h3>Model Metrics</h3>
      <div class="kpi-grid">
        <div class="kpi"><div class="kpi-label">Precisión</div><div class="kpi-value">{{summary?.model_metrics?.precision | number:'1.3-3'}}</div></div>
        <div class="kpi"><div class="kpi-label">Recall</div><div class="kpi-value">{{summary?.model_metrics?.recall | number:'1.3-3'}}</div></div>
        <div class="kpi"><div class="kpi-label">Exactitud</div><div class="kpi-value">{{summary?.model_metrics?.accuracy | number:'1.3-3'}}</div></div>
        <div class="kpi"><div class="kpi-label">F1</div><div class="kpi-value">{{summary?.model_metrics?.f1_score | number:'1.3-3'}}</div></div>
        <div class="kpi"><div class="kpi-label">FPR</div><div class="kpi-value">{{summary?.model_metrics?.false_positive_rate | number:'1.3-3'}}</div></div>
      </div>
    </div>
  `
})
export class DashboardComponent implements OnInit {
  summary?: DashboardSummary;
  trendData: ChartData<'line'> = { labels: [], datasets: [] };
  lineOptions: ChartConfiguration['options'] = { responsive: true, maintainAspectRatio: false };

  constructor(private ds: DashboardService) {}

  ngOnInit() {
    this.ds.summary().subscribe(s => this.summary = s);
    this.ds.trends(30).subscribe(t => {
      this.trendData = {
        labels: t.labels,
        datasets: [
          { label: 'Aprobadas', data: t.approved, borderColor: '#10b981', fill: false, tension: 0.3 },
          { label: 'Sospechosas', data: t.suspicious, borderColor: '#f59e0b', fill: false, tension: 0.3 },
          { label: 'Fraudulentas', data: t.fraudulent, borderColor: '#ef4444', fill: false, tension: 0.3 }
        ]
      };
    });
  }
}