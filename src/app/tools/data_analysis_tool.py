"""
Data analysis tool for statistical operations and data validation
"""

import json
import statistics
from typing import Dict, Any, List, Union
from .base_tool import BaseTool


class DataAnalysisTool(BaseTool):
    """Tool for data analysis operations"""
    
    @property
    def name(self) -> str:
        return "data_analysis"
    
    @property
    def description(self) -> str:
        return "Analyze data with statistical operations, validation, and formatting"
    
    @property
    def parameters(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "operation": {
                    "type": "string",
                    "enum": ["statistics", "validate", "format", "sort", "filter", "convert", "sample"],
                    "description": "The data analysis operation to perform"
                },
                "data": {
                    "type": "string",
                    "description": "Data to analyze (JSON array or comma-separated values)"
                },
                "data_type": {
                    "type": "string",
                    "enum": ["numbers", "text", "mixed"],
                    "description": "Type of data being analyzed"
                },
                "sort_order": {
                    "type": "string",
                    "enum": ["ascending", "descending"],
                    "description": "Sort order for sorting operation"
                },
                "filter_condition": {
                    "type": "string",
                    "description": "Filter condition (e.g., '> 10', 'contains \"test\"')"
                },
                "sample_size": {
                    "type": "integer",
                    "description": "Number of items to sample"
                },
                "output_format": {
                    "type": "string",
                    "enum": ["json", "csv", "table"],
                    "description": "Output format for results"
                }
            },
            "required": ["operation", "data"]
        }
    
    def execute(self, arguments: Dict[str, Any]) -> str:
        """Execute the data analysis tool"""
        try:
            operation = arguments.get("operation")
            data_str = arguments.get("data", "")
            
            # Parse data
            data = self._parse_data(data_str)
            if data is None:
                return "Error: Invalid data format. Please provide JSON array or comma-separated values."
            
            if operation == "statistics":
                return self._calculate_statistics(data)
            elif operation == "validate":
                return self._validate_data(data)
            elif operation == "format":
                output_format = arguments.get("output_format", "json")
                return self._format_data(data, output_format)
            elif operation == "sort":
                sort_order = arguments.get("sort_order", "ascending")
                return self._sort_data(data, sort_order)
            elif operation == "filter":
                filter_condition = arguments.get("filter_condition", "")
                return self._filter_data(data, filter_condition)
            elif operation == "convert":
                return self._convert_data(data)
            elif operation == "sample":
                sample_size = arguments.get("sample_size", 5)
                return self._sample_data(data, sample_size)
            else:
                return f"Error: Unknown operation '{operation}'"
                
        except Exception as e:
            return f"Data analysis error: {str(e)}"
    
    def _parse_data(self, data_str: str) -> Union[List, None]:
        """Parse data string into a list"""
        try:
            # Try to parse as JSON first
            if data_str.strip().startswith('['):
                return json.loads(data_str)
            
            # Try comma-separated values
            if ',' in data_str:
                items = [item.strip() for item in data_str.split(',')]
                # Try to convert to numbers where possible
                parsed_items = []
                for item in items:
                    try:
                        if '.' in item:
                            parsed_items.append(float(item))
                        else:
                            parsed_items.append(int(item))
                    except ValueError:
                        parsed_items.append(item)
                return parsed_items
            
            # Single value
            try:
                if '.' in data_str:
                    return [float(data_str.strip())]
                else:
                    return [int(data_str.strip())]
            except ValueError:
                return [data_str.strip()]
                
        except Exception:
            return None
    
    def _calculate_statistics(self, data: List) -> str:
        """Calculate statistical measures for numerical data"""
        # Filter out non-numeric values
        numeric_data = [x for x in data if isinstance(x, (int, float))]
        
        if not numeric_data:
            return "Error: No numeric data found for statistical analysis."
        
        if len(numeric_data) == 1:
            return f"Single value: {numeric_data[0]}"
        
        try:
            stats = {
                "count": len(numeric_data),
                "sum": sum(numeric_data),
                "mean": statistics.mean(numeric_data),
                "median": statistics.median(numeric_data),
                "min": min(numeric_data),
                "max": max(numeric_data),
                "range": max(numeric_data) - min(numeric_data)
            }
            
            # Add standard deviation if we have more than 1 value
            if len(numeric_data) > 1:
                stats["standard_deviation"] = statistics.stdev(numeric_data)
                stats["variance"] = statistics.variance(numeric_data)
            
            result = "Statistical Analysis:\n"
            for key, value in stats.items():
                if isinstance(value, float):
                    result += f"- {key.replace('_', ' ').title()}: {value:.4f}\n"
                else:
                    result += f"- {key.replace('_', ' ').title()}: {value}\n"
            
            return result
            
        except Exception as e:
            return f"Error calculating statistics: {str(e)}"
    
    def _validate_data(self, data: List) -> str:
        """Validate data and report issues"""
        issues = []
        warnings = []
        
        # Check for empty data
        if not data:
            issues.append("Data is empty")
            return "Validation Results:\n- Data is empty"
        
        # Check for mixed data types
        data_types = set(type(item).__name__ for item in data)
        if len(data_types) > 1:
            warnings.append(f"Mixed data types detected: {', '.join(data_types)}")
        
        # Check for null/None values
        null_count = sum(1 for item in data if item is None)
        if null_count > 0:
            issues.append(f"Found {null_count} null/None values")
        
        # Check for duplicates
        unique_items = len(set(data))
        if unique_items < len(data):
            warnings.append(f"Found {len(data) - unique_items} duplicate values")
        
        # Check for outliers in numeric data
        numeric_data = [x for x in data if isinstance(x, (int, float))]
        if len(numeric_data) > 2:
            mean = statistics.mean(numeric_data)
            std_dev = statistics.stdev(numeric_data)
            outliers = [x for x in numeric_data if abs(x - mean) > 2 * std_dev]
            if outliers:
                warnings.append(f"Found {len(outliers)} potential outliers")
        
        result = "Data Validation Results:\n"
        if issues:
            result += "\nIssues:\n" + "\n".join(f"- {issue}" for issue in issues)
        if warnings:
            result += "\nWarnings:\n" + "\n".join(f"- {warning}" for warning in warnings)
        if not issues and not warnings:
            result += "- No issues found"
        
        return result
    
    def _format_data(self, data: List, output_format: str) -> str:
        """Format data in specified output format"""
        if output_format == "json":
            return json.dumps(data, indent=2)
        elif output_format == "csv":
            return ",".join(str(item) for item in data)
        elif output_format == "table":
            result = "Index | Value\n"
            result += "------|------\n"
            for i, item in enumerate(data):
                result += f"{i:5} | {item}\n"
            return result
        else:
            return str(data)
    
    def _sort_data(self, data: List, sort_order: str) -> str:
        """Sort data in specified order"""
        try:
            if sort_order == "ascending":
                sorted_data = sorted(data)
            else:
                sorted_data = sorted(data, reverse=True)
            
            return f"Sorted data ({sort_order}):\n" + "\n".join(f"- {item}" for item in sorted_data)
        except Exception as e:
            return f"Error sorting data: {str(e)}"
    
    def _filter_data(self, data: List, filter_condition: str) -> str:
        """Filter data based on condition"""
        if not filter_condition:
            return "Error: No filter condition provided"
        
        try:
            filtered_data = []
            for item in data:
                if self._evaluate_condition(item, filter_condition):
                    filtered_data.append(item)
            
            return f"Filtered data (condition: '{filter_condition}'):\n" + "\n".join(f"- {item}" for item in filtered_data)
        except Exception as e:
            return f"Error filtering data: {str(e)}"
    
    def _evaluate_condition(self, item: Any, condition: str) -> bool:
        """Evaluate a filter condition for an item"""
        try:
            # Simple condition evaluation
            if condition.startswith('>'):
                value = float(condition[1:].strip())
                return isinstance(item, (int, float)) and item > value
            elif condition.startswith('<'):
                value = float(condition[1:].strip())
                return isinstance(item, (int, float)) and item < value
            elif condition.startswith('>='):
                value = float(condition[2:].strip())
                return isinstance(item, (int, float)) and item >= value
            elif condition.startswith('<='):
                value = float(condition[2:].strip())
                return isinstance(item, (int, float)) and item <= value
            elif 'contains' in condition.lower():
                search_term = condition.lower().split('contains')[1].strip().strip('"\'')
                return str(item).lower().find(search_term) != -1
            else:
                return str(item) == condition.strip()
        except:
            return False
    
    def _convert_data(self, data: List) -> str:
        """Convert data between different formats"""
        # Convert strings to numbers where possible
        converted_data = []
        for item in data:
            if isinstance(item, str):
                try:
                    if '.' in item:
                        converted_data.append(float(item))
                    else:
                        converted_data.append(int(item))
                except ValueError:
                    converted_data.append(item)
            else:
                converted_data.append(item)
        
        return f"Converted data:\n" + "\n".join(f"- {item} ({type(item).__name__})" for item in converted_data)
    
    def _sample_data(self, data: List, sample_size: int) -> str:
        """Take a random sample from the data"""
        import random
        
        if sample_size >= len(data):
            return f"Sample size ({sample_size}) is >= data size ({len(data)}). Returning all data:\n" + "\n".join(f"- {item}" for item in data)
        
        sample = random.sample(data, sample_size)
        return f"Random sample ({sample_size} items):\n" + "\n".join(f"- {item}" for item in sample)
