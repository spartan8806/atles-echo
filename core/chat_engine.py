"""Chat engine for ATLES-ECHO conversational interface"""
from typing import List, Optional, Dict, Any
from datetime import datetime
import json
from loguru import logger

try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    logger.warning("OpenAI not available. Install with: pip install openai")

try:
    import anthropic
    ANTHROPIC_AVAILABLE = True
except ImportError:
    ANTHROPIC_AVAILABLE = False
    logger.warning("Anthropic not available. Install with: pip install anthropic")

from backend.config import settings
from backend.models import ChatMessage, ChatRole, ContextItem


class ChatEngine:
    """
    Conversational interface for ATLES-ECHO.
    Uses LLM with context from the knowledge base.
    """
    
    def __init__(self, provider: str = None, model: str = None, api_key: str = None):
        """
        Initialize chat engine
        
        Args:
            provider: LLM provider ("openai", "anthropic", "local")
            model: Model name
            api_key: API key for the provider
        """
        self.provider = provider or settings.CHAT_MODEL_PROVIDER
        self.model = model or settings.CHAT_MODEL_NAME
        self.api_key = api_key or settings.CHAT_API_KEY
        self.system_prompt = settings.CHAT_SYSTEM_PROMPT
        self.temperature = settings.CHAT_TEMPERATURE
        self.max_tokens = settings.CHAT_MAX_TOKENS
        
        # Message history
        self.history: List[ChatMessage] = []
        
        # Initialize client
        self._init_client()
        
        logger.info(f"ChatEngine initialized (provider: {self.provider}, model: {self.model})")
    
    def _init_client(self):
        """Initialize LLM client"""
        if self.provider == "openai":
            if not OPENAI_AVAILABLE:
                raise ImportError("OpenAI not installed. Run: pip install openai")
            if not self.api_key:
                raise ValueError("OpenAI API key not set. Set CHAT_API_KEY in config or environment.")
            self.client = openai.OpenAI(api_key=self.api_key)
            
        elif self.provider == "anthropic":
            if not ANTHROPIC_AVAILABLE:
                raise ImportError("Anthropic not installed. Run: pip install anthropic")
            if not self.api_key:
                raise ValueError("Anthropic API key not set. Set CHAT_API_KEY in config or environment.")
            self.client = anthropic.Anthropic(api_key=self.api_key)
            
        elif self.provider == "local":
            # Placeholder for local models (ollama, llama.cpp, etc.)
            logger.info("Local model support not yet implemented")
            self.client = None
            
        else:
            raise ValueError(f"Unknown provider: {self.provider}")
    
    async def chat(
        self,
        message: str,
        context_items: Optional[List[ContextItem]] = None
    ) -> str:
        """
        Send a chat message and get response
        
        Args:
            message: User message
            context_items: Relevant context from knowledge base
            
        Returns:
            Assistant response
        """
        try:
            # Build context string
            context_str = ""
            if context_items:
                context_str = "\n\n=== RELEVANT CONTEXT ===\n"
                for i, item in enumerate(context_items, 1):
                    context_str += f"\n[{i}] (similarity: {item.similarity:.2f})\n"
                    context_str += f"Source: {item.source}\n"
                    context_str += f"Content: {item.content[:500]}...\n"
            
            # Add to history
            user_msg = ChatMessage(
                role=ChatRole.USER,
                content=message,
                context_used=[item.source for item in (context_items or [])]
            )
            self.history.append(user_msg)
            
            # Generate response based on provider
            if self.provider == "openai":
                response = await self._chat_openai(message, context_str)
            elif self.provider == "anthropic":
                response = await self._chat_anthropic(message, context_str)
            elif self.provider == "local":
                response = await self._chat_local(message, context_str)
            else:
                response = "Chat engine not properly configured."
            
            # Add to history
            assistant_msg = ChatMessage(
                role=ChatRole.ASSISTANT,
                content=response
            )
            self.history.append(assistant_msg)
            
            return response
            
        except Exception as e:
            logger.error(f"Chat error: {e}")
            return f"I encountered an error: {str(e)}"
    
    async def _chat_openai(self, message: str, context: str) -> str:
        """Chat using OpenAI API"""
        messages = [
            {"role": "system", "content": self.system_prompt}
        ]
        
        # Add recent history (last 10 messages)
        for msg in self.history[-10:]:
            messages.append({
                "role": msg.role.value,
                "content": msg.content
            })
        
        # Add context and current message
        user_content = message
        if context:
            user_content = f"{context}\n\n=== USER MESSAGE ===\n{message}"
        
        messages.append({"role": "user", "content": user_content})
        
        # Call API
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=self.temperature,
            max_tokens=self.max_tokens
        )
        
        return response.choices[0].message.content
    
    async def _chat_anthropic(self, message: str, context: str) -> str:
        """Chat using Anthropic API"""
        # Build message history
        messages = []
        for msg in self.history[-10:]:
            if msg.role != ChatRole.SYSTEM:
                messages.append({
                    "role": msg.role.value,
                    "content": msg.content
                })
        
        # Add context and current message
        user_content = message
        if context:
            user_content = f"{context}\n\n=== USER MESSAGE ===\n{message}"
        
        messages.append({"role": "user", "content": user_content})
        
        # Call API
        response = self.client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            temperature=self.temperature,
            system=self.system_prompt,
            messages=messages
        )
        
        return response.content[0].text
    
    async def _chat_local(self, message: str, context: str) -> str:
        """Chat using local model (placeholder)"""
        return "Local model support coming soon. Please configure an API provider."
    
    def get_history(self, limit: Optional[int] = None) -> List[ChatMessage]:
        """
        Get chat history
        
        Args:
            limit: Maximum number of messages to return
            
        Returns:
            List of chat messages
        """
        if limit:
            return self.history[-limit:]
        return self.history
    
    def clear_history(self):
        """Clear chat history"""
        self.history = []
        logger.info("Chat history cleared")
    
    async def generate_request(
        self,
        context_items: List[ContextItem],
        pattern_analysis: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Generate a proactive request/suggestion based on observed patterns
        
        Args:
            context_items: Recent context from knowledge base
            pattern_analysis: Analyzed usage patterns
            
        Returns:
            Request dictionary with type, title, description, reasoning
        """
        try:
            # Build analysis prompt
            prompt = "Based on the following recent activity and patterns, generate ONE specific, actionable suggestion or request.\n\n"
            
            if context_items:
                prompt += "=== RECENT ACTIVITY ===\n"
                for item in context_items[:5]:
                    prompt += f"- {item.source}: {item.content[:200]}...\n"
            
            if pattern_analysis:
                prompt += f"\n=== PATTERNS ===\n{json.dumps(pattern_analysis, indent=2)}\n"
            
            prompt += """
Generate a JSON response with:
{
    "type": "suggestion|question|action",
    "title": "Brief title",
    "description": "Detailed description",
    "reasoning": "Why this is relevant based on patterns"
}
"""
            
            # Get LLM response
            if self.provider == "openai":
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": self.system_prompt},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.8,
                    max_tokens=500
                )
                content = response.choices[0].message.content
                
            elif self.provider == "anthropic":
                response = self.client.messages.create(
                    model=self.model,
                    max_tokens=500,
                    temperature=0.8,
                    system=self.system_prompt,
                    messages=[{"role": "user", "content": prompt}]
                )
                content = response.content[0].text
            else:
                return None
            
            # Parse JSON response
            import re
            json_match = re.search(r'\{[\s\S]*\}', content)
            if json_match:
                request_data = json.loads(json_match.group())
                return request_data
            
            return None
            
        except Exception as e:
            logger.error(f"Error generating request: {e}")
            return None

