import os
from typing import Optional
from langfuse import Langfuse

from src.config import get_settings

_langfuse_client: Optional[Langfuse] = None


def configure_langfuse() -> Langfuse:
    """Initialise and configure Langfuse client"""

    global _langfuse_client
    settings = get_settings()

    _langfuse_client = Langfuse(
        host=settings.langfuse_host,
        public_key=settings.langfuse_public_key or os.getenv("LANGFUSE_PUBLIC_KEY"),
        secret_key=settings.langfuse_secret_key or os.getenv("LANGFUSE_SECRET_KEY"),
    )

    return _langfuse_client


def get_langfuse() -> Optional[Langfuse]:
    """Get the Langfuse client instance"""
    return _langfuse_client


class LangfuseCallback:
    """DSPy callback for Langfuse tracing"""

    def __int__(self):
        self.langfuse = get_langfuse()

    def __call__(self, state):
        """Handle DSPy state updates"""
        if not self.langfuse:
            return
        pass
