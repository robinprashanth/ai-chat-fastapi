"""
File operations tool for reading, writing, and managing files
"""

import os
import json
from typing import Dict, Any
from pathlib import Path
from .base_tool import BaseTool


class FileTool(BaseTool):
    """Tool for file operations"""
    
    def __init__(self):
        # Define safe directories that can be accessed
        self.safe_directories = [
            os.path.expanduser("~/Documents"),
            os.path.expanduser("~/Downloads"),
            os.path.expanduser("~/Desktop"),
            "./uploads",
            "./temp"
        ]
    
    @property
    def name(self) -> str:
        return "file_operations"
    
    @property
    def description(self) -> str:
        return "Perform file operations like reading, writing, listing files, and creating directories"
    
    @property
    def parameters(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "operation": {
                    "type": "string",
                    "enum": ["read", "write", "list", "create_directory", "delete"],
                    "description": "The file operation to perform"
                },
                "path": {
                    "type": "string",
                    "description": "File or directory path"
                },
                "content": {
                    "type": "string",
                    "description": "Content to write to file (for write operation)"
                },
                "file_type": {
                    "type": "string",
                    "enum": ["text", "json"],
                    "description": "Type of file content (for write operation)"
                }
            },
            "required": ["operation", "path"]
        }
    
    def _is_safe_path(self, path: str) -> bool:
        """Check if the path is within safe directories"""
        try:
            abs_path = os.path.abspath(path)
            return any(abs_path.startswith(os.path.abspath(safe_dir)) for safe_dir in self.safe_directories)
        except:
            return False
    
    def execute(self, arguments: Dict[str, Any]) -> str:
        """Execute the file operations tool"""
        try:
            operation = arguments.get("operation")
            path = arguments.get("path")
            
            if not self._is_safe_path(path):
                return "Error: Access denied. Path is not within allowed directories."
            
            if operation == "read":
                return self._read_file(path)
            elif operation == "write":
                content = arguments.get("content", "")
                file_type = arguments.get("file_type", "text")
                return self._write_file(path, content, file_type)
            elif operation == "list":
                return self._list_directory(path)
            elif operation == "create_directory":
                return self._create_directory(path)
            elif operation == "delete":
                return self._delete_file(path)
            else:
                return f"Error: Unknown operation '{operation}'"
                
        except Exception as e:
            return f"File operation error: {str(e)}"
    
    def _read_file(self, path: str) -> str:
        """Read a file and return its content"""
        try:
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read()
            return f"File content:\n{content}"
        except FileNotFoundError:
            return f"Error: File '{path}' not found"
        except Exception as e:
            return f"Error reading file: {str(e)}"
    
    def _write_file(self, path: str, content: str, file_type: str) -> str:
        """Write content to a file"""
        try:
            # Create directory if it doesn't exist
            os.makedirs(os.path.dirname(path), exist_ok=True)
            
            if file_type == "json":
                # Validate JSON
                json.loads(content)
                with open(path, 'w', encoding='utf-8') as f:
                    f.write(content)
            else:
                with open(path, 'w', encoding='utf-8') as f:
                    f.write(content)
            
            return f"Successfully wrote content to '{path}'"
        except json.JSONDecodeError:
            return "Error: Invalid JSON content"
        except Exception as e:
            return f"Error writing file: {str(e)}"
    
    def _list_directory(self, path: str) -> str:
        """List contents of a directory"""
        try:
            if not os.path.isdir(path):
                return f"Error: '{path}' is not a directory"
            
            items = os.listdir(path)
            files = []
            directories = []
            
            for item in items:
                item_path = os.path.join(path, item)
                if os.path.isfile(item_path):
                    size = os.path.getsize(item_path)
                    files.append(f"{item} ({size} bytes)")
                elif os.path.isdir(item_path):
                    directories.append(item)
            
            result = f"Directory contents of '{path}':\n"
            if directories:
                result += f"\nDirectories ({len(directories)}):\n" + "\n".join(f"  📁 {d}" for d in directories)
            if files:
                result += f"\nFiles ({len(files)}):\n" + "\n".join(f"  📄 {f}" for f in files)
            
            return result
        except Exception as e:
            return f"Error listing directory: {str(e)}"
    
    def _create_directory(self, path: str) -> str:
        """Create a directory"""
        try:
            os.makedirs(path, exist_ok=True)
            return f"Successfully created directory '{path}'"
        except Exception as e:
            return f"Error creating directory: {str(e)}"
    
    def _delete_file(self, path: str) -> str:
        """Delete a file"""
        try:
            if os.path.isfile(path):
                os.remove(path)
                return f"Successfully deleted file '{path}'"
            else:
                return f"Error: '{path}' is not a file"
        except Exception as e:
            return f"Error deleting file: {str(e)}"
