"""
AI service for OpenAI integration
"""
from openai import AsyncOpenAI
from typing import List, Dict
import json


class AIService:
    """Handle AI operations using OpenAI API"""
    
    def __init__(self, api_key: str, model: str = "gpt-4o-mini"):
        self.client = AsyncOpenAI(api_key=api_key)
        self.model = model
    
    async def identify_placeholders(self, document_text: str) -> List[Dict]:
        """
        Use AI to identify placeholders in the document
        
        Args:
            document_text: The text content of the document
            
        Returns:
            List of identified placeholders with metadata
        """
        prompt = self._build_placeholder_prompt(document_text)
        
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a legal document analysis assistant. You identify placeholders in documents with precision."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.3,
                response_format={"type": "json_object"}
            )
            
            content = response.choices[0].message.content
            return self._parse_placeholders_response(content)
                
        except Exception as e:
            print(f"Error calling OpenAI API: {str(e)}")
            raise
    
    async def process_chat(
        self,
        message: str,
        placeholders: List[Dict],
        filled_values: Dict[str, str]
    ) -> Dict:
        """
        Process a chat message and extract values for placeholders
        
        Args:
            message: User's message
            placeholders: List of all placeholders
            filled_values: Already filled placeholder values
            
        Returns:
            AI response with extracted values
        """
        remaining_placeholders = [
            p for p in placeholders if p["name"] not in filled_values
        ]
        
        if not remaining_placeholders:
            return {
                "message": "All placeholders have been filled! You can now generate the document.",
                "extracted_values": {}
            }
        
        prompt = self._build_chat_prompt(message, remaining_placeholders, filled_values)
        
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a friendly assistant helping users fill out legal documents through conversation."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.7,
                response_format={"type": "json_object"}
            )
            
            content = response.choices[0].message.content
            result = json.loads(content)
            
            return {
                "message": result.get("message", "I'm here to help you fill in the document."),
                "extracted_values": result.get("extracted_values", {})
            }
        
        except Exception as e:
            print(f"Error in chat processing: {str(e)}")
            # Fallback response
            return {
                "message": f"I'm ready to help! Let's start with: {remaining_placeholders[0]['description']}",
                "extracted_values": {}
            }
    
    def _build_placeholder_prompt(self, document_text: str) -> str:
        """Build the prompt for placeholder identification"""
        return f"""
You are analyzing a legal document to identify placeholders that need to be filled in.
A placeholder is any text that represents a variable field that should be customized for each use.

Common placeholder patterns include:
- Text in brackets: [Company Name], {{Date}}, <Client Address>
- Underscores or blanks: _______, ___________
- Descriptive text that's clearly meant to be replaced: "Client Name", "Insert Date Here"
- All caps text meant as variables: PARTY_NAME, CONTRACT_DATE
- Text that appears generic or template-like

Analyze this document and identify ALL placeholders. For each placeholder, provide:
1. name: A short, descriptive variable name (use underscores, lowercase)
2. original_text: The exact text as it appears in the document
3. description: A brief description of what should be filled in
4. type: The type of data (text, date, number, address, name, email, phone, etc.)
5. context: The surrounding text to help understand what's needed

Document text:
{document_text}

Return ONLY a valid JSON array of placeholder objects. Do not include any other text or markdown.
Example format:
[
  {{
    "name": "client_name",
    "original_text": "[CLIENT NAME]",
    "description": "Full legal name of the client",
    "type": "name",
    "context": "Agreement between [CLIENT NAME] and Company"
  }}
]
"""
    
    def _build_chat_prompt(
        self, 
        message: str, 
        remaining_placeholders: List[Dict], 
        filled_values: Dict[str, str]
    ) -> str:
        """Build the prompt for chat processing"""
        placeholders_info = "\n".join([
            f"- {p['name']}: {p['description']} (type: {p['type']}, original: {p['original_text']})"
            for p in remaining_placeholders[:5]  # Show first 5 remaining
        ])
        
        filled_info = "\n".join([
            f"- {name}: {value}"
            for name, value in filled_values.items()
        ]) if filled_values else "None yet"
        
        return f"""
You are helping a user fill in placeholders for a legal document through conversation.

REMAINING PLACEHOLDERS TO FILL:
{placeholders_info}

ALREADY FILLED:
{filled_info}

USER MESSAGE: {message}

Your tasks:
1. If the user's message contains information that matches any remaining placeholders, extract those values
2. Respond naturally to the user, confirming what you extracted
3. Ask for the next unfilled placeholder in a conversational way
4. Be helpful and friendly

Respond with a JSON object containing:
- "message": Your conversational response to the user
- "extracted_values": Object with any values you extracted (use placeholder names as keys)

Example:
{{
  "message": "Great! I've recorded the client name as John Smith. Now, what's the effective date for this agreement?",
  "extracted_values": {{"client_name": "John Smith"}}
}}
"""
    
    def _parse_placeholders_response(self, content: str) -> List[Dict]:
        """Parse the AI response for placeholders"""
        try:
            placeholders = json.loads(content)
            
            # If it's wrapped in an object, extract the array
            if isinstance(placeholders, dict):
                for key in ["placeholders", "fields", "items", "data"]:
                    if key in placeholders and isinstance(placeholders[key], list):
                        placeholders = placeholders[key]
                        break
                
                if isinstance(placeholders, dict):
                    return []
            
            return placeholders if isinstance(placeholders, list) else []
            
        except json.JSONDecodeError:
            print(f"Failed to parse AI response: {content}")
            return []
