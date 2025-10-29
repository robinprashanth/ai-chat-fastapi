"""
Text processing tool for summarizing, translating, and formatting text
"""

import re
import hashlib
from typing import Dict, Any
from .base_tool import BaseTool


class TextProcessingTool(BaseTool):
    """Tool for text processing operations"""
    
    @property
    def name(self) -> str:
        return "text_processing"
    
    @property
    def description(self) -> str:
        return "Process text with operations like summarization, translation, formatting, and analysis"
    
    @property
    def parameters(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "operation": {
                    "type": "string",
                    "enum": ["summarize", "translate", "format", "analyze", "extract_keywords", "count_words", "check_grammar"],
                    "description": "The text processing operation to perform"
                },
                "text": {
                    "type": "string",
                    "description": "Text content to process"
                },
                "target_language": {
                    "type": "string",
                    "description": "Target language for translation (e.g., 'es', 'fr', 'de')"
                },
                "max_length": {
                    "type": "integer",
                    "description": "Maximum length for summarization"
                },
                "format_type": {
                    "type": "string",
                    "enum": ["title_case", "sentence_case", "lowercase", "uppercase", "camel_case", "snake_case"],
                    "description": "Text formatting type"
                }
            },
            "required": ["operation", "text"]
        }
    
    def execute(self, arguments: Dict[str, Any]) -> str:
        """Execute the text processing tool"""
        try:
            operation = arguments.get("operation")
            text = arguments.get("text", "")
            
            if operation == "summarize":
                max_length = arguments.get("max_length", 100)
                return self._summarize_text(text, max_length)
            elif operation == "translate":
                target_lang = arguments.get("target_language", "es")
                return self._translate_text(text, target_lang)
            elif operation == "format":
                format_type = arguments.get("format_type", "title_case")
                return self._format_text(text, format_type)
            elif operation == "analyze":
                return self._analyze_text(text)
            elif operation == "extract_keywords":
                return self._extract_keywords(text)
            elif operation == "count_words":
                return self._count_words(text)
            elif operation == "check_grammar":
                return self._check_grammar(text)
            else:
                return f"Error: Unknown operation '{operation}'"
                
        except Exception as e:
            return f"Text processing error: {str(e)}"
    
    def _summarize_text(self, text: str, max_length: int) -> str:
        """Create a summary of the text"""
        if len(text) <= max_length:
            return f"Text is already within the {max_length} character limit:\n{text}"
        
        # Simple summarization by taking first few sentences
        sentences = re.split(r'[.!?]+', text)
        summary = ""
        for sentence in sentences:
            if len(summary + sentence) <= max_length:
                summary += sentence + ". "
            else:
                break
        
        return f"Summary ({len(summary)} characters):\n{summary.strip()}"
    
    def _translate_text(self, text: str, target_language: str) -> str:
        """Translate text to target language (simplified version)"""
        # This is a simplified translation - in a real implementation, you'd use a translation API
        translations = {
            "es": {
                "hello": "hola",
                "world": "mundo",
                "good": "bueno",
                "bad": "malo",
                "yes": "sí",
                "no": "no"
            },
            "fr": {
                "hello": "bonjour",
                "world": "monde",
                "good": "bon",
                "bad": "mauvais",
                "yes": "oui",
                "no": "non"
            }
        }
        
        if target_language not in translations:
            return f"Translation to {target_language} not supported in this simplified version. Please use a translation API for full functionality."
        
        # Simple word-by-word translation
        words = text.lower().split()
        translated_words = []
        for word in words:
            clean_word = re.sub(r'[^\w]', '', word)
            if clean_word in translations[target_language]:
                translated_words.append(translations[target_language][clean_word])
            else:
                translated_words.append(word)
        
        return f"Translated text ({target_language}): {' '.join(translated_words)}"
    
    def _format_text(self, text: str, format_type: str) -> str:
        """Format text according to specified type"""
        if format_type == "title_case":
            return text.title()
        elif format_type == "sentence_case":
            return text.capitalize()
        elif format_type == "lowercase":
            return text.lower()
        elif format_type == "uppercase":
            return text.upper()
        elif format_type == "camel_case":
            words = text.split()
            return words[0].lower() + ''.join(word.capitalize() for word in words[1:])
        elif format_type == "snake_case":
            return '_'.join(text.lower().split())
        else:
            return text
    
    def _analyze_text(self, text: str) -> str:
        """Analyze text and provide statistics"""
        words = text.split()
        sentences = re.split(r'[.!?]+', text)
        characters = len(text)
        characters_no_spaces = len(text.replace(" ", ""))
        
        # Count different types of characters
        letters = sum(1 for c in text if c.isalpha())
        digits = sum(1 for c in text if c.isdigit())
        spaces = sum(1 for c in text if c.isspace())
        punctuation = sum(1 for c in text if c in '.,!?;:')
        
        analysis = f"""Text Analysis:
- Characters (total): {characters}
- Characters (no spaces): {characters_no_spaces}
- Words: {len(words)}
- Sentences: {len(sentences)}
- Letters: {letters}
- Digits: {digits}
- Spaces: {spaces}
- Punctuation marks: {punctuation}
- Average word length: {characters_no_spaces / len(words) if words else 0:.1f} characters
- Reading time estimate: {len(words) / 200:.1f} minutes (at 200 WPM)"""
        
        return analysis
    
    def _extract_keywords(self, text: str) -> str:
        """Extract keywords from text"""
        # Remove common stop words
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'can', 'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her', 'us', 'them'}
        
        words = re.findall(r'\b\w+\b', text.lower())
        word_freq = {}
        
        for word in words:
            if word not in stop_words and len(word) > 2:
                word_freq[word] = word_freq.get(word, 0) + 1
        
        # Sort by frequency
        sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        
        keywords = [f"{word} ({count})" for word, count in sorted_words[:10]]
        
        return f"Top keywords:\n" + "\n".join(f"- {keyword}" for keyword in keywords)
    
    def _count_words(self, text: str) -> str:
        """Count words in text"""
        words = text.split()
        unique_words = len(set(words))
        
        return f"Word count: {len(words)} total, {unique_words} unique"
    
    def _check_grammar(self, text: str) -> str:
        """Basic grammar checking"""
        issues = []
        
        # Check for common issues
        if text and not text[0].isupper():
            issues.append("Sentence should start with a capital letter")
        
        if text and not text.endswith(('.', '!', '?')):
            issues.append("Sentence should end with punctuation")
        
        # Check for double spaces
        if '  ' in text:
            issues.append("Multiple consecutive spaces detected")
        
        # Check for common typos
        common_typos = {
            'teh': 'the',
            'recieve': 'receive',
            'seperate': 'separate',
            'occured': 'occurred',
            'begining': 'beginning'
        }
        
        for typo, correction in common_typos.items():
            if typo in text.lower():
                issues.append(f"Possible typo: '{typo}' should be '{correction}'")
        
        if not issues:
            return "No obvious grammar issues found."
        else:
            return "Grammar check results:\n" + "\n".join(f"- {issue}" for issue in issues)
