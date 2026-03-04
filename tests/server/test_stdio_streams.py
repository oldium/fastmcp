"""Test custom stdin/stdout support in run_stdio_async."""

import asyncio
from unittest.mock import AsyncMock, patch

import anyio

from fastmcp import FastMCP


class TestStdioCustomStreams:
    """Test that run_stdio_async forwards stdin/stdout to stdio_server."""

    async def test_run_stdio_forwards_custom_stdin_stdout(self):
        """Test that custom stdin/stdout are passed through to stdio_server."""
        server = FastMCP("TestServer")
        mock_stdin = AsyncMock(spec=anyio.AsyncFile)
        mock_stdout = AsyncMock(spec=anyio.AsyncFile)

        with patch("fastmcp.server.mixins.transport.stdio_server") as mock_stdio:
            mock_stdio.return_value.__aenter__ = AsyncMock(
                return_value=(AsyncMock(), AsyncMock())
            )
            mock_stdio.return_value.__aexit__ = AsyncMock()

            with patch.object(server._mcp_server, "run", new_callable=AsyncMock):
                try:
                    await asyncio.wait_for(
                        server.run_stdio_async(
                            show_banner=False,
                            stdin=mock_stdin,
                            stdout=mock_stdout,
                        ),
                        timeout=0.1,
                    )
                except asyncio.TimeoutError:
                    pass

            mock_stdio.assert_called_once_with(stdin=mock_stdin, stdout=mock_stdout)

    async def test_run_stdio_defaults_no_stdin_stdout(self):
        """Test that stdin/stdout default to None when not provided."""
        server = FastMCP("TestServer")

        with patch("fastmcp.server.mixins.transport.stdio_server") as mock_stdio:
            mock_stdio.return_value.__aenter__ = AsyncMock(
                return_value=(AsyncMock(), AsyncMock())
            )
            mock_stdio.return_value.__aexit__ = AsyncMock()

            with patch.object(server._mcp_server, "run", new_callable=AsyncMock):
                try:
                    await asyncio.wait_for(
                        server.run_stdio_async(show_banner=False),
                        timeout=0.1,
                    )
                except asyncio.TimeoutError:
                    pass

            mock_stdio.assert_called_once_with(stdin=None, stdout=None)

    async def test_run_async_forwards_stdin_stdout_to_stdio(self):
        """Test that run_async passes stdin/stdout through transport_kwargs."""
        server = FastMCP("TestServer")
        mock_stdin = AsyncMock(spec=anyio.AsyncFile)

        with patch.object(
            server, "run_stdio_async", new_callable=AsyncMock
        ) as mock_run:
            await server.run_async(transport="stdio", stdin=mock_stdin)
            mock_run.assert_called_once_with(show_banner=True, stdin=mock_stdin)
