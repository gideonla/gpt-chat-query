"""
Main Conversation Analyzer interface.
Coordinates ZIP extraction, parsing, and chatbot querying.
"""

import json
import os
from typing import Dict, List, Any, Optional
from pathlib import Path

from zip_handler import ZipHandler
from conversation_parser import ConversationParser, Conversation
from chatbot_client import ChatbotQueryEngine, QueryResult


class ConversationAnalyzer:
    """Main interface for analyzing ChatGPT conversation exports."""
    
    def __init__(self, config_path: str = "config/config.json", verbose: bool = False):
        self.verbose = verbose
        self.config = self._load_config(config_path)
        
        # Initialize components
        self.zip_handler = ZipHandler(verbose=verbose)
        self.parser = ConversationParser(verbose=verbose)
        self.query_engine = ChatbotQueryEngine(self.config, verbose=verbose)
        
        if self.verbose:
            print("ConversationAnalyzer initialized successfully")
    
    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """Load configuration from JSON file."""
        try:
            if os.path.exists(config_path):
                with open(config_path, 'r') as f:
                    config = json.load(f)
                if self.verbose:
                    print(f"Configuration loaded from {config_path}")
                return config
            else:
                # Return default configuration
                default_config = {
                    "api_type": "openai",
                    "api_key": "",
                    "model": "gpt-3.5-turbo",
                    "max_text_length": 50000
                }
                if self.verbose:
                    print(f"Config file not found, using defaults. Create {config_path} to customize settings.")
                return default_config
        except Exception as e:
            raise RuntimeError(f"Error loading configuration: {e}")
    
    def query_conversations(self, zip_file_path: str, query: str) -> QueryResult:
        """
        Main method to query conversations from a ZIP file.
        
        Args:
            zip_file_path: Path to ZIP file containing ChatGPT conversations
            query: Query string (e.g., "find conversations about python")
            
        Returns:
            QueryResult with analysis
        """
        if self.verbose:
            print(f"Processing ZIP file: {zip_file_path}")
            print(f"Query: {query}")
        
        # Step 1: Validate ZIP file
        if not self.zip_handler.validate_zip_file(zip_file_path):
            raise ValueError(f"Invalid or inaccessible ZIP file: {zip_file_path}")
        
        # Step 2: Extract conversations from ZIP
        extracted_data = self.zip_handler.extract_conversations(zip_file_path)
        
        # Step 3: Parse conversations
        conversations = self.parser.parse_conversations(extracted_data)
        
        if not conversations:
            raise ValueError("No valid conversations found in the ZIP file")
        
        if self.verbose:
            print(f"Found {len(conversations)} conversations to analyze")
        
        # Step 4: Query using chatbot API
        result = self.query_engine.query_conversations(conversations, query)
        
        return result
    
    def get_conversation_summary(self, zip_file_path: str) -> Dict[str, Any]:
        """
        Get a summary of conversations in the ZIP file without querying.
        
        Args:
            zip_file_path: Path to ZIP file
            
        Returns:
            Dictionary with conversation statistics
        """
        # Extract and parse conversations
        extracted_data = self.zip_handler.extract_conversations(zip_file_path)
        conversations = self.parser.parse_conversations(extracted_data)
        
        # Calculate statistics
        total_conversations = len(conversations)
        total_messages = sum(len(conv.messages) for conv in conversations)
        
        # Get conversation titles
        titles = [conv.title for conv in conversations[:20]]  # First 20 titles
        
        # Calculate date range if timestamps available
        dates = []
        for conv in conversations:
            if conv.created_time:
                dates.append(conv.created_time)
            for msg in conv.messages:
                if msg.timestamp:
                    dates.append(msg.timestamp)
        
        date_range = None
        if dates:
            dates.sort()
            date_range = {
                "earliest": dates[0].isoformat(),
                "latest": dates[-1].isoformat()
            }
        
        return {
            "total_conversations": total_conversations,
            "total_messages": total_messages,
            "sample_titles": titles,
            "date_range": date_range,
            "files_processed": list(extracted_data.keys())
        }
    
    def search_conversations_locally(self, zip_file_path: str, search_term: str) -> List[Conversation]:
        """
        Search conversations locally without using chatbot API.
        
        Args:
            zip_file_path: Path to ZIP file
            search_term: Term to search for
            
        Returns:
            List of conversations containing the search term
        """
        extracted_data = self.zip_handler.extract_conversations(zip_file_path)
        conversations = self.parser.parse_conversations(extracted_data)
        
        matching_conversations = []
        search_lower = search_term.lower()
        
        for conv in conversations:
            # Search in title
            if search_lower in conv.title.lower():
                matching_conversations.append(conv)
                continue
            
            # Search in message content
            for msg in conv.messages:
                if search_lower in msg.content.lower():
                    matching_conversations.append(conv)
                    break
        
        return matching_conversations
    
    def display_results(self, result: QueryResult):
        """Display query results in a formatted way."""
        print(f"\n{'='*60}")
        print(f"QUERY RESULTS")
        print(f"{'='*60}")
        print(f"Query: {result.query}")
        
        if result.processing_time:
            print(f"Processing Time: {result.processing_time:.2f} seconds")
        
        if result.relevant_conversations:
            print(f"Relevant Conversations: {len(result.relevant_conversations)}")
            for conv_id in result.relevant_conversations[:5]:  # Show first 5
                print(f"  - {conv_id}")
        
        print(f"\n{'='*60}")
        print(f"ANALYSIS")
        print(f"{'='*60}")
        print(result.response)
        print(f"{'='*60}")
    
    def save_results(self, result: QueryResult, output_path: str):
        """Save query results to a file."""
        output_data = {
            "query": result.query,
            "response": result.response,
            "relevant_conversations": result.relevant_conversations,
            "confidence_score": result.confidence_score,
            "processing_time": result.processing_time,
            "timestamp": "2024-10-23T00:00:00Z"  # You could use actual timestamp
        }
        
        output_file = Path(output_path)
        
        if output_file.suffix.lower() == '.json':
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(output_data, f, indent=2, ensure_ascii=False)
        else:
            # Save as text file
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(f"Query: {result.query}\n")
                f.write(f"Processing Time: {result.processing_time:.2f} seconds\n\n")
                
                if result.relevant_conversations:
                    f.write(f"Relevant Conversations ({len(result.relevant_conversations)}):\n")
                    for conv_id in result.relevant_conversations:
                        f.write(f"  - {conv_id}\n")
                    f.write("\n")
                
                f.write("Analysis:\n")
                f.write("=" * 50 + "\n")
                f.write(result.response)
        
        if self.verbose:
            print(f"Results saved to {output_path}")
    
    def list_conversations(self, zip_file_path: str, limit: int = 20) -> List[Dict[str, Any]]:
        """
        List conversations with basic information.
        
        Args:
            zip_file_path: Path to ZIP file
            limit: Maximum number of conversations to return
            
        Returns:
            List of conversation summaries
        """
        extracted_data = self.zip_handler.extract_conversations(zip_file_path)
        conversations = self.parser.parse_conversations(extracted_data)
        
        summaries = []
        for conv in conversations[:limit]:
            summary = {
                "id": conv.id,
                "title": conv.title,
                "message_count": len(conv.messages),
                "created_time": conv.created_time.isoformat() if conv.created_time else None,
                "first_user_message": None
            }
            
            # Get first user message as preview
            user_messages = conv.get_user_messages()
            if user_messages:
                summary["first_user_message"] = user_messages[0].content[:200] + "..." if len(user_messages[0].content) > 200 else user_messages[0].content
            
            summaries.append(summary)
        
        return summaries