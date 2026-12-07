import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterLink, RouterLinkActive, RouterOutlet } from '@angular/router';
import { AuthService } from '../../../core/auth/auth.service';

@Component({
  selector: 'app-layout',
  standalone: true,
  imports: [CommonModule, RouterLink, RouterLinkActive, RouterOutlet],
  template: `
    <div class="navbar">
      <span class="brand">🛡 Detección de Fraudes</span>
      <a routerLink="/dashboard" routerLinkActive="active">Panel</a>
      <a routerLink="/operations" routerLinkActive="active">Operaciones</a>
      <a routerLink="/alerts" routerLinkActive="active">Alertas</a>
      <a routerLink="/ml" routerLinkActive="active">ML</a>
      <a routerLink="/reports" routerLinkActive="active">Reportes</a>
      <span class="spacer"></span>
      <span class="user-chip">👤 {{auth.currentUser?.username}} · {{auth.currentUser?.role}}</span>
      <button class="logout" (click)="logout()">Cerrar sesión</button>
    </div>
    <div class="container">
      <router-outlet></router-outlet>
    </div>
  `
})
export class LayoutComponent {
  constructor(public auth: AuthService) {}
  logout() { this.auth.logout(); window.location.href = '/login'; }
}