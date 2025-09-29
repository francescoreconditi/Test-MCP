import { Injectable, NgZone } from '@angular/core';
import { Observable } from 'rxjs';
import { ChatStreamEvent } from '../models/chat.models';

/**
 * Chat service for SSE streaming
 */
@Injectable({
  providedIn: 'root'
})
export class ChatService {
  constructor(private ngZone: NgZone) {}

  /**
   * Stream chat messages using Server-Sent Events (SSE)
   */
  streamChat(
    sessionId: string,
    message: string,
    useMcp: boolean = false,
    enabledServers: string[] = []
  ): Observable<ChatStreamEvent> {
    return new Observable((observer) => {
      // Prepare request body
      const body = {
        session_id: sessionId,
        message: message,
        use_mcp: useMcp,
        enabled_servers: enabledServers
      };

      // Create POST request to start streaming
      fetch('/api/chat/stream', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Accept': 'text/event-stream'
        },
        body: JSON.stringify(body)
      })
        .then((response) => {
          if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
          }

          const reader = response.body?.getReader();
          const decoder = new TextDecoder();

          if (!reader) {
            throw new Error('Response body reader not available');
          }

          const processStream = async () => {
            try {
              while (true) {
                const { done, value } = await reader.read();

                if (done) {
                  this.ngZone.run(() => observer.complete());
                  break;
                }

                const chunk = decoder.decode(value, { stream: true });
                const lines = chunk.split('\n');

                for (const line of lines) {
                  if (line.startsWith('data: ')) {
                    const data = line.substring(6);
                    try {
                      const event: ChatStreamEvent = JSON.parse(data);
                      this.ngZone.run(() => observer.next(event));

                      // Complete on done event
                      if (event.type === 'done') {
                        this.ngZone.run(() => observer.complete());
                        return;
                      }
                    } catch (e) {
                      console.error('Error parsing SSE data:', e, data);
                    }
                  }
                }
              }
            } catch (error) {
              this.ngZone.run(() => observer.error(error));
            }
          };

          processStream();
        })
        .catch((error) => {
          this.ngZone.run(() => observer.error(error));
        });
    });
  }
}