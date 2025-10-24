"""
Chatbot API Client for querying conversation data.
Supports multiple chatbot APIs including OpenAI, Anthropic, and others.
"""

import json
import requests
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from abc import ABC, abstractmethod
import time


@dataclass
class QueryResult:
    """Result from a chatbot API query."""
    query: str
    response: str
    relevant_conversations: List[str]
    confidence_score: Optional[float] = None
    processing_time: Optional[float] = None


class ChatbotAPIClient(ABC):
    """Abstract base class for chatbot API clients."""
    
    @abstractmethod
    def query(self, prompt: str, conversations_text: str) -> str:
        """Send a query to the chatbot API."""
        pass


class OpenAIChatClient(ChatbotAPIClient):
    """OpenAI API client for GPT models."""
    
    def __init__(self, api_key: str, model: str = "gpt-3.5-turbo", verbose: bool = False):
        self.api_key = api_key
        self.model = model
        self.verbose = verbose
        self.base_url = "https://api.openai.com/v1/chat/completions"
    
    def query(self, prompt: str, conversations_text: str) -> str:
        """Query OpenAI API with conversation analysis prompt."""
        
        system_message = """You are an expert conversation analyzer. Your task is to analyze ChatGPT conversation data and answer queries about the content. 

When analyzing conversations, you should:
1. Identify relevant conversations based on the query
2. Provide specific examples and quotes when possible
3. Be concise but comprehensive in your analysis
4. If no relevant conversations are found, clearly state that

The conversation data is provided in the format:
Conversation ID: [id]
Title: [title]
Messages: [role]: [content]
"""
        
        user_message = f"""Please analyze the following ChatGPT conversation data and answer this query: "{prompt}"

Conversation Data:
{conversations_text}

Please provide a detailed analysis including:
- Which conversations are relevant to the query
- Key points or themes found
- Specific quotes or examples if applicable
- Summary of findings"""
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_message},
                {"role": "user", "content": user_message}
            ],
            "temperature": 0.1,
            "max_tokens": 2000
        }
        
        try:
            if self.verbose:
                print(f"Sending query to OpenAI API (model: {self.model})")
            
            response = requests.post(self.base_url, headers=headers, json=data, timeout=60)
            response.raise_for_status()
            
            result = response.json()
            return result['choices'][0]['message']['content']
            
        except requests.exceptions.RequestException as e:
            raise RuntimeError(f"OpenAI API request failed: {e}")
        except KeyError as e:
            raise RuntimeError(f"Unexpected OpenAI API response format: {e}")


class AnthropicChatClient(ChatbotAPIClient):
    """Anthropic Claude API client."""
    
    def __init__(self, api_key: str, model: str = "claude-3-sonnet-20240229", verbose: bool = False):
        self.api_key = api_key
        self.model = model
        self.verbose = verbose
        self.base_url = "https://api.anthropic.com/v1/messages"
    
    def query(self, prompt: str, conversations_text: str) -> str:
        """Query Anthropic API with conversation analysis prompt."""
        
        user_message = f"""I need you to analyze ChatGPT conversation data and answer this query: "{prompt}"

Please analyze the following conversation data and provide insights:

{conversations_text}

Please provide:
1. Which conversations are relevant to the query
2. Key themes or topics found
3. Specific examples or quotes if applicable  
4. Summary of your findings

Be thorough but concise in your analysis."""
        
        headers = {
            "x-api-key": self.api_key,
            "Content-Type": "application/json",
            "anthropic-version": "2023-06-01"
        }
        
        data = {
            "model": self.model,
            "max_tokens": 2000,
            "messages": [
                {"role": "user", "content": user_message}
            ]
        }
        
        try:
            if self.verbose:
                print(f"Sending query to Anthropic API (model: {self.model})")
            
            response = requests.post(self.base_url, headers=headers, json=data, timeout=60)
            response.raise_for_status()
            
            result = response.json()
            return result['content'][0]['text']
            
        except requests.exceptions.RequestException as e:
            raise RuntimeError(f"Anthropic API request failed: {e}")
        except KeyError as e:
            raise RuntimeError(f"Unexpected Anthropic API response format: {e}")


class LocalLLMClient(ChatbotAPIClient):
    """Client for local LLM APIs (e.g., Ollama, LocalAI)."""
    
    def __init__(self, base_url: str, model: str, verbose: bool = False):
        self.base_url = base_url.rstrip('/')
        self.model = model
        self.verbose = verbose
    
    def query(self, prompt: str, conversations_text: str) -> str:
        """Query local LLM API."""
        
        full_prompt = f"""Analyze the following ChatGPT conversation data and answer this query: "{prompt}"

Conversation Data:
{conversations_text}

Please provide a detailed analysis including which conversations are relevant and key findings."""
        
        # Try different endpoint formats for common local LLM APIs
        endpoints = [
            f"{self.base_url}/api/generate",  # Ollama
            f"{self.base_url}/v1/completions",  # LocalAI/OpenAI-compatible
            f"{self.base_url}/generate"  # Generic
        ]
        
        for endpoint in endpoints:
            try:
                if self.verbose:
                    print(f"Trying endpoint: {endpoint}")
                
                # Try Ollama format first
                if "api/generate" in endpoint:
                    data = {
                        "model": self.model,
                        "prompt": full_prompt,
                        "stream": False
                    }
                else:
                    # OpenAI-compatible format
                    data = {
                        "model": self.model,
                        "prompt": full_prompt,
                        "max_tokens": 2000,
                        "temperature": 0.1
                    }
                
                response = requests.post(endpoint, json=data, timeout=120)
                
                if response.status_code == 200:
                    result = response.json()
                    
                    # Handle different response formats
                    if 'response' in result:  # Ollama format
                        return result['response']
                    elif 'choices' in result:  # OpenAI format
                        return result['choices'][0]['text']
                    elif 'text' in result:  # Generic format
                        return result['text']
                
            except Exception as e:
                if self.verbose:
                    print(f"Endpoint {endpoint} failed: {e}")
                continue
        
        raise RuntimeError("Could not connect to local LLM API")


class ChatbotQueryEngine:
    """Main engine for querying conversations using chatbot APIs."""
    
    def __init__(self, config: Dict[str, Any], verbose: bool = False):
        self.config = config
        self.verbose = verbose
        self.client = self._initialize_client()
    
    def _initialize_client(self) -> ChatbotAPIClient:
        """Initialize the appropriate chatbot client based on configuration."""
        
        api_type = self.config.get('api_type', 'openai').lower()
        
        if api_type == 'openai':
            return OpenAIChatClient(
                api_key=self.config['api_key'],
                model=self.config.get('model', 'gpt-3.5-turbo'),
                verbose=self.verbose
            )
        elif api_type == 'anthropic':
            return AnthropicChatClient(
                api_key=self.config['api_key'],
                model=self.config.get('model', 'claude-3-sonnet-20240229'),
                verbose=self.verbose
            )
        elif api_type == 'local':
            return LocalLLMClient(
                base_url=self.config['base_url'],
                model=self.config.get('model', 'llama2'),
                verbose=self.verbose
            )
        else:
            raise ValueError(f"Unsupported API type: {api_type}")
    
    def query_conversations(self, conversations: List[Any], query: str) -> QueryResult:
        """
        Query conversations using the configured chatbot API.
        
        Args:
            conversations: List of Conversation objects
            query: User query string
            
        Returns:
            QueryResult with analysis
        """
        start_time = time.time()
        
        if self.verbose:
            print(f"Analyzing {len(conversations)} conversations for query: '{query}'")
        
        # Format conversations for analysis
        conversations_text = self._format_conversations_for_query(conversations)
        
        # Limit text length to avoid API limits
        max_length = self.config.get('max_text_length', 50000)
        if len(conversations_text) > max_length:
            conversations_text = conversations_text[:max_length] + "\n[Text truncated due to length...]"
        
        try:
            # Send query to chatbot API
            response = self.client.query(query, conversations_text)
            
            # Extract relevant conversation IDs (basic implementation)
            relevant_conversations = self._extract_relevant_conversations(response, conversations)
            
            processing_time = time.time() - start_time
            
            return QueryResult(
                query=query,
                response=response,
                relevant_conversations=relevant_conversations,
                processing_time=processing_time
            )
            
        except Exception as e:
            raise RuntimeError(f"Query processing failed: {e}")
    
    def _format_conversations_for_query(self, conversations: List[Any]) -> str:
        """Format conversations for chatbot API analysis."""
        formatted_lines = []
        
        for i, conv in enumerate(conversations[:20]):  # Limit to first 20 conversations
            formatted_lines.append(f"\n--- Conversation {i+1} ---")
            formatted_lines.append(f"ID: {conv.id}")
            formatted_lines.append(f"Title: {conv.title}")
            
            # Add first few messages from each conversation
            messages_added = 0
            for msg in conv.messages[:10]:  # Limit messages per conversation
                formatted_lines.append(f"{msg.role}: {msg.content[:500]}")  # Truncate long messages
                messages_added += 1
                if messages_added >= 10:
                    break
            
            if len(conv.messages) > 10:
                formatted_lines.append(f"[... {len(conv.messages) - 10} more messages ...]")
        
        if len(conversations) > 20:
            formatted_lines.append(f"\n[... {len(conversations) - 20} more conversations not shown ...]")
        
        return "\n".join(formatted_lines)
    
    def _extract_relevant_conversations(self, response: str, conversations: List[Any]) -> List[str]:
        """Extract conversation IDs mentioned in the response."""
        relevant_ids = []
        
        # Simple extraction based on conversation titles and IDs mentioned in response
        for conv in conversations:
            if (conv.id.lower() in response.lower() or 
                conv.title.lower() in response.lower() or
                f"conversation {conversations.index(conv) + 1}" in response.lower()):
                relevant_ids.append(conv.id)
        
        return relevant_ids