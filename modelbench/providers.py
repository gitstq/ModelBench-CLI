#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Providers Module - AI Provider configurations and utilities
"""

import os
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from enum import Enum

from .core import ModelConfig


class ProviderType(Enum):
    """Supported AI providers"""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GOOGLE = "google"
    AZURE = "azure"
    AWS = "aws"
    LOCAL = "local"
    CUSTOM = "custom"


@dataclass
class ProviderInfo:
    """Provider information"""
    name: str
    provider_type: ProviderType
    base_url: str = ""
    api_key_env: str = ""
    default_headers: Dict[str, str] = field(default_factory=dict)
    supports_streaming: bool = True
    supports_vision: bool = False
    supports_tools: bool = False
    rate_limit_rpm: int = 0  # Requests per minute (0 = unlimited)
    rate_limit_tpm: int = 0  # Tokens per minute (0 = unlimited)


# Predefined provider configurations
PROVIDERS: Dict[str, ProviderInfo] = {
    "openai": ProviderInfo(
        name="OpenAI",
        provider_type=ProviderType.OPENAI,
        base_url="https://api.openai.com/v1",
        api_key_env="OPENAI_API_KEY",
        supports_streaming=True,
        supports_vision=True,
        supports_tools=True,
        rate_limit_rpm=500,
        rate_limit_tpm=160000
    ),
    "anthropic": ProviderInfo(
        name="Anthropic",
        provider_type=ProviderType.ANTHROPIC,
        base_url="https://api.anthropic.com/v1",
        api_key_env="ANTHROPIC_API_KEY",
        default_headers={"anthropic-version": "2023-06-01"},
        supports_streaming=True,
        supports_vision=True,
        supports_tools=True,
        rate_limit_rpm=1000,
        rate_limit_tpm=400000
    ),
    "google": ProviderInfo(
        name="Google AI",
        provider_type=ProviderType.GOOGLE,
        base_url="https://generativelanguage.googleapis.com/v1",
        api_key_env="GOOGLE_API_KEY",
        supports_streaming=True,
        supports_vision=True,
        supports_tools=False,
        rate_limit_rpm=60,
        rate_limit_tpm=1000000
    ),
    "azure": ProviderInfo(
        name="Azure OpenAI",
        provider_type=ProviderType.AZURE,
        api_key_env="AZURE_OPENAI_API_KEY",
        supports_streaming=True,
        supports_vision=True,
        supports_tools=True,
        rate_limit_rpm=500,
        rate_limit_tpm=160000
    ),
    "aws": ProviderInfo(
        name="AWS Bedrock",
        provider_type=ProviderType.AWS,
        api_key_env="AWS_ACCESS_KEY_ID",
        supports_streaming=True,
        supports_vision=True,
        supports_tools=True
    ),
    "ollama": ProviderInfo(
        name="Ollama",
        provider_type=ProviderType.LOCAL,
        base_url="http://localhost:11434/api",
        supports_streaming=True,
        supports_vision=False,
        supports_tools=False
    ),
    "lmstudio": ProviderInfo(
        name="LM Studio",
        provider_type=ProviderType.LOCAL,
        base_url="http://localhost:1234/v1",
        supports_streaming=True,
        supports_vision=False,
        supports_tools=False
    )
}

# Predefined model configurations with pricing (as of 2025)
DEFAULT_MODELS: List[ModelConfig] = [
    # OpenAI Models
    ModelConfig(
        name="gpt-4o",
        provider="openai",
        api_key_env="OPENAI_API_KEY",
        max_tokens=4096,
        cost_per_1k_input=0.0025,
        cost_per_1k_output=0.01,
        supports_streaming=True,
        supports_vision=True,
        supports_tools=True
    ),
    ModelConfig(
        name="gpt-4o-mini",
        provider="openai",
        api_key_env="OPENAI_API_KEY",
        max_tokens=4096,
        cost_per_1k_input=0.00015,
        cost_per_1k_output=0.0006,
        supports_streaming=True,
        supports_vision=True,
        supports_tools=True
    ),
    ModelConfig(
        name="gpt-4-turbo",
        provider="openai",
        api_key_env="OPENAI_API_KEY",
        max_tokens=4096,
        cost_per_1k_input=0.01,
        cost_per_1k_output=0.03,
        supports_streaming=True,
        supports_vision=True,
        supports_tools=True
    ),
    ModelConfig(
        name="gpt-3.5-turbo",
        provider="openai",
        api_key_env="OPENAI_API_KEY",
        max_tokens=4096,
        cost_per_1k_input=0.0005,
        cost_per_1k_output=0.0015,
        supports_streaming=True,
        supports_vision=False,
        supports_tools=True
    ),
    
    # Anthropic Models
    ModelConfig(
        name="claude-4-opus",
        provider="anthropic",
        api_key_env="ANTHROPIC_API_KEY",
        max_tokens=4096,
        cost_per_1k_input=0.015,
        cost_per_1k_output=0.075,
        supports_streaming=True,
        supports_vision=True,
        supports_tools=True
    ),
    ModelConfig(
        name="claude-4-sonnet",
        provider="anthropic",
        api_key_env="ANTHROPIC_API_KEY",
        max_tokens=4096,
        cost_per_1k_input=0.003,
        cost_per_1k_output=0.015,
        supports_streaming=True,
        supports_vision=True,
        supports_tools=True
    ),
    ModelConfig(
        name="claude-3.5-sonnet",
        provider="anthropic",
        api_key_env="ANTHROPIC_API_KEY",
        max_tokens=4096,
        cost_per_1k_input=0.003,
        cost_per_1k_output=0.015,
        supports_streaming=True,
        supports_vision=True,
        supports_tools=True
    ),
    ModelConfig(
        name="claude-3-haiku",
        provider="anthropic",
        api_key_env="ANTHROPIC_API_KEY",
        max_tokens=4096,
        cost_per_1k_input=0.00025,
        cost_per_1k_output=0.00125,
        supports_streaming=True,
        supports_vision=True,
        supports_tools=True
    ),
    
    # Google Models
    ModelConfig(
        name="gemini-2.5-pro",
        provider="google",
        api_key_env="GOOGLE_API_KEY",
        max_tokens=4096,
        cost_per_1k_input=0.00125,
        cost_per_1k_output=0.005,
        supports_streaming=True,
        supports_vision=True,
        supports_tools=False
    ),
    ModelConfig(
        name="gemini-2.5-flash",
        provider="google",
        api_key_env="GOOGLE_API_KEY",
        max_tokens=4096,
        cost_per_1k_input=0.000075,
        cost_per_1k_output=0.0003,
        supports_streaming=True,
        supports_vision=True,
        supports_tools=False
    ),
    
    # Local Models
    ModelConfig(
        name="llama3.1:8b",
        provider="ollama",
        base_url="http://localhost:11434/api",
        max_tokens=4096,
        cost_per_1k_input=0.0,
        cost_per_1k_output=0.0,
        supports_streaming=True,
        supports_vision=False,
        supports_tools=False
    ),
    ModelConfig(
        name="qwen2.5:7b",
        provider="ollama",
        base_url="http://localhost:11434/api",
        max_tokens=4096,
        cost_per_1k_input=0.0,
        cost_per_1k_output=0.0,
        supports_streaming=True,
        supports_vision=False,
        supports_tools=False
    ),
]


class ProviderManager:
    """
    Provider Manager - Manages AI provider configurations
    
    Features:
    - Load/save provider configurations
    - API key management
    - Model discovery
    - Rate limiting utilities
    """
    
    def __init__(self):
        self.providers: Dict[str, ProviderInfo] = PROVIDERS.copy()
        self.models: Dict[str, ModelConfig] = {}
        
        # Load default models
        for model in DEFAULT_MODELS:
            key = f"{model.provider}/{model.name}"
            self.models[key] = model
    
    def get_provider(self, provider_name: str) -> Optional[ProviderInfo]:
        """Get provider information"""
        return self.providers.get(provider_name.lower())
    
    def get_model(self, model_key: str) -> Optional[ModelConfig]:
        """Get model configuration"""
        return self.models.get(model_key)
    
    def list_providers(self) -> List[str]:
        """List all available providers"""
        return list(self.providers.keys())
    
    def list_models(self, provider: Optional[str] = None) -> List[str]:
        """List all available models"""
        if provider:
            return [k for k in self.models.keys() if k.startswith(f"{provider}/")]
        return list(self.models.keys())
    
    def add_model(self, model: ModelConfig) -> None:
        """Add a custom model configuration"""
        key = f"{model.provider}/{model.name}"
        self.models[key] = model
    
    def remove_model(self, model_key: str) -> bool:
        """Remove a model configuration"""
        if model_key in self.models:
            del self.models[model_key]
            return True
        return False
    
    def get_api_key(self, provider: str) -> Optional[str]:
        """Get API key for a provider from environment"""
        provider_info = self.get_provider(provider)
        if provider_info and provider_info.api_key_env:
            return os.environ.get(provider_info.api_key_env)
        return None
    
    def set_api_key(self, provider: str, api_key: str) -> None:
        """Set API key for a provider in environment"""
        provider_info = self.get_provider(provider)
        if provider_info and provider_info.api_key_env:
            os.environ[provider_info.api_key_env] = api_key
    
    def check_api_keys(self) -> Dict[str, bool]:
        """Check which providers have API keys configured"""
        result = {}
        for provider_name, provider_info in self.providers.items():
            if provider_info.api_key_env:
                key = os.environ.get(provider_info.api_key_env)
                result[provider_name] = bool(key and len(key) > 0)
            else:
                result[provider_name] = True  # Local providers don't need keys
        return result
    
    def get_models_by_capability(
        self,
        streaming: Optional[bool] = None,
        vision: Optional[bool] = None,
        tools: Optional[bool] = None
    ) -> List[str]:
        """Filter models by capabilities"""
        result = []
        for key, model in self.models.items():
            provider_info = self.providers.get(model.provider)
            if not provider_info:
                continue
            
            match = True
            if streaming is not None and model.supports_streaming != streaming:
                match = False
            if vision is not None and model.supports_vision != vision:
                match = False
            if tools is not None and model.supports_tools != tools:
                match = False
            
            if match:
                result.append(key)
        
        return result
    
    def get_cheapest_models(self, limit: int = 5) -> List[tuple]:
        """Get cheapest models by input cost"""
        costs = []
        for key, model in self.models.items():
            if model.cost_per_1k_input > 0:
                costs.append((key, model.cost_per_1k_input))
        
        costs.sort(key=lambda x: x[1])
        return costs[:limit]
    
    def get_fastest_models(self) -> List[str]:
        """Get models known for fast response (heuristic)"""
        fast_keywords = ['haiku', 'flash', 'mini', 'turbo', '3.5', '8b', '7b']
        result = []
        
        for key, model in self.models.items():
            if any(kw in model.name.lower() for kw in fast_keywords):
                result.append(key)
        
        return result
    
    def export_config(self) -> Dict[str, Any]:
        """Export configuration as dictionary"""
        return {
            "providers": {
                name: {
                    "name": info.name,
                    "provider_type": info.provider_type.value,
                    "base_url": info.base_url,
                    "api_key_env": info.api_key_env,
                    "supports_streaming": info.supports_streaming,
                    "supports_vision": info.supports_vision,
                    "supports_tools": info.supports_tools
                }
                for name, info in self.providers.items()
            },
            "models": {
                key: {
                    "name": model.name,
                    "provider": model.provider,
                    "api_key_env": model.api_key_env,
                    "base_url": model.base_url,
                    "max_tokens": model.max_tokens,
                    "temperature": model.temperature,
                    "cost_per_1k_input": model.cost_per_1k_input,
                    "cost_per_1k_output": model.cost_per_1k_output,
                    "supports_streaming": model.supports_streaming,
                    "supports_vision": model.supports_vision,
                    "supports_tools": model.supports_tools
                }
                for key, model in self.models.items()
            }
        }
    
    def import_config(self, config: Dict[str, Any]) -> None:
        """Import configuration from dictionary"""
        if "providers" in config:
            for name, info in config["providers"].items():
                self.providers[name] = ProviderInfo(
                    name=info["name"],
                    provider_type=ProviderType(info["provider_type"]),
                    base_url=info.get("base_url", ""),
                    api_key_env=info.get("api_key_env", ""),
                    supports_streaming=info.get("supports_streaming", True),
                    supports_vision=info.get("supports_vision", False),
                    supports_tools=info.get("supports_tools", False)
                )
        
        if "models" in config:
            for key, model in config["models"].items():
                self.models[key] = ModelConfig(**model)
