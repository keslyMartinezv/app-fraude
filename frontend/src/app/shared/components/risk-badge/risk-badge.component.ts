import { Component, Input } from '@angular/core';
import { CommonModule } from '@angular/common';

@Component({
  selector: 'app-risk-badge',
  standalone: true,
  imports: [CommonModule],
  template: `<span class="badge" [ngClass]="cls">{{ label }}</span>`
})
export class RiskBadgeComponent {
  @Input() value: string = '';
  @Input() type: 'risk' | 'status' = 'risk';

  get label(): string { return (this.value || '').toUpperCase(); }

  get cls(): string {
    const v = (this.value || '').toLowerCase();
    if (this.type === 'status') {
      if (v === 'approved') return 'badge-approved';
      if (v === 'suspicious') return 'badge-suspicious';
      if (v === 'fraudulent') return 'badge-fraudulent';
      return '';
    }
    if (v === 'low') return 'badge-low';
    if (v === 'medium') return 'badge-medium';
    if (v === 'high') return 'badge-high';
    if (v === 'critical') return 'badge-critical';
    // risk level may be severity-like; also handle risk levels
    if (v === 'low' || v.includes('low')) return 'badge-low';
    return '';
  }
}