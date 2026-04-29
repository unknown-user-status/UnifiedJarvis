"""UnifiedJarvis Web UI

Provides a simple web interface for interacting with UnifiedJarvis.
"""

from .web_server import WebServer, create_web_server, WebServerConfig

__all__ = ["WebServer", "create_web_server", "WebServerConfig"]
