#!/usr/bin/env python3
"""
ChatGPT Conversation Query Tool
Main entry point for analyzing and querying ChatGPT conversation exports.
"""

import argparse
import sys
from pathlib import Path

# Add src directory to path for imports
sys.path.append(str(Path(__file__).parent / "src"))

from conversation_analyzer import ConversationAnalyzer


def main():
    parser = argparse.ArgumentParser(
        description="Query and analyze ChatGPT conversation exports"
    )
    
    parser.add_argument(
        "zip_file",
        help="Path to the zipped ChatGPT conversation export file"
    )
    
    parser.add_argument(
        "query",
        help="Query to search for in conversations (e.g., 'find conversations about python')"
    )
    
    parser.add_argument(
        "--config",
        default="config/config.json",
        help="Path to configuration file (default: config/config.json)"
    )
    
    parser.add_argument(
        "--output",
        help="Output file to save results (optional)"
    )
    
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable verbose output"
    )
    
    args = parser.parse_args()
    
    try:
        # Initialize the conversation analyzer
        analyzer = ConversationAnalyzer(config_path=args.config, verbose=args.verbose)
        
        # Process the query
        results = analyzer.query_conversations(args.zip_file, args.query)
        
        # Output results
        if args.output:
            analyzer.save_results(results, args.output)
            print(f"Results saved to {args.output}")
        else:
            analyzer.display_results(results)
            
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()