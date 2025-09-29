import { Component, OnInit, OnDestroy } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Subject, takeUntil } from 'rxjs';

import { ApiService } from '../../core/services/api.service';
import { ChatService } from '../../core/services/chat.service';
import { Session, Message, MCPServer, ChatStreamEvent } from '../../core/models/chat.models';
import { HtmlPreviewComponent } from '../../shared/components/html-preview/html-preview.component';
import { ToolApprovalComponent, ToolApprovalRequest } from '../../shared/components/tool-approval/tool-approval.component';

interface DisplayMessage {
  role: 'user' | 'assistant' | 'system';
  content: string;
  isStreaming?: boolean;
}

/**
 * Main chat component
 */
@Component({
  selector: 'app-chat',
  standalone: true,
  imports: [CommonModule, FormsModule, HtmlPreviewComponent, ToolApprovalComponent],
  templateUrl: './chat.component.html',
  styleUrls: ['./chat.component.scss']
})
export class ChatComponent implements OnInit, OnDestroy {
  private destroy$ = new Subject<void>();

  // Session state
  currentSession: Session | null = null;
  messages: DisplayMessage[] = [];

  // Input state
  userInput = '';
  isStreaming = false;

  // MCP state
  useMcp = false;
  mcpServers: MCPServer[] = [];
  enabledServers: string[] = [];

  // Tool approval state
  pendingToolApprovals: ToolApprovalRequest[] = [];

  // Summary state
  showSummary = false;
  summaryHtml = '';

  // UI state
  showMcpPanel = false;

  constructor(
    private apiService: ApiService,
    private chatService: ChatService
  ) {}

  ngOnInit(): void {
    this.initializeSession();
    this.loadMCPServers();
  }

  ngOnDestroy(): void {
    this.destroy$.next();
    this.destroy$.complete();
  }

  async initializeSession(): Promise<void> {
    try {
      this.currentSession = await this.apiService.createSession('New Conversation').toPromise() as Session;
      console.log('Session created:', this.currentSession.id);
    } catch (error) {
      console.error('Failed to create session:', error);
    }
  }

  async loadMCPServers(): Promise<void> {
    try {
      this.mcpServers = await this.apiService.listMCPServers().toPromise() as MCPServer[];
      // Auto-enable connected servers
      this.enabledServers = this.mcpServers
        .filter(s => s.connected)
        .map(s => s.name);
    } catch (error) {
      console.error('Failed to load MCP servers:', error);
    }
  }

  toggleMcpServer(serverName: string): void {
    const index = this.enabledServers.indexOf(serverName);
    if (index >= 0) {
      this.enabledServers.splice(index, 1);
    } else {
      this.enabledServers.push(serverName);
    }
  }

  async sendMessage(): Promise<void> {
    if (!this.userInput.trim() || !this.currentSession || this.isStreaming) {
      return;
    }

    const message = this.userInput.trim();
    this.userInput = '';

    // Add user message to display
    this.messages.push({
      role: 'user',
      content: message
    });

    // Add placeholder for assistant response
    const assistantMessage: DisplayMessage = {
      role: 'assistant',
      content: '',
      isStreaming: true
    };
    this.messages.push(assistantMessage);

    this.isStreaming = true;

    // Stream response
    this.chatService
      .streamChat(this.currentSession.id, message, this.useMcp, this.enabledServers)
      .pipe(takeUntil(this.destroy$))
      .subscribe({
        next: (event: ChatStreamEvent) => {
          this.handleStreamEvent(event, assistantMessage);
        },
        error: (error) => {
          console.error('Stream error:', error);
          assistantMessage.content += '\n\n[Error: Failed to get response]';
          assistantMessage.isStreaming = false;
          this.isStreaming = false;
        },
        complete: () => {
          assistantMessage.isStreaming = false;
          this.isStreaming = false;
        }
      });
  }

  private handleStreamEvent(event: ChatStreamEvent, assistantMessage: DisplayMessage): void {
    switch (event.type) {
      case 'text_delta':
        if (event.delta) {
          assistantMessage.content += event.delta;
        }
        break;

      case 'tool_call_request':
        if (event.requires_approval && event.tool_call_id) {
          this.pendingToolApprovals.push({
            tool_call_id: event.tool_call_id,
            server: event.server!,
            tool: event.tool!,
            args: event.args!
          });
        }
        break;

      case 'tool_call_result':
        assistantMessage.content += `\n\n[Tool ${event.tool} executed successfully]`;
        break;

      case 'tool_call_error':
        assistantMessage.content += `\n\n[Tool execution failed: ${event.error}]`;
        break;

      case 'error':
        assistantMessage.content += `\n\n[Error: ${event.error}]`;
        break;

      case 'done':
        // Stream complete
        break;
    }
  }

  async approveToolCall(toolCallId: string): Promise<void> {
    try {
      await this.apiService.approveToolCall(toolCallId, 'user').toPromise();
      this.pendingToolApprovals = this.pendingToolApprovals.filter(
        r => r.tool_call_id !== toolCallId
      );
    } catch (error) {
      console.error('Failed to approve tool:', error);
    }
  }

  rejectToolCall(toolCallId: string): void {
    this.pendingToolApprovals = this.pendingToolApprovals.filter(
      r => r.tool_call_id !== toolCallId
    );
  }

  async generateSummary(): Promise<void> {
    if (!this.currentSession) return;

    try {
      const summary = await this.apiService.generateSummary(this.currentSession.id).toPromise();
      if (summary) {
        this.summaryHtml = summary.html;
        this.showSummary = true;
      }
    } catch (error) {
      console.error('Failed to generate summary:', error);
    }
  }

  onKeyPress(event: KeyboardEvent): void {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault();
      this.sendMessage();
    }
  }
}