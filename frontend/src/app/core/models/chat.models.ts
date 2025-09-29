/**
 * Core chat models and interfaces
 */

export interface Session {
  id: string;
  user_id?: string;
  title: string;
  created_at: string;
  updated_at: string;
  message_count: number;
}

export interface Message {
  id: string;
  session_id: string;
  role: 'user' | 'assistant' | 'system' | 'tool';
  content: string;
  created_at: string;
}

export interface ChatStreamEvent {
  type: 'text_delta' | 'tool_call_request' | 'tool_call_result' | 'done' | 'error' | 'tool_call_error';
  delta?: string;
  tool_call_id?: string;
  server?: string;
  tool?: string;
  args?: any;
  result?: any;
  error?: string;
  requires_approval?: boolean;
}

export interface ToolCall {
  id: string;
  session_id: string;
  server: string;
  tool: string;
  args: string;
  output?: string;
  approved: boolean;
  approved_by?: string;
  created_at: string;
  executed_at?: string;
  error?: string;
}

export interface MCPServer {
  name: string;
  type: string;
  enabled: boolean;
  connected: boolean;
}

export interface MCPTool {
  name: string;
  server: string;
  description: string;
  parameters: any;
}

export interface Summary {
  html: string;
  message_count: number;
}