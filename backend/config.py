"""Application configuration management."""
import os
from functools import lru_cache
from typing import List

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", case_sensitive=False, extra="ignore")

    # OpenAI Configuration
    openai_api_key: str = Field(..., description="OpenAI API key")
    openai_model: str = Field(default="gpt-4.1", description="Default OpenAI model")
    openai_reasoning_model: str = Field(default="o3-mini", description="Reasoning model for complex tasks")

    # Database Configuration
    database_url: str = Field(default="sqlite:///./chatbot.db", description="Database connection URL")

    # Application Configuration
    app_host: str = Field(default="0.0.0.0", description="Application host")
    app_port: int = Field(default=8000, description="Application port")
    app_debug: bool = Field(default=False, description="Debug mode")
    secret_key: str = Field(..., description="Secret key for JWT and session encryption")

    # CORS Configuration
    cors_origins: str = Field(default="http://localhost:4200,http://localhost:8000", description="CORS origins (comma-separated)")
    cors_allow_credentials: bool = Field(default=True, description="Allow CORS credentials")

    # Session Configuration
    session_expire_minutes: int = Field(default=60, description="Session expiration in minutes")
    max_conversation_history: int = Field(default=50, description="Maximum conversation history items")

    # File Storage
    file_storage_path: str = Field(default="./storage", description="File storage path")
    max_upload_size_mb: int = Field(default=10, description="Maximum upload size in MB")

    # MCP Servers Configuration
    excel_mcp_enabled: bool = Field(default=True, description="Enable Excel MCP server")
    excel_mcp_url: str = Field(default="http://localhost:8017/mcp", description="Excel MCP server URL")
    excel_files_path: str = Field(default="./storage/excel", description="Excel files storage path")

    blender_mcp_enabled: bool = Field(default=False, description="Enable Blender MCP server")
    blender_mcp_command: str = Field(default="python", description="Blender MCP command")
    blender_mcp_args: str = Field(default="-m,blender_mcp.server", description="Blender MCP arguments (comma-separated)")

    # Security & Governance
    require_tool_approval: bool = Field(default=True, description="Require approval for tool execution")
    enable_audit_log: bool = Field(default=True, description="Enable audit logging")
    audit_log_path: str = Field(default="./logs/audit.log", description="Audit log file path")
    rate_limit_per_minute: int = Field(default=60, description="Rate limit per minute")
    enable_dlp_filtering: bool = Field(default=False, description="Enable DLP filtering")

    # Logging
    log_level: str = Field(default="INFO", description="Logging level")
    log_file: str = Field(default="./logs/app.log", description="Log file path")

    # Performance
    stream_buffer_size: int = Field(default=1024, description="Stream buffer size")
    sse_retry_timeout: int = Field(default=3000, description="SSE retry timeout in milliseconds")
    enable_response_cache: bool = Field(default=True, description="Enable response caching")
    cache_ttl_seconds: int = Field(default=300, description="Cache TTL in seconds")

    def get_cors_origins_list(self) -> List[str]:
        """Get CORS origins as list."""
        if isinstance(self.cors_origins, str):
            return [origin.strip() for origin in self.cors_origins.split(",")]
        return self.cors_origins

    def get_blender_mcp_args_list(self) -> List[str]:
        """Get Blender MCP args as list."""
        if isinstance(self.blender_mcp_args, str):
            return [arg.strip() for arg in self.blender_mcp_args.split(",")]
        return self.blender_mcp_args

    def ensure_directories(self):
        """Create necessary directories if they don't exist."""
        directories = [
            self.file_storage_path,
            self.excel_files_path,
            os.path.dirname(self.audit_log_path),
            os.path.dirname(self.log_file),
        ]
        for directory in directories:
            os.makedirs(directory, exist_ok=True)


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    settings = Settings()
    settings.ensure_directories()
    return settings