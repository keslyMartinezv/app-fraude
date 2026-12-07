import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { MlService } from '../../core/services/ml.service';
import { ModelVersion, ModelTraining, MLMetrics, PredictResult } from '../../core/models';

@Component({
  selector: 'app-ml-panel',
  standalone: true,
  imports: [CommonModule, FormsModule],
  template: `
    <div class="row" style="justify-content:space-between;margin-bottom:4px;">
      <h2 style="margin:0;">Machine Learning</h2>
      <span class="muted">Gestión de modelos e inferencia</span>
    </div>

    <div class="card" *ngIf="active">
      <h3>Modelo Activo</h3>
      <div class="row">
        <span class="badge badge-approved">{{active.algorithm}}</span>
        <strong>{{active.model_name}}</strong> v{{active.version}}
        <span class="muted">· Acc {{active.accuracy | number:'1.3-3'}} · F1 {{active.f1_score | number:'1.3-3'}}</span>
      </div>
    </div>

    <div class="card">
      <h3>Entrenar Nuevo Modelo</h3>
      <div class="row">
        <input type="number" [(ngModel)]="train.dataset_size" placeholder="dataset size" style="width:140px;">
        <select [(ngModel)]="train.algorithm">
          <option value="random_forest">Random Forest</option>
          <option value="gradient_boosting">Gradient Boosting</option>
          <option value="logistic_regression">Logistic Regression</option>
          <option value="isolation_forest">Isolation Forest</option>
        </select>
        <button class="primary" (click)="doTrain()" [disabled]="training">
          {{ training ? 'Entrenando...' : 'Entrenar' }}
        </button>
      </div>
    </div>

    <div class="card" style="padding:0;overflow:hidden;">
      <div style="padding:16px 20px 8px;"><h3 style="margin:0;">Modelos Registrados</h3></div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Name</th><th>Version</th><th>Algo</th><th>Prec</th><th>Recall</th><th>Acc</th><th>F1</th><th>FPR</th><th>Active</th></tr></thead>
          <tbody>
            <tr *ngFor="let m of models">
              <td><strong>{{m.model_name}}</strong></td>
              <td style="font-size:12px;">{{m.version}}</td>
              <td><span class="badge badge-low">{{m.algorithm}}</span></td>
              <td>{{m.precision | number:'1.3-3'}}</td>
              <td>{{m.recall | number:'1.3-3'}}</td>
              <td>{{m.accuracy | number:'1.3-3'}}</td>
              <td>{{m.f1_score | number:'1.3-3'}}</td>
              <td>{{m.false_positive_rate | number:'1.3-3'}}</td>
              <td>{{m.is_active ? '✅' : ''}}</td>
            </tr>
            <tr *ngIf="models.length === 0">
              <td colspan="9" style="text-align:center;color:var(--muted);padding:24px;">No hay modelos registrados</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div class="card" style="padding:0;overflow:hidden;">
      <div style="padding:16px 20px 8px;"><h3 style="margin:0;">Historial de Entrenamientos</h3></div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Dataset</th><th>Size</th><th>Status</th><th>Started</th><th>Completed</th></tr></thead>
          <tbody>
            <tr *ngFor="let t of trainings">
              <td>{{t.dataset_name}}</td>
              <td>{{t.dataset_size}}</td>
              <td><span class="badge" [ngClass]="t.training_status === 'completed' ? 'badge-approved' : 'badge-suspicious'">{{t.training_status}}</span></td>
              <td>{{t.started_at | date:'short'}}</td>
              <td>{{t.completed_at | date:'short'}}</td>
            </tr>
            <tr *ngIf="trainings.length === 0">
              <td colspan="5" style="text-align:center;color:var(--muted);padding:24px;">No hay entrenamientos</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div class="card" *ngIf="metrics">
      <h3>Métricas y Matriz de Confusión</h3>
      <div class="kpi-grid">
        <div class="kpi"><div class="kpi-label">Precision</div><div class="kpi-value">{{metrics.precision | number:'1.3-3'}}</div></div>
        <div class="kpi"><div class="kpi-label">Recall</div><div class="kpi-value">{{metrics.recall | number:'1.3-3'}}</div></div>
        <div class="kpi"><div class="kpi-label">Accuracy</div><div class="kpi-value">{{metrics.accuracy | number:'1.3-3'}}</div></div>
        <div class="kpi"><div class="kpi-label">F1 Score</div><div class="kpi-value">{{metrics.f1_score | number:'1.3-3'}}</div></div>
        <div class="kpi"><div class="kpi-label">FPR</div><div class="kpi-value">{{metrics.false_positive_rate | number:'1.3-3'}}</div></div>
      </div>
      <h4 style="margin-top:16px;">Confusion Matrix</h4>
      <table style="max-width:280px;">
        <tbody>
          <tr *ngFor="let row of metrics.confusion_matrix">
            <td *ngFor="let c of row" style="text-align:center;font-weight:600;">{{c}}</td>
          </tr>
        </tbody>
      </table>
    </div>

    <div class="card">
      <h3>Predecir</h3>
      <textarea [(ngModel)]="predictJson" rows="4" style="width:100%;font-family:monospace;font-size:13px;" placeholder='{"amount":1000,"country_risk":0.9,...}'></textarea>
      <div class="row" style="margin-top:10px;">
        <button class="primary" (click)="doPredict()">Predecir</button>
      </div>
      <div *ngIf="pred" style="margin-top:12px;padding:12px;background:var(--surface-2);border-radius:var(--radius-xs);">
        <strong>{{pred.prediction | uppercase}}</strong> · Score: {{pred.risk_score | number:'1.4-4'}} · Level: {{pred.risk_level}}
        <pre>{{pred.factors | json}}</pre>
      </div>
    </div>
  `
})
export class MlPanelComponent implements OnInit {
  models: ModelVersion[] = [];
  active?: ModelVersion;
  trainings: ModelTraining[] = [];
  metrics?: MLMetrics;
  pred?: PredictResult;
  training = false;
  train = { dataset_size: 1000, algorithm: 'random_forest' };
  predictJson = '{}';

  constructor(private ml: MlService) {}
  ngOnInit() { this.load(); }
  load() {
    this.ml.models().subscribe(m => this.models = m);
    this.ml.active().subscribe(a => this.active = a, () => {});
    this.ml.trainings().subscribe(t => this.trainings = t);
    this.ml.metrics().subscribe(m => this.metrics = m, () => {});
  }
  doTrain() {
    this.training = true;
    this.ml.train({ dataset_size: this.train.dataset_size, algorithm: this.train.algorithm }).subscribe({
      next: () => { this.training = false; this.load(); },
      error: () => { this.training = false; }
    });
  }
  doPredict() {
    let features = {};
    try { features = JSON.parse(this.predictJson); } catch {}
    this.ml.predict(features).subscribe(p => this.pred = p);
  }
}