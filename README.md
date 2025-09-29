# OpenAI MCP Chatbot

A modern chatbot application integrating OpenAI models with Model Context Protocol (MCP) for tool execution and workspace interaction.

## 🚀 Features

- **OpenAI Integration**: Chat completions, reasoning models, structured outputs
- **MCP Tool Support**: Connect to Excel and Blender MCP servers for extended functionality
- **Real-time Streaming**: Server-Sent Events (SSE) for live response streaming
- **Tool Approval System**: Granular control over tool execution with user approval
- **HTML Summaries**: Generate semantic HTML summaries of conversations
- **Modern Stack**: FastAPI backend + Angular frontend
- **Production Ready**: Docker support, structured logging, database persistence

## 📋 Prerequisites

- Python 3.11+
- Node.js 20+
- PostgreSQL 16+ (or use SQLite for development)
- OpenAI API key
- Docker & Docker Compose (optional)

## 🛠️ Installation

### Backend Setup

1. **Clone the repository**
   ```bash
   cd "c:\Progetti\MCP Test"
   ```

2. **Create virtual environment**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate  # Windows
   # source .venv/bin/activate  # Linux/Mac
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**
   ```bash
   copy .env.example .env
   # Edit .env and add your OPENAI_API_KEY
   ```

5. **Initialize database**
   ```bash
   # Database tables are created automatically on first run
   ```

6. **Run backend**
   ```bash
   uvicorn backend.main:app --reload
   # API available at http://localhost:8000
   ```

### Frontend Setup

1. **Navigate to frontend directory**
   ```bash
   cd frontend
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Run development server**
   ```bash
   npm start
   # App available at http://localhost:4200
   ```

### Docker Setup (Recommended for Production)

1. **Configure environment**
   ```bash
   copy .env.example .env
   # Add your OPENAI_API_KEY
   ```

2. **Start services**
   ```bash
   docker-compose up -d
   ```

3. **Access application**
   - Frontend: http://localhost
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

## 📁 Project Structure

```
.
├── backend/                 # FastAPI backend
│   ├── api/                # API endpoints
│   ├── models/             # Database models
│   ├── repositories/       # Data access layer
│   ├── services/           # Business logic
│   ├── config.py           # Configuration
│   ├── database.py         # Database setup
│   └── main.py             # Application entry point
├── frontend/               # Angular frontend
│   └── src/
│       └── app/
│           ├── core/       # Services and models
│           ├── features/   # Feature modules
│           └── shared/     # Shared components
├── .env.example            # Environment template
├── docker-compose.yml      # Docker orchestration
├── Dockerfile              # Backend container
├── Dockerfile.frontend     # Frontend container
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## 🔧 Configuration

### Environment Variables

Key configuration options in `.env`:

```env
# OpenAI
OPENAI_API_KEY=your_key_here
OPENAI_MODEL=gpt-4.1
OPENAI_REASONING_MODEL=o3-mini

# Database
DATABASE_URL=postgresql://user:pass@localhost:5432/chatbot_db

# Security
SECRET_KEY=your-secret-key-min-32-chars
REQUIRE_TOOL_APPROVAL=true

# MCP Servers
EXCEL_MCP_ENABLED=true
EXCEL_MCP_URL=http://localhost:8017/mcp
BLENDER_MCP_ENABLED=false
```

## 🔌 MCP Integration

### Excel MCP Server

1. Install and run [excel-mcp-server](https://github.com/modelcontextprotocol/excel-mcp-server)
2. Configure `EXCEL_MCP_URL` in `.env`
3. Enable Excel tools in the UI

### Blender MCP Server

1. Install [blender-mcp](https://github.com/modelcontextprotocol/blender-mcp)
2. Configure `BLENDER_MCP_COMMAND` and `BLENDER_MCP_ARGS` in `.env`
3. Set `BLENDER_MCP_ENABLED=true`

### Adding Custom MCP Servers

Edit `backend/services/mcp_client.py` to add new servers:

```python
self.add_server(
    MCPServerConfig(
        name="my-server",
        type="streamable-http",
        url="http://localhost:8080/mcp",
        enabled=True,
    )
)
```

## 📖 API Documentation

Once running, visit:
- Interactive API docs: http://localhost:8000/docs
- OpenAPI schema: http://localhost:8000/openapi.json

### Key Endpoints

- `POST /api/sessions` - Create conversation session
- `POST /api/chat/stream` - Stream chat with SSE
- `GET /api/mcp/servers` - List MCP servers
- `POST /api/summary` - Generate HTML summary
- `POST /api/chat/tool/approve` - Approve tool execution

## 🔒 Security Features

- **No hardcoded secrets**: All sensitive data via environment variables
- **Tool approval system**: User consent required for MCP tool execution
- **Audit logging**: All tool calls tracked with provenance
- **Input sanitization**: HTML output sanitized in frontend
- **CORS protection**: Configurable origin whitelist
- **Rate limiting**: Configurable per-minute limits

## 🧪 Development

### Code Quality

```bash
# Format Python code
ruff format .

# Lint
ruff check .

# Type checking
mypy backend/
```

### Testing

```bash
# Backend tests
pytest

# Frontend tests
cd frontend && npm test
```

## 📝 Usage Examples

### Basic Chat

```typescript
// Frontend usage
this.chatService.streamChat(sessionId, message, false, [])
  .subscribe(event => {
    if (event.type === 'text_delta') {
      // Handle text chunk
    }
  });
```

### Chat with MCP Tools

```typescript
// Enable Excel MCP
this.chatService.streamChat(sessionId, "Create a sales report", true, ['excel'])
  .subscribe(event => {
    if (event.type === 'tool_call_request') {
      // Show approval UI
    }
  });
```

### Generate Summary

```typescript
this.apiService.generateSummary(sessionId)
  .subscribe(summary => {
    // Display HTML summary
  });
```

## 🐛 Troubleshooting

### Backend won't start
- Verify Python 3.11+ is installed
- Check `.env` file exists with valid `OPENAI_API_KEY`
- Ensure database is accessible

### Frontend build errors
- Delete `node_modules` and run `npm install` again
- Verify Node.js 20+ is installed

### SSE streaming not working
- Check nginx/proxy configuration for SSE support
- Ensure `proxy_buffering off` in reverse proxy

### MCP tools not available
- Verify MCP servers are running and accessible
- Check server URLs in `.env` configuration
- Review backend logs for connection errors

## 📚 References

- [OpenAI API Documentation](https://platform.openai.com/docs)
- [Model Context Protocol](https://modelcontextprotocol.io)
- [FastAPI Documentation](https://fastapi.tiangolo.com)
- [Angular Documentation](https://angular.io/docs)

## 📄 License

This project is provided as-is for educational and development purposes.

## 🤝 Contributing

Contributions welcome! Please ensure:
- No hardcoded credentials
- Code follows project style (ruff format)
- All tests pass
- Security best practices followed