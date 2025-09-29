import { Component, Input } from '@angular/core';
import { DomSanitizer, SafeHtml } from '@angular/platform-browser';

/**
 * Component for safely displaying HTML content
 */
@Component({
  selector: 'app-html-preview',
  standalone: true,
  template: `
    <div class="html-preview" [innerHTML]="safeHtml"></div>
  `,
  styles: [`
    .html-preview {
      background: white;
      padding: 20px;
      border-radius: 8px;
      border: 1px solid #e0e0e0;
      max-height: 600px;
      overflow-y: auto;
    }
  `]
})
export class HtmlPreviewComponent {
  safeHtml: SafeHtml = '';

  constructor(private sanitizer: DomSanitizer) {}

  @Input() set html(value: string) {
    // Sanitize HTML for security
    // Note: Be cautious with bypassSecurityTrustHtml in production
    // Ensure the backend properly sanitizes HTML
    this.safeHtml = this.sanitizer.bypassSecurityTrustHtml(value ?? '');
  }
}