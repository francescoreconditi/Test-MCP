import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { Session, Message, MCPServer, MCPTool, Summary } from '../models/chat.models';

/**
 * API service for backend communication
 */
@Injectable({
  providedIn: 'root'
})
export class ApiService {
  private baseUrl = '/api';

  constructor(private http: HttpClient) {}

  // Session endpoints
  createSession(title: string = 'New Conversation', userId?: string): Observable<Session> {
    return this.http.post<Session>(`${this.baseUrl}/sessions`, { title, user_id: userId });
  }

  getSession(sessionId: string): Observable<Session> {
    return this.http.get<Session>(`${this.baseUrl}/sessions/${sessionId}`);
  }

  listSessions(userId?: string, limit: number = 50, offset: number = 0): Observable<Session[]> {
    const params: any = { limit, offset };
    if (userId) params.user_id = userId;
    return this.http.get<Session[]>(`${this.baseUrl}/sessions`, { params });
  }

  updateSessionTitle(sessionId: string, title: string): Observable<Session> {
    return this.http.patch<Session>(`${this.baseUrl}/sessions/${sessionId}/title`, null, {
      params: { title }
    });
  }

  deleteSession(sessionId: string): Observable<{ success: boolean }> {
    return this.http.delete<{ success: boolean }>(`${this.baseUrl}/sessions/${sessionId}`);
  }

  getSessionMessages(sessionId: string, limit?: number, offset: number = 0): Observable<Message[]> {
    const params: any = { offset };
    if (limit) params.limit = limit;
    return this.http.get<Message[]>(`${this.baseUrl}/sessions/${sessionId}/messages`, { params });
  }

  // MCP endpoints
  listMCPServers(): Observable<MCPServer[]> {
    return this.http.get<MCPServer[]>(`${this.baseUrl}/mcp/servers`);
  }

  listServerTools(serverName: string): Observable<MCPTool[]> {
    return this.http.get<MCPTool[]>(`${this.baseUrl}/mcp/servers/${serverName}/tools`);
  }

  connectServer(serverName: string): Observable<{ success: boolean; server: string }> {
    return this.http.post<{ success: boolean; server: string }>(
      `${this.baseUrl}/mcp/servers/${serverName}/connect`,
      {}
    );
  }

  disconnectServer(serverName: string): Observable<{ success: boolean; server: string }> {
    return this.http.post<{ success: boolean; server: string }>(
      `${this.baseUrl}/mcp/servers/${serverName}/disconnect`,
      {}
    );
  }

  // Tool approval
  approveToolCall(toolCallId: string, approvedBy: string): Observable<any> {
    return this.http.post(`${this.baseUrl}/chat/tool/approve`, {
      tool_call_id: toolCallId,
      approved_by: approvedBy
    });
  }

  // Summary generation
  generateSummary(sessionId: string, messageIds?: string[]): Observable<Summary> {
    return this.http.post<Summary>(`${this.baseUrl}/summary`, {
      session_id: sessionId,
      message_ids: messageIds
    });
  }
}