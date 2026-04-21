#!/usr/bin/env python3
"""
Universal AI Provider - Works with ANY AI provider
Supports: OpenAI (ChatGPT), Anthropic (Claude), Azure OpenAI, Google Gemini, Local models
"""

import os
import json
from abc import ABC, abstractmethod
from typing import Dict, List, Optional

class AIProvider(ABC):
    """Base class for AI providers"""

    def _init_(self, api_key: str = None, model: str = None, **kwargs):
        self.api_key = api_key
        self.model = model
        self.kwargs = kwargs

    @abstractmethod
    def generate(self, prompt: str, system_prompt: str = None, temperature: float = 0.3, max_tokens: int = 500) -> str:
        """Generate AI response"""
        pass

    @abstractmethod
    def get_provider_name(self) -> str:
        """Return provider name"""
        pass


class OpenAIProvider(AIProvider):
    """OpenAI (ChatGPT) Provider"""

    def _init_(self, api_key: str = None, model: str = "gpt-4", **kwargs):
        super()._init_(api_key, model, **kwargs)
        try:
            from openai import OpenAI
            self.client = OpenAI(api_key=api_key)
        except ImportError:
            raise ImportError("OpenAI library not installed. Run: pip install openai")

    def generate(self, prompt: str, system_prompt: str = None, temperature: float = 0.3, max_tokens: int = 500) -> str:
        """Generate response using OpenAI"""
        messages = []

        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens
        )

        return response.choices[0].message.content

    def get_provider_name(self) -> str:
        return f"OpenAI ({self.model})"


class AnthropicProvider(AIProvider):
    """Anthropic (Claude) Provider"""

    def _init_(self, api_key: str = None, model: str = "claude-3-opus-20240229", **kwargs):
        super()._init_(api_key, model, **kwargs)
        try:
            from anthropic import Anthropic
            self.client = Anthropic(api_key=api_key)
        except ImportError:
            raise ImportError("Anthropic library not installed. Run: pip install anthropic")

    def generate(self, prompt: str, system_prompt: str = None, temperature: float = 0.3, max_tokens: int = 500) -> str:
        """Generate response using Claude"""
        message = self.client.messages.create(
            model=self.model,
            max_tokens=max_tokens,
            temperature=temperature,
            system=system_prompt or "You are a helpful assistant.",
            messages=[
                {"role": "user", "content": prompt}
            ]
        )

        return message.content[0].text

    def get_provider_name(self) -> str:
        return f"Anthropic ({self.model})"

class AzureOpenAIProvider(AIProvider):
    """Azure OpenAI Provider"""

    def generate(self, prompt: str, system_prompt: str = None, temperature: float = 0.3, max_tokens: int = 500) -> str:
        """Generate response using Azure OpenAI"""
        messages = []

        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})

        messages.append({"role": "user", "content": prompt})

        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens
        )

        return response.choices[0].message.content

    def get_provider_name(self) -> str:
        return f"Azure OpenAI ({self.model})"


class GoogleGeminiProvider(AIProvider):
    """Google Gemini Provider"""

    def _init_(self, api_key: str = None, model: str = "gemini-pro", **kwargs):
        super()._init_(api_key, model, **kwargs)
        try:
            import google.generativeai as genai
            genai.configure(api_key=api_key)
            self.client = genai.GenerativeModel(model)
        except ImportError:
            raise ImportError("Google Generative AI library not installed. Run: pip install google-generativeai")

    def generate(self, prompt: str, system_prompt: str = None, temperature: float = 0.3, max_tokens: int = 500) -> str:
        """Generate response using Gemini"""
        full_prompt = f"{system_prompt}\n\n{prompt}" if system_prompt else prompt

        response = self.client.generate_content(
            full_prompt,
            generation_config={
                "temperature": temperature,
                "max_output_tokens": max_tokens
            }
        )

        return response.text
    def get_provider_name(self) -> str:
        return f"Google Gemini ({self.model})"


class OllamaProvider(AIProvider):
    """Ollama (Local Models) Provider"""

    def _init_(self, api_key: str = None, model: str = "llama2", base_url: str = "http://localhost:11434", **kwargs):
        super()._init_(api_key, model, **kwargs)
        self.base_url = base_url
        try:
            import requests
            self.requests = requests
        except ImportError:
            raise ImportError("Requests library not installed. Run: pip install requests")

    def generate(self, prompt: str, system_prompt: str = None, temperature: float = 0.3, max_tokens: int = 500) -> str:
        """Generate response using Ollama"""
        full_prompt = f"{system_prompt}\n\n{prompt}" if system_prompt else prompt

        response = self.requests.post(
            f"{self.base_url}/api/generate",
            json={
                "model": self.model,
                "prompt": full_prompt,
                "stream": False,
                "options": {
                    "temperature": temperature,
                    "num_predict": max_tokens
                }
            }
        )

        return response.json()['response']

    def get_provider_name(self) -> str:
        return f"Ollama ({self.model})"


class FallbackProvider(AIProvider):
    """Fallback provider when no AI is available - uses rule-based analysis"""

    def generate(self, prompt: str, system_prompt: str = None, temperature: float = 0.3, max_tokens: int = 500) -> str:
        """Generate simple rule-based response"""

        # Simple keyword-based analysis
        if "summary" in prompt.lower():
            return "Test execution completed. Review failures for detailed analysis."
        elif "recommendation" in prompt.lower():
            return "1. Review failed tests\n2. Check error messages\n3. Investigate root causes"
        elif "root cause" in prompt.lower():
            return "Analyze error messages and logs to determine the root cause."
        else:
            return "Analysis not available. Please review test results manually."

    def get_provider_name(self) -> str:
        return "Fallback (Rule-based)"


class AIProviderFactory:
    """Factory to create AI providers"""

    PROVIDERS = {
        'openai': OpenAIProvider,
        'chatgpt': OpenAIProvider,  # Alias
        'anthropic': AnthropicProvider,
        'claude': AnthropicProvider,  # Alias
        'azure': AzureOpenAIProvider,
        'azure-openai': AzureOpenAIProvider,  # Alias
        'google': GoogleGeminiProvider,
        'gemini': GoogleGeminiProvider,  # Alias
        'ollama': OllamaProvider,
        'local': OllamaProvider,  # Alias
        'fallback': FallbackProvider,
        'none': FallbackProvider  # Alias
    }

    @classmethod
    def create_provider(cls, provider_type: str, api_key: str = None, model: str = None, **kwargs) -> AIProvider:
        """Create AI provider"""

        provider_class = cls.PROVIDERS.get(provider_type.lower())
        if not provider_class:
            print(f"⚠️ Unknown provider: {provider_type}. Using fallback.")
            provider_class = FallbackProvider

        try:
            # Try to create provider
            if provider_class == FallbackProvider:
                return provider_class()
            else:
                return provider_class(api_key=api_key, model=model, **kwargs)
        except Exception as e:
            print(f"⚠️ Failed to initialize {provider_type}: {str(e)}")
            print("Falling back to rule-based analysis.")
            return FallbackProvider()

    @classmethod
    def auto_detect_provider(cls) -> AIProvider:
        """Auto-detect available AI provider from environment"""

        # Check for OpenAI
        if os.getenv('OPENAI_API_KEY'):
            print("✅ Detected OpenAI API key")
            return cls.create_provider('openai', api_key=os.getenv('OPENAI_API_KEY'))

        # Check for Anthropic
        if os.getenv('ANTHROPIC_API_KEY'):
            print("✅ Detected Anthropic API key")
            return cls.create_provider('anthropic', api_key=os.getenv('ANTHROPIC_API_KEY'))

        # Check for Azure OpenAI
        if os.getenv('AZURE_OPENAI_API_KEY') and os.getenv('AZURE_OPENAI_ENDPOINT'):
            print("✅ Detected Azure OpenAI configuration")
            return cls.create_provider(
                'azure',
                api_key=os.getenv('AZURE_OPENAI_API_KEY'),
                endpoint=os.getenv('AZURE_OPENAI_ENDPOINT')
            )

        # Check for Google Gemini
        if os.getenv('GOOGLE_API_KEY'):
            print("✅ Detected Google API key")
            # ... (Logic continues for Gemini)
            if os.getenv('GOOGLE_API_KEY'):
                print("✅ Detected Google API key")
                return cls.create_provider('google', api_key=os.getenv('GOOGLE_API_KEY'))

            # Check for Ollama (local)
            try:
                import requests
                response = requests.get('http://localhost:11434/api/tags', timeout=1)
                if response.status_code == 200:
                    print("✅ Detected Ollama running locally")
                    return cls.create_provider('ollama')
            except:
                pass

            # Fallback to rule-based
            print("⚠️ No AI provider detected. Using rule-based analysis.")
            return FallbackProvider()

if __name__ == "_main_":
    import sys
    print("Testing AI Providers...")
    print("=" * 60)
    print("\n1. Auto-detecting provider...")
    provider = AIProviderFactory.auto_detect_provider()
    print(f"👉 Provider: {provider.get_provider_name()}")
    print("\n2. Testing generation...")
    response = provider.generate(
        prompt="What is 2+2?",
        system_prompt="You are a helpful assistant.",
        max_tokens=50
    )
    print(f"💬 Response: {response[:100]}...")
    print("\n" + "=" * 60)
    print("✅ Provider test complete!")



