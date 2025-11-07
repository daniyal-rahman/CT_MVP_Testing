# Purpose: LLM provider clients
# CRITICAL: Handle rate limits, retries, errors consistently
# Updated for GPT-5-mini with reasoning_effort and verbosity parameters

import openai
from typing import Dict, Any, Optional
from ..config import settings

class LLMProvider:
    """Base class for LLM providers"""
    
    def __init__(self):
        self.provider_name = "base"
    
    def complete(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.0,
        max_tokens: int = 4000,
        response_format: Optional[Dict] = None,
        reasoning_effort: Optional[str] = None,
        verbosity: Optional[str] = None
    ) -> str:
        """Generate completion"""
        raise NotImplementedError

class OpenAIProvider(LLMProvider):
    """OpenAI GPT-5-mini provider"""
    
    def __init__(self):
        super().__init__()
        self.provider_name = "openai"
        self.client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = "gpt-5-mini"  # Using GPT-5-mini as specified
    
    def complete(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.0,
        max_tokens: int = 4000,
        response_format: Optional[Dict] = None,
        reasoning_effort: Optional[str] = "medium",  # GPT-5-mini specific: minimal, low, medium, high
        verbosity: Optional[str] = "medium"  # GPT-5-mini specific: low, medium, high
    ) -> str:
        """Generate completion with GPT-5-mini"""
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        kwargs = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        
        # Add GPT-5-mini specific parameters
        if reasoning_effort:
            kwargs["reasoning_effort"] = reasoning_effort
        if verbosity:
            kwargs["verbosity"] = verbosity
        
        # Add JSON mode if requested
        if response_format:
            kwargs["response_format"] = response_format
        
        try:
            response = self.client.chat.completions.create(**kwargs)
            return response.choices[0].message.content or ""
            
        except Exception as e:
            raise RuntimeError(f"OpenAI API error: {e}")

def get_llm_provider(provider_name: Optional[str] = None) -> LLMProvider:
    """Factory function to get LLM provider"""
    name = provider_name or settings.DEFAULT_LLM_PROVIDER
    
    if name == "openai":
        return OpenAIProvider()
    else:
        raise ValueError(f"Unknown provider: {name}")

