"""
Task management tool for creating, updating, and managing tasks
"""

import json
import uuid
from datetime import datetime, timedelta
from typing import Dict, Any, List
from .base_tool import BaseTool


class TaskManagementTool(BaseTool):
    """Tool for task management operations"""
    
    def __init__(self):
        self.tasks_file = "tasks.json"
        self.tasks = self._load_tasks()
    
    @property
    def name(self) -> str:
        return "task_management"
    
    @property
    def description(self) -> str:
        return "Manage tasks with operations like create, update, list, delete, and status tracking"
    
    @property
    def parameters(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "operation": {
                    "type": "string",
                    "enum": ["create", "update", "list", "delete", "complete", "search", "prioritize"],
                    "description": "The task management operation to perform"
                },
                "title": {
                    "type": "string",
                    "description": "Task title"
                },
                "description": {
                    "type": "string",
                    "description": "Task description"
                },
                "priority": {
                    "type": "string",
                    "enum": ["low", "medium", "high", "urgent"],
                    "description": "Task priority level"
                },
                "due_date": {
                    "type": "string",
                    "description": "Due date in YYYY-MM-DD format"
                },
                "status": {
                    "type": "string",
                    "enum": ["pending", "in_progress", "completed", "cancelled"],
                    "description": "Task status"
                },
                "task_id": {
                    "type": "string",
                    "description": "Task ID for update/delete operations"
                },
                "search_term": {
                    "type": "string",
                    "description": "Search term for finding tasks"
                },
                "filter_status": {
                    "type": "string",
                    "enum": ["all", "pending", "in_progress", "completed", "cancelled"],
                    "description": "Filter tasks by status"
                },
                "filter_priority": {
                    "type": "string",
                    "enum": ["all", "low", "medium", "high", "urgent"],
                    "description": "Filter tasks by priority"
                }
            },
            "required": ["operation"]
        }
    
    def execute(self, arguments: Dict[str, Any]) -> str:
        """Execute the task management tool"""
        try:
            operation = arguments.get("operation")
            
            if operation == "create":
                title = arguments.get("title", "")
                description = arguments.get("description", "")
                priority = arguments.get("priority", "medium")
                due_date = arguments.get("due_date", "")
                return self._create_task(title, description, priority, due_date)
            elif operation == "update":
                task_id = arguments.get("task_id", "")
                title = arguments.get("title", "")
                description = arguments.get("description", "")
                priority = arguments.get("priority", "")
                due_date = arguments.get("due_date", "")
                status = arguments.get("status", "")
                return self._update_task(task_id, title, description, priority, due_date, status)
            elif operation == "list":
                filter_status = arguments.get("filter_status", "all")
                filter_priority = arguments.get("filter_priority", "all")
                return self._list_tasks(filter_status, filter_priority)
            elif operation == "delete":
                task_id = arguments.get("task_id", "")
                return self._delete_task(task_id)
            elif operation == "complete":
                task_id = arguments.get("task_id", "")
                return self._complete_task(task_id)
            elif operation == "search":
                search_term = arguments.get("search_term", "")
                return self._search_tasks(search_term)
            elif operation == "prioritize":
                return self._prioritize_tasks()
            else:
                return f"Error: Unknown operation '{operation}'"
                
        except Exception as e:
            return f"Task management error: {str(e)}"
    
    def _load_tasks(self) -> List[Dict[str, Any]]:
        """Load tasks from file"""
        try:
            with open(self.tasks_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return []
        except Exception:
            return []
    
    def _save_tasks(self):
        """Save tasks to file"""
        try:
            with open(self.tasks_file, 'w') as f:
                json.dump(self.tasks, f, indent=2)
        except Exception as e:
            print(f"Error saving tasks: {e}")
    
    def _create_task(self, title: str, description: str, priority: str, due_date: str) -> str:
        """Create a new task"""
        if not title:
            return "Error: Task title is required"
        
        task_id = str(uuid.uuid4())[:8]
        task = {
            "id": task_id,
            "title": title,
            "description": description,
            "priority": priority,
            "status": "pending",
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "due_date": due_date if due_date else None,
            "completed_at": None
        }
        
        self.tasks.append(task)
        self._save_tasks()
        
        return f"Task created successfully!\nID: {task_id}\nTitle: {title}\nPriority: {priority}\nStatus: Pending"
    
    def _update_task(self, task_id: str, title: str, description: str, priority: str, due_date: str, status: str) -> str:
        """Update an existing task"""
        if not task_id:
            return "Error: Task ID is required"
        
        task = self._find_task(task_id)
        if not task:
            return f"Error: Task with ID '{task_id}' not found"
        
        if title:
            task["title"] = title
        if description:
            task["description"] = description
        if priority:
            task["priority"] = priority
        if due_date:
            task["due_date"] = due_date
        if status:
            task["status"] = status
            if status == "completed" and not task["completed_at"]:
                task["completed_at"] = datetime.now().isoformat()
            elif status != "completed":
                task["completed_at"] = None
        
        task["updated_at"] = datetime.now().isoformat()
        self._save_tasks()
        
        return f"Task updated successfully!\nID: {task_id}\nTitle: {task['title']}\nStatus: {task['status']}"
    
    def _list_tasks(self, filter_status: str, filter_priority: str) -> str:
        """List tasks with optional filtering"""
        if not self.tasks:
            return "No tasks found."
        
        filtered_tasks = self.tasks
        
        # Apply status filter
        if filter_status != "all":
            filtered_tasks = [t for t in filtered_tasks if t["status"] == filter_status]
        
        # Apply priority filter
        if filter_priority != "all":
            filtered_tasks = [t for t in filtered_tasks if t["priority"] == filter_priority]
        
        if not filtered_tasks:
            return f"No tasks found with status '{filter_status}' and priority '{filter_priority}'"
        
        # Sort by priority and due date
        priority_order = {"urgent": 4, "high": 3, "medium": 2, "low": 1}
        filtered_tasks.sort(key=lambda x: (priority_order.get(x["priority"], 0), x["due_date"] or "9999-12-31"), reverse=True)
        
        result = f"Tasks ({len(filtered_tasks)} found):\n\n"
        for task in filtered_tasks:
            status_emoji = {"pending": "⏳", "in_progress": "🔄", "completed": "✅", "cancelled": "❌"}
            priority_emoji = {"urgent": "🚨", "high": "🔴", "medium": "🟡", "low": "🟢"}
            
            result += f"{status_emoji.get(task['status'], '❓')} {priority_emoji.get(task['priority'], '⚪')} {task['title']}\n"
            result += f"   ID: {task['id']} | Status: {task['status']} | Priority: {task['priority']}\n"
            if task['description']:
                result += f"   Description: {task['description']}\n"
            if task['due_date']:
                result += f"   Due: {task['due_date']}\n"
            result += "\n"
        
        return result
    
    def _delete_task(self, task_id: str) -> str:
        """Delete a task"""
        if not task_id:
            return "Error: Task ID is required"
        
        task = self._find_task(task_id)
        if not task:
            return f"Error: Task with ID '{task_id}' not found"
        
        self.tasks = [t for t in self.tasks if t["id"] != task_id]
        self._save_tasks()
        
        return f"Task '{task['title']}' deleted successfully"
    
    def _complete_task(self, task_id: str) -> str:
        """Mark a task as completed"""
        if not task_id:
            return "Error: Task ID is required"
        
        task = self._find_task(task_id)
        if not task:
            return f"Error: Task with ID '{task_id}' not found"
        
        task["status"] = "completed"
        task["completed_at"] = datetime.now().isoformat()
        task["updated_at"] = datetime.now().isoformat()
        self._save_tasks()
        
        return f"Task '{task['title']}' marked as completed!"
    
    def _search_tasks(self, search_term: str) -> str:
        """Search tasks by title or description"""
        if not search_term:
            return "Error: Search term is required"
        
        if not self.tasks:
            return "No tasks found."
        
        search_term_lower = search_term.lower()
        matching_tasks = []
        
        for task in self.tasks:
            if (search_term_lower in task["title"].lower() or 
                search_term_lower in task.get("description", "").lower()):
                matching_tasks.append(task)
        
        if not matching_tasks:
            return f"No tasks found matching '{search_term}'"
        
        result = f"Search results for '{search_term}' ({len(matching_tasks)} found):\n\n"
        for task in matching_tasks:
            result += f"📋 {task['title']}\n"
            result += f"   ID: {task['id']} | Status: {task['status']} | Priority: {task['priority']}\n"
            if task['description']:
                result += f"   Description: {task['description']}\n"
            result += "\n"
        
        return result
    
    def _prioritize_tasks(self) -> str:
        """Show tasks prioritized by importance and urgency"""
        if not self.tasks:
            return "No tasks found."
        
        # Filter only pending and in-progress tasks
        active_tasks = [t for t in self.tasks if t["status"] in ["pending", "in_progress"]]
        
        if not active_tasks:
            return "No active tasks found."
        
        # Sort by priority and due date
        priority_order = {"urgent": 4, "high": 3, "medium": 2, "low": 1}
        active_tasks.sort(key=lambda x: (priority_order.get(x["priority"], 0), x["due_date"] or "9999-12-31"), reverse=True)
        
        result = "Prioritized Tasks:\n\n"
        for i, task in enumerate(active_tasks, 1):
            priority_emoji = {"urgent": "🚨", "high": "🔴", "medium": "🟡", "low": "🟢"}
            status_emoji = {"pending": "⏳", "in_progress": "🔄"}
            
            result += f"{i}. {priority_emoji.get(task['priority'], '⚪')} {status_emoji.get(task['status'], '❓')} {task['title']}\n"
            result += f"   Priority: {task['priority']} | Status: {task['status']}\n"
            if task['due_date']:
                result += f"   Due: {task['due_date']}\n"
            result += "\n"
        
        return result
    
    def _find_task(self, task_id: str) -> Dict[str, Any]:
        """Find a task by ID"""
        for task in self.tasks:
            if task["id"] == task_id:
                return task
        return None
