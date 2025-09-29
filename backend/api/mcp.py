"""MCP management API endpoints."""
from typing import List
from fastapi import APIRouter, Depends, HTTPException

from backend.api.schemas import MCPServerInfo, MCPToolInfo
from backend.services.mcp_client import MCPClient
from backend.api.dependencies import get_mcp_client

router = APIRouter(prefix="/api/mcp", tags=["mcp"])


@router.get("/servers", response_model=List[MCPServerInfo])
async def list_servers(mcp_client: MCPClient = Depends(get_mcp_client)):
    """List available MCP servers."""
    servers = []
    for server_name in mcp_client.get_available_servers():
        config = mcp_client.get_server_config(server_name)
        if config:
            connected = await mcp_client.health_check(server_name)
            servers.append(
                MCPServerInfo(
                    name=config.name,
                    type=config.type,
                    enabled=config.enabled,
                    connected=connected,
                )
            )
    return servers


@router.get("/servers/{server_name}/tools", response_model=List[MCPToolInfo])
async def list_server_tools(
    server_name: str,
    mcp_client: MCPClient = Depends(get_mcp_client),
):
    """List tools available from an MCP server."""
    if not await mcp_client.health_check(server_name):
        raise HTTPException(status_code=503, detail=f"Server {server_name} not connected")

    try:
        tools = await mcp_client.list_tools(server_name)
        return [
            MCPToolInfo(
                name=tool.name,
                server=tool.server,
                description=tool.description,
                parameters=tool.parameters,
            )
            for tool in tools
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/servers/{server_name}/connect")
async def connect_server(
    server_name: str,
    mcp_client: MCPClient = Depends(get_mcp_client),
):
    """Connect to an MCP server."""
    try:
        await mcp_client.connect(server_name)
        return {"success": True, "server": server_name}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/servers/{server_name}/disconnect")
async def disconnect_server(
    server_name: str,
    mcp_client: MCPClient = Depends(get_mcp_client),
):
    """Disconnect from an MCP server."""
    try:
        await mcp_client.disconnect(server_name)
        return {"success": True, "server": server_name}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))