#!/usr/bin/env python3
"""
Example usage of the ChatGPT Conversation Query Tool
This script demonstrates the main features without requiring real API keys.
"""

import json
import tempfile
import zipfile
import os
from pathlib import Path
import sys

# Add src directory to path
sys.path.append(str(Path(__file__).parent / "src"))

from conversation_analyzer import ConversationAnalyzer


def create_sample_conversations_zip():
    """Create a sample ZIP file with multiple conversations."""
    
    conversations = [
        {
            "title": "Python Programming Help",
            "id": "conv-1",
            "create_time": 1640995200,
            "mapping": {
                "msg1": {
                    "id": "msg1",
                    "parent": None,
                    "children": ["msg2"],
                    "message": {
                        "author": {"role": "user"},
                        "create_time": 1640995200,
                        "content": {"parts": ["How do I create a function in Python?"]}
                    }
                },
                "msg2": {
                    "id": "msg2",
                    "parent": "msg1", 
                    "children": ["msg3"],
                    "message": {
                        "author": {"role": "assistant"},
                        "create_time": 1640995260,
                        "content": {"parts": ["You can create a function using the 'def' keyword:\n\ndef my_function():\n    print('Hello World')"]}
                    }
                },
                "msg3": {
                    "id": "msg3",
                    "parent": "msg2",
                    "children": [],
                    "message": {
                        "author": {"role": "user"},
                        "create_time": 1640995320,
                        "content": {"parts": ["Thanks! How about functions with parameters?"]}
                    }
                }
            }
        },
        {
            "title": "Machine Learning Basics",
            "id": "conv-2", 
            "create_time": 1641081600,
            "mapping": {
                "msg1": {
                    "id": "msg1",
                    "parent": None,
                    "children": ["msg2"],
                    "message": {
                        "author": {"role": "user"},
                        "create_time": 1641081600,
                        "content": {"parts": ["What is machine learning?"]}
                    }
                },
                "msg2": {
                    "id": "msg2",
                    "parent": "msg1",
                    "children": [],
                    "message": {
                        "author": {"role": "assistant"},
                        "create_time": 1641081660,
                        "content": {"parts": ["Machine learning is a subset of AI that enables computers to learn and make decisions from data without being explicitly programmed for every task."]}
                    }
                }
            }
        },
        {
            "title": "Career Advice Discussion",
            "id": "conv-3",
            "create_time": 1641168000,
            "mapping": {
                "msg1": {
                    "id": "msg1",
                    "parent": None,
                    "children": ["msg2"],
                    "message": {
                        "author": {"role": "user"},
                        "create_time": 1641168000,
                        "content": {"parts": ["I'm considering a career change to software development. Any advice?"]}
                    }
                },
                "msg2": {
                    "id": "msg2",
                    "parent": "msg1",
                    "children": [],
                    "message": {
                        "author": {"role": "assistant"},
                        "create_time": 1641168060,
                        "content": {"parts": ["That's exciting! Software development offers great opportunities. Start by learning programming fundamentals, build projects, and consider your interests - web development, mobile apps, data science, etc."]}
                    }
                }
            }
        }
    ]
    
    # Create temporary ZIP file
    temp_dir = tempfile.mkdtemp()
    zip_path = os.path.join(temp_dir, "sample_conversations.zip")
    
    with zipfile.ZipFile(zip_path, 'w') as zipf:
        zipf.writestr("conversations.json", json.dumps(conversations))
    
    return zip_path


def demo_basic_features():
    """Demonstrate basic features without API calls."""
    
    print("🤖 ChatGPT Conversation Query Tool - Demo")
    print("=" * 50)
    
    # Create sample data
    print("Creating sample conversation data...")
    zip_path = create_sample_conversations_zip()
    
    try:
        # Initialize analyzer with dummy config (no API calls)
        config = {
            "api_type": "openai",
            "api_key": "demo-key", 
            "model": "gpt-3.5-turbo"
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(config, f)
            config_path = f.name
        
        try:
            analyzer = ConversationAnalyzer(config_path, verbose=False)
            
            # Demo 1: Get conversation summary
            print("\n📊 Conversation Summary")
            print("-" * 30)
            summary = analyzer.get_conversation_summary(zip_path)
            print(f"Total conversations: {summary['total_conversations']}")
            print(f"Total messages: {summary['total_messages']}")
            print(f"Sample titles:")
            for title in summary['sample_titles']:
                print(f"  • {title}")
            
            # Demo 2: List conversations
            print("\n📝 Conversation List")
            print("-" * 30)
            conversations = analyzer.list_conversations(zip_path)
            for i, conv in enumerate(conversations, 1):
                print(f"{i}. {conv['title']}")
                print(f"   Messages: {conv['message_count']}")
                if conv['first_user_message']:
                    preview = conv['first_user_message'][:80] + "..." if len(conv['first_user_message']) > 80 else conv['first_user_message']
                    print(f"   Preview: {preview}")
                print()
            
            # Demo 3: Local search
            print("🔍 Local Search Results")
            print("-" * 30)
            
            search_terms = ["Python", "machine learning", "career"]
            for term in search_terms:
                matches = analyzer.search_conversations_locally(zip_path, term)
                print(f"Search '{term}': {len(matches)} conversations found")
                for conv in matches:
                    print(f"  • {conv.title}")
            
            print("\n✅ Demo completed successfully!")
            print("\nTo use with real data:")
            print("1. Export your ChatGPT conversations (Settings → Data Controls → Export)")
            print("2. Configure your API key in config/config.json")
            print("3. Run: python main.py your_conversations.zip \"your query here\"")
            
        finally:
            os.unlink(config_path)
            
    finally:
        # Clean up
        os.unlink(zip_path)


if __name__ == "__main__":
    demo_basic_features()