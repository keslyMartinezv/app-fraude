import { Component, Input, Output, EventEmitter } from '@angular/core';
import { CommonModule } from '@angular/common';

@Component({
  selector: 'app-pagination',
  standalone: true,
  imports: [CommonModule],
  template: `
    <div class="row" style="justify-content:center;margin-top:12px;">
      <button class="secondary" [disabled]="page<=1" (click)="go(page-1)">Prev</button>
      <span class="muted">Page {{page}} of {{totalPages}} ({{total}} items)</span>
      <button class="secondary" [disabled]="page>=totalPages" (click)="go(page+1)">Next</button>
    </div>
  `
})
export class PaginationComponent {
  @Input() page = 1;
  @Input() size = 20;
  @Input() total = 0;
  @Output() pageChange = new EventEmitter<number>();

  get totalPages(): number { return Math.max(1, Math.ceil(this.total / (this.size || 1))); }
  go(p: number) { if (p >= 1 && p <= this.totalPages) this.pageChange.emit(p); }
}