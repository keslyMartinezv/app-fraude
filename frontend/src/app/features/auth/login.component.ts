import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ReactiveFormsModule, FormBuilder, Validators } from '@angular/forms';
import { Router } from '@angular/router';
import { AuthService } from '../../core/auth/auth.service';

@Component({
  selector: 'app-login',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule],
  template: `
    <div class="login-page">
      <div class="login-card">
        <h1>🛡 Detección de Fraudes</h1>
        <div class="subtitle">Inicia sesión en tu cuenta</div>
        <form [formGroup]="form" (ngSubmit)="submit()">
          <label>Usuario</label>
          <input formControlName="username" placeholder="admin">
          <label>Contraseña</label>
          <input type="password" formControlName="password" placeholder="••••••••">
          <div class="error" *ngIf="error">{{error}}</div>
          <button class="primary" type="submit" [disabled]="form.invalid || loading">
            {{ loading ? 'Ingresando...' : 'Ingresar' }}
          </button>
        </form>
        <div class="muted" style="margin-top:16px;font-size:12px;text-align:center;">
          Por defecto: admin / admin123
        </div>
      </div>
    </div>
  `
})
export class LoginComponent {
  form = this.fb.group({ username: ['', Validators.required], password: ['', Validators.required] });
  loading = false;
  error = '';
  constructor(private fb: FormBuilder, private auth: AuthService, private router: Router) {}
  submit() {
    if (this.form.invalid) return;
    this.loading = true; this.error = '';
    const { username, password } = this.form.value;
    this.auth.login(username!, password!).subscribe({
      next: () => { this.loading = false; this.router.navigate(['/dashboard']); },
      error: (e) => { this.loading = false; this.error = e?.error?.detail || 'Login failed'; }
    });
  }
}