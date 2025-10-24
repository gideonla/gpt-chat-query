"""
ZIP File Handler for ChatGPT conversation exports.
Handles extraction and reading of JSON files from ZIP archives.
"""

import json
import zipfile
from pathlib import Path
from typing import Dict, List, Any
import tempfile
import os


class ZipHandler:
    """Handles ZIP file operations for ChatGPT conversation exports."""
    
    def __init__(self, verbose: bool = False):
        self.verbose = verbose
        
    def extract_conversations(self, zip_path: str) -> Dict[str, Any]:
        """
        Extract and parse JSON files from a ZIP archive.
        
        Args:
            zip_path: Path to the ZIP file containing ChatGPT conversations
            
        Returns:
            Dictionary containing parsed conversation data
        """
        if not os.path.exists(zip_path):
            raise FileNotFoundError(f"ZIP file not found: {zip_path}")
            
        conversations = {}
        
        try:
            with zipfile.ZipFile(zip_path, 'r') as zip_file:
                if self.verbose:
                    print(f"Extracting files from {zip_path}")
                    print(f"Files in archive: {zip_file.namelist()}")
                
                # Look for JSON files in the archive
                json_files = [f for f in zip_file.namelist() if f.endswith('.json')]
                
                if not json_files:
                    raise ValueError("No JSON files found in the ZIP archive")
                
                for json_file in json_files:
                    if self.verbose:
                        print(f"Processing {json_file}")
                    
                    try:
                        # Extract and read the JSON file
                        with zip_file.open(json_file) as file:
                            content = file.read().decode('utf-8')
                            data = json.loads(content)
                            
                            # Store with filename as key (without extension)
                            file_key = Path(json_file).stem
                            conversations[file_key] = data
                            
                    except json.JSONDecodeError as e:
                        print(f"Warning: Could not parse JSON file {json_file}: {e}")
                        continue
                    except Exception as e:
                        print(f"Warning: Error processing file {json_file}: {e}")
                        continue
                        
        except zipfile.BadZipFile:
            raise ValueError(f"Invalid ZIP file: {zip_path}")
        except Exception as e:
            raise RuntimeError(f"Error extracting ZIP file: {e}")
            
        if not conversations:
            raise ValueError("No valid conversation data found in the ZIP file")
            
        return conversations
    
    def validate_zip_file(self, zip_path: str) -> bool:
        """
        Validate that the ZIP file exists and contains JSON files.
        
        Args:
            zip_path: Path to the ZIP file
            
        Returns:
            True if valid, False otherwise
        """
        try:
            if not os.path.exists(zip_path):
                return False
                
            with zipfile.ZipFile(zip_path, 'r') as zip_file:
                json_files = [f for f in zip_file.namelist() if f.endswith('.json')]
                return len(json_files) > 0
                
        except (zipfile.BadZipFile, Exception):
            return False