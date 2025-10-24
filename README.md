# ChatGPT Conversation Query Tool

A Python tool for analyzing and querying your ChatGPT conversation exports using AI chatbot APIs.

## Features

- **ZIP File Processing**: Extracts and parses JSON conversation files from ChatGPT export archives
- **Multiple AI APIs**: Supports OpenAI GPT, Anthropic Claude, and local LLM APIs (Ollama, etc.)
- **Smart Conversation Parsing**: Handles various ChatGPT export formats automatically
- **Natural Language Queries**: Ask questions like "find conversations about Python programming"
- **Local Search**: Basic text search without API calls
- **Flexible Output**: Console display or save results to files

## Installation

1. Clone or download this project
2. Create a Python virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure your API settings (see Configuration section)

## Quick Start

1. **Get your ChatGPT conversations**: 
   - Go to ChatGPT → Settings → Data Controls → Export
   - Download the ZIP file when ready

2. **Configure API access** (edit `config/config.json`):
```json
{
  "api_type": "openai",
  "api_key": "your-api-key-here",
  "model": "gpt-3.5-turbo"
}
```

3. **Run a query**:
```bash
python main.py conversations.zip "find conversations about Python programming"
```

## Usage Examples

### Basic Query
```bash
python main.py conversations.zip "find conversations about machine learning"
```

### Save Results to File
```bash
python main.py conversations.zip "what topics did I discuss most?" --output results.txt
```

### Use Different Config File
```bash
python main.py conversations.zip "find coding help conversations" --config my_config.json
```

### Verbose Output
```bash
python main.py conversations.zip "find conversations about web development" --verbose
```

## Configuration

### API Configuration (`config/config.json`)

The tool supports multiple AI APIs:

#### OpenAI GPT
```json
{
  "api_type": "openai",
  "api_key": "sk-...",
  "model": "gpt-3.5-turbo"
}
```

#### Anthropic Claude
```json
{
  "api_type": "anthropic", 
  "api_key": "sk-ant-...",
  "model": "claude-3-sonnet-20240229"
}
```

#### Local LLM (Ollama, etc.)
```json
{
  "api_type": "local",
  "base_url": "http://localhost:11434",
  "model": "llama2"
}
```

### Configuration Options

- `api_type`: "openai", "anthropic", or "local"
- `api_key`: Your API key (for OpenAI/Anthropic)
- `model`: Model name to use
- `base_url`: Server URL (for local APIs)
- `max_text_length`: Maximum text length to send to API (default: 50000)
- `temperature`: Response randomness 0.0-1.0 (default: 0.1)
- `max_tokens`: Maximum response length (default: 2000)

## Advanced Usage

### Programmatic Usage

```python
from src.conversation_analyzer import ConversationAnalyzer

# Initialize analyzer
analyzer = ConversationAnalyzer("config/config.json", verbose=True)

# Query conversations
result = analyzer.query_conversations("conversations.zip", "find conversations about AI")

# Display results
analyzer.display_results(result)

# Get conversation summary without querying
summary = analyzer.get_conversation_summary("conversations.zip")
print(f"Found {summary['total_conversations']} conversations")

# Local search without API
matches = analyzer.search_conversations_locally("conversations.zip", "python")
```

### Conversation Summary
```bash
python -c "
from src.conversation_analyzer import ConversationAnalyzer
analyzer = ConversationAnalyzer()
summary = analyzer.get_conversation_summary('conversations.zip')
print(f'Total conversations: {summary[\"total_conversations\"]}')
print(f'Total messages: {summary[\"total_messages\"]}')
"
```

## Example Queries

- `"find conversations about Python programming"`
- `"what did I ask about machine learning?"`
- `"show conversations where I got help with coding"`
- `"find discussions about career advice"`
- `"what topics did I discuss most frequently?"`
- `"find conversations from last month about work projects"`

## Supported ChatGPT Export Formats

The tool automatically handles various ChatGPT export JSON structures:
- Standard conversation mapping format
- Direct messages arrays
- Nested conversation objects
- Multiple conversations per file

## Output Formats

### Console Output
Displays formatted results with:
- Query and processing time
- List of relevant conversations
- AI analysis and findings

### File Output
- **JSON**: Structured data with metadata
- **Text**: Human-readable format

## Troubleshooting

### Common Issues

1. **"No JSON files found in ZIP"**
   - Ensure you're using the actual ChatGPT export ZIP file
   - Check that the ZIP contains .json files

2. **"API request failed"** 
   - Verify your API key is correct in config.json
   - Check your API quota/billing status
   - Ensure internet connection for cloud APIs

3. **"Import errors"**
   - Make sure you're in the project directory
   - Activate the virtual environment
   - Install requirements: `pip install -r requirements.txt`

### Local LLM Setup (Ollama)

1. Install Ollama: https://ollama.ai
2. Start server: `ollama serve`
3. Pull a model: `ollama pull llama2`
4. Configure tool to use local API

### Performance Tips

- Use `gpt-3.5-turbo` for faster/cheaper queries
- Limit `max_text_length` for large conversation sets
- Use local search for simple text matching
- Save results to avoid re-running expensive queries

## Project Structure

```
GPT_chat_query/
├── main.py                 # Command-line interface
├── src/
│   ├── conversation_analyzer.py   # Main analyzer class
│   ├── zip_handler.py            # ZIP file processing
│   ├── conversation_parser.py     # JSON parsing and structure
│   └── chatbot_client.py         # AI API clients
├── config/
│   ├── config.json              # Main configuration
│   └── .env.template           # Environment template
├── tests/                      # Unit tests
├── requirements.txt           # Python dependencies
└── README.md                 # This file
```

## Contributing

Feel free to contribute improvements:
- Add support for more AI APIs
- Improve conversation parsing
- Add more export formats
- Enhance query capabilities

## License

This project is open source. Use it freely for personal or commercial purposes.

## Privacy & Security

- Your conversation data stays local during processing
- Only query summaries are sent to AI APIs
- Configure local LLMs for complete privacy
- API keys are stored locally in config files