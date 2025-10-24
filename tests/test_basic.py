"""
Simple tests for the conversation analyzer.
"""

import json
import tempfile
import zipfile
import os
from pathlib import Path
import sys

# Add src directory to path
sys.path.append(str(Path(__file__).parent.parent / "src"))

from zip_handler import ZipHandler
from conversation_parser import ConversationParser
from conversation_analyzer import ConversationAnalyzer


def create_test_zip():
    """Create a test ZIP file with sample conversation data."""
    
    # Sample ChatGPT conversation data
    sample_conversation = {
        "title": "Python Programming Help",
        "id": "test-conversation-1", 
        "create_time": 1640995200,
        "mapping": {
            "msg1": {
                "id": "msg1",
                "parent": None,
                "children": ["msg2"],
                "message": {
                    "id": "msg1",
                    "author": {"role": "user"},
                    "create_time": 1640995200,
                    "content": {
                        "content_type": "text",
                        "parts": ["How do I create a list in Python?"]
                    }
                }
            },
            "msg2": {
                "id": "msg2", 
                "parent": "msg1",
                "children": [],
                "message": {
                    "id": "msg2",
                    "author": {"role": "assistant"},
                    "create_time": 1640995260,
                    "content": {
                        "content_type": "text",
                        "parts": ["You can create a list in Python using square brackets: my_list = [1, 2, 3, 'hello']"]
                    }
                }
            }
        }
    }
    
    # Create temporary ZIP file
    temp_dir = tempfile.mkdtemp()
    zip_path = os.path.join(temp_dir, "test_conversations.zip")
    
    with zipfile.ZipFile(zip_path, 'w') as zipf:
        # Add the conversation as JSON
        zipf.writestr("conversations.json", json.dumps(sample_conversation))
    
    return zip_path


def test_basic_functionality():
    """Test basic functionality of the conversation analyzer."""
    
    print("Creating test ZIP file...")
    zip_path = create_test_zip()
    
    try:
        print("Testing ZIP handler...")
        zip_handler = ZipHandler(verbose=True)
        
        # Test ZIP validation
        assert zip_handler.validate_zip_file(zip_path), "ZIP validation failed"
        print("✓ ZIP validation passed")
        
        # Test extraction
        extracted_data = zip_handler.extract_conversations(zip_path)
        assert len(extracted_data) > 0, "No data extracted"
        print("✓ Data extraction passed")
        
        print("Testing conversation parser...")
        parser = ConversationParser(verbose=True)
        conversations = parser.parse_conversations(extracted_data)
        
        assert len(conversations) > 0, "No conversations parsed"
        assert conversations[0].title == "Python Programming Help", "Title mismatch"
        assert len(conversations[0].messages) == 2, "Message count mismatch"
        print("✓ Conversation parsing passed")
        
        print("Testing analyzer summary...")
        # Test without API (summary only)
        config = {"api_type": "openai", "api_key": "test", "model": "gpt-3.5-turbo"}
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(config, f)
            config_path = f.name
        
        try:
            analyzer = ConversationAnalyzer(config_path, verbose=True)
            summary = analyzer.get_conversation_summary(zip_path)
            
            assert summary['total_conversations'] == 1, "Conversation count mismatch"
            assert summary['total_messages'] == 2, "Message count mismatch" 
            print("✓ Analyzer summary passed")
            
            # Test local search
            matches = analyzer.search_conversations_locally(zip_path, "Python")
            assert len(matches) == 1, "Search results mismatch"
            print("✓ Local search passed")
            
        finally:
            os.unlink(config_path)
        
        print("\n🎉 All tests passed!")
        
    finally:
        # Clean up
        os.unlink(zip_path)


if __name__ == "__main__":
    test_basic_functionality()