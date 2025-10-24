#!/usr/bin/env python3
"""
Simple CLI tool for basic operations without API calls.
"""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent / "src"))

from conversation_analyzer import ConversationAnalyzer


def main():
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python cli.py <zip_file> summary")
        print("  python cli.py <zip_file> search <term>")
        print("  python cli.py <zip_file> list [limit]")
        sys.exit(1)
    
    zip_file = sys.argv[1]
    command = sys.argv[2] if len(sys.argv) > 2 else "summary"
    
    analyzer = ConversationAnalyzer(verbose=True)
    
    try:
        if command == "summary":
            summary = analyzer.get_conversation_summary(zip_file)
            print(f"\nConversation Summary:")
            print(f"Total conversations: {summary['total_conversations']}")
            print(f"Total messages: {summary['total_messages']}")
            print(f"Files processed: {', '.join(summary['files_processed'])}")
            
            if summary['date_range']:
                print(f"Date range: {summary['date_range']['earliest']} to {summary['date_range']['latest']}")
            
            print(f"\nSample conversation titles:")
            for title in summary['sample_titles']:
                print(f"  - {title}")
        
        elif command == "search":
            if len(sys.argv) < 4:
                print("Usage: python cli.py <zip_file> search <term>")
                sys.exit(1)
            
            search_term = sys.argv[3]
            matches = analyzer.search_conversations_locally(zip_file, search_term)
            
            print(f"\nFound {len(matches)} conversations containing '{search_term}':")
            for conv in matches[:10]:  # Show first 10
                print(f"\n- {conv.title} ({conv.id})")
                print(f"  Messages: {len(conv.messages)}")
        
        elif command == "list":
            limit = int(sys.argv[3]) if len(sys.argv) > 3 else 10
            conversations = analyzer.list_conversations(zip_file, limit)
            
            print(f"\nFirst {len(conversations)} conversations:")
            for i, conv in enumerate(conversations, 1):
                print(f"\n{i}. {conv['title']}")
                print(f"   ID: {conv['id']}")
                print(f"   Messages: {conv['message_count']}")
                if conv['created_time']:
                    print(f"   Created: {conv['created_time']}")
                if conv['first_user_message']:
                    preview = conv['first_user_message'][:100] + "..." if len(conv['first_user_message']) > 100 else conv['first_user_message']
                    print(f"   Preview: {preview}")
        
        else:
            print(f"Unknown command: {command}")
            print("Available commands: summary, search, list")
    
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()