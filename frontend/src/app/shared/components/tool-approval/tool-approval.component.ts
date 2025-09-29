import { Component, Input, Output, EventEmitter } from '@angular/core';
import { CommonModule } from '@angular/common';

export interface ToolApprovalRequest {
  tool_call_id: string;
  server: string;
  tool: string;
  args: any;
}

/**
 * Component for MCP tool approval UI
 */
@Component({
  selector: 'app-tool-approval',
  standalone: true,
  imports: [CommonModule],
  template: `
    <div class="tool-approval-card">
      <div class="tool-approval-header">
        <h4>🔧 Tool Execution Request</h4>
      </div>
      <div class="tool-approval-body">
        <p><strong>Server:</strong> {{ request.server }}</p>
        <p><strong>Tool:</strong> {{ request.tool }}</p>
        <div class="args-section">
          <p><strong>Arguments:</strong></p>
          <pre>{{ formatArgs(request.args) }}</pre>
        </div>
      </div>
      <div class="tool-approval-actions">
        <button class="btn btn-success" (click)="onApprove()" [disabled]="processing">
          {{ processing ? 'Approving...' : 'Approve' }}
        </button>
        <button class="btn btn-danger" (click)="onReject()" [disabled]="processing">
          Reject
        </button>
      </div>
    </div>
  `,
  styles: [`
    .tool-approval-card {
      background: #fff3cd;
      border: 2px solid #ffc107;
      border-radius: 8px;
      padding: 15px;
      margin: 10px 0;
    }

    .tool-approval-header h4 {
      margin: 0 0 10px 0;
      color: #856404;
    }

    .tool-approval-body {
      margin: 15px 0;

      p {
        margin: 5px 0;
      }

      .args-section {
        margin-top: 10px;

        pre {
          background: white;
          padding: 10px;
          border-radius: 4px;
          border: 1px solid #ddd;
          overflow-x: auto;
          font-size: 12px;
        }
      }
    }

    .tool-approval-actions {
      display: flex;
      gap: 10px;
      justify-content: flex-end;

      button {
        min-width: 100px;
      }
    }
  `]
})
export class ToolApprovalComponent {
  @Input() request!: ToolApprovalRequest;
  @Output() approve = new EventEmitter<string>();
  @Output() reject = new EventEmitter<string>();

  processing = false;

  formatArgs(args: any): string {
    return JSON.stringify(args, null, 2);
  }

  onApprove(): void {
    this.processing = true;
    this.approve.emit(this.request.tool_call_id);
  }

  onReject(): void {
    this.reject.emit(this.request.tool_call_id);
  }
}