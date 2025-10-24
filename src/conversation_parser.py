"""
Conversation Parser for ChatGPT conversation data.
Parses and structures conversation data from JSON exports.
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from datetime import datetime
import re


@dataclass
class Message:
    """Represents a single message in a conversation."""
    role: str  # 'user', 'assistant', etc.
    content: str
    timestamp: Optional[datetime] = None
    message_id: Optional[str] = None


@dataclass
class Conversation:
    """Represents a complete conversation."""
    id: str
    title: str
    messages: List[Message]
    created_time: Optional[datetime] = None
    updated_time: Optional[datetime] = None
    
    def get_text_content(self) -> str:
        """Get all text content from the conversation as a single string."""
        return "\n".join([f"{msg.role}: {msg.content}" for msg in self.messages])
    
    def get_user_messages(self) -> List[Message]:
        """Get only user messages from the conversation."""
        return [msg for msg in self.messages if msg.role == 'user']
    
    def get_assistant_messages(self) -> List[Message]:
        """Get only assistant messages from the conversation."""
        return [msg for msg in self.messages if msg.role == 'assistant']


class ConversationParser:
    """Parses ChatGPT conversation data from various JSON formats."""
    
    def __init__(self, verbose: bool = False):
        self.verbose = verbose
    
    def parse_conversations(self, data: Dict[str, Any]) -> List[Conversation]:
        """
        Parse conversation data from extracted JSON files.
        
        Args:
            data: Dictionary containing conversation data from JSON files
            
        Returns:
            List of Conversation objects
        """
        conversations = []
        
        for file_key, content in data.items():
            if self.verbose:
                print(f"Parsing conversations from {file_key}")
            
            try:
                parsed = self._parse_json_content(content, file_key)
                conversations.extend(parsed)
            except Exception as e:
                print(f"Warning: Error parsing {file_key}: {e}")
                continue
        
        if self.verbose:
            print(f"Parsed {len(conversations)} conversations total")
        
        return conversations
    
    def _parse_json_content(self, content: Any, source: str) -> List[Conversation]:
        """
        Parse JSON content based on its structure.
        Handles different ChatGPT export formats.
        """
        conversations = []
        
        # Handle different possible JSON structures
        if isinstance(content, list):
            # Array of conversations
            for item in content:
                conv = self._parse_single_conversation(item, source)
                if conv:
                    conversations.append(conv)
        
        elif isinstance(content, dict):
            # Check for common ChatGPT export structures
            
            # Format 1: Direct conversation object
            if 'mapping' in content or 'messages' in content:
                conv = self._parse_single_conversation(content, source)
                if conv:
                    conversations.append(conv)
            
            # Format 2: Object with conversations array
            elif 'conversations' in content:
                for item in content['conversations']:
                    conv = self._parse_single_conversation(item, source)
                    if conv:
                        conversations.append(conv)
            
            # Format 3: Object where each key is a conversation
            else:
                for key, value in content.items():
                    if isinstance(value, dict):
                        conv = self._parse_single_conversation(value, f"{source}_{key}")
                        if conv:
                            conversations.append(conv)
        
        return conversations
    
    def _parse_single_conversation(self, conv_data: Dict[str, Any], source: str) -> Optional[Conversation]:
        """Parse a single conversation from JSON data."""
        try:
            # Extract conversation ID
            conv_id = conv_data.get('id', conv_data.get('conversation_id', f"{source}_{len(conv_data)}"))
            
            # Extract title
            title = conv_data.get('title', conv_data.get('name', 'Untitled Conversation'))
            
            # Extract timestamps
            created_time = self._parse_timestamp(conv_data.get('create_time', conv_data.get('created_at')))
            updated_time = self._parse_timestamp(conv_data.get('update_time', conv_data.get('updated_at')))
            
            # Parse messages
            messages = self._extract_messages(conv_data)
            
            if not messages:
                if self.verbose:
                    print(f"Warning: No messages found in conversation {conv_id}")
                return None
            
            return Conversation(
                id=conv_id,
                title=title,
                messages=messages,
                created_time=created_time,
                updated_time=updated_time
            )
            
        except Exception as e:
            if self.verbose:
                print(f"Error parsing conversation: {e}")
            return None
    
    def _extract_messages(self, conv_data: Dict[str, Any]) -> List[Message]:
        """Extract messages from conversation data."""
        messages = []
        
        # Handle different message structures
        
        # Format 1: mapping structure (common in ChatGPT exports)
        if 'mapping' in conv_data:
            mapping = conv_data['mapping']
            
            # Find root message and traverse the conversation tree
            root_messages = [msg for msg in mapping.values() if msg.get('parent') is None]
            
            for root in root_messages:
                self._traverse_message_tree(mapping, root, messages)
        
        # Format 2: Direct messages array
        elif 'messages' in conv_data:
            for msg_data in conv_data['messages']:
                msg = self._parse_single_message(msg_data)
                if msg:
                    messages.append(msg)
        
        # Format 3: conversation array
        elif 'conversation' in conv_data and isinstance(conv_data['conversation'], list):
            for msg_data in conv_data['conversation']:
                msg = self._parse_single_message(msg_data)
                if msg:
                    messages.append(msg)
        
        return messages
    
    def _traverse_message_tree(self, mapping: Dict[str, Any], current: Dict[str, Any], messages: List[Message]):
        """Traverse the message tree structure to extract messages in order."""
        # Parse current message
        if 'message' in current and current['message']:
            msg = self._parse_single_message(current['message'])
            if msg:
                messages.append(msg)
        
        # Process children
        children = current.get('children', [])
        for child_id in children:
            if child_id in mapping:
                self._traverse_message_tree(mapping, mapping[child_id], messages)
    
    def _parse_single_message(self, msg_data: Dict[str, Any]) -> Optional[Message]:
        """Parse a single message from JSON data."""
        try:
            # Extract role
            role = msg_data.get('author', {}).get('role', msg_data.get('role', 'unknown'))
            
            # Extract content
            content = ""
            if 'content' in msg_data:
                content_data = msg_data['content']
                if isinstance(content_data, dict):
                    # Handle structured content
                    if 'parts' in content_data and content_data['parts']:
                        content = "\n".join(str(part) for part in content_data['parts'] if part)
                    elif 'text' in content_data:
                        content = str(content_data['text'])
                elif isinstance(content_data, str):
                    content = content_data
            elif 'text' in msg_data:
                content = str(msg_data['text'])
            elif 'message' in msg_data:
                content = str(msg_data['message'])
            
            # Skip empty messages
            if not content or not content.strip():
                return None
            
            # Extract timestamp
            timestamp = self._parse_timestamp(msg_data.get('create_time', msg_data.get('timestamp')))
            
            # Extract message ID
            msg_id = msg_data.get('id', msg_data.get('message_id'))
            
            return Message(
                role=role,
                content=content.strip(),
                timestamp=timestamp,
                message_id=msg_id
            )
            
        except Exception as e:
            if self.verbose:
                print(f"Error parsing message: {e}")
            return None
    
    def _parse_timestamp(self, timestamp_data: Any) -> Optional[datetime]:
        """Parse timestamp from various formats."""
        if not timestamp_data:
            return None
        
        try:
            if isinstance(timestamp_data, (int, float)):
                return datetime.fromtimestamp(timestamp_data)
            elif isinstance(timestamp_data, str):
                # Try different timestamp formats
                for fmt in ['%Y-%m-%dT%H:%M:%S.%fZ', '%Y-%m-%dT%H:%M:%SZ', '%Y-%m-%d %H:%M:%S']:
                    try:
                        return datetime.strptime(timestamp_data, fmt)
                    except ValueError:
                        continue
        except Exception:
            pass
        
        return None