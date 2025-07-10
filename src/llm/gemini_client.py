"""Google Gemini API client for text generation."""

from typing import Optional, Dict, Any
import google.generativeai as genai


class GeminiClient:
    """Client for Google Gemini API text generation."""
    
    def __init__(self, api_key: str, model_name: str = "gemini-1.5-pro", temperature: float = 0.1):
        """
        Initialize the Gemini client.
        
        Args:
            api_key: Google Gemini API key
            model_name: Name of the model to use
            temperature: Temperature for generation (0.0 to 1.0)
        """
        self.api_key = api_key
        self.model_name = model_name
        self.temperature = temperature
        
        # Configure the API
        genai.configure(api_key=api_key)
        
        # Initialize the model
        self.model = genai.GenerativeModel(model_name)
        
        print(f"Initialized Gemini client with model: {model_name}")
    
    def generate_response(self, prompt: str, context: str = "", max_tokens: int = 2048) -> Optional[str]:
        """
        Generate a response using the Gemini API.
        
        Args:
            prompt: The user's prompt/question
            context: Additional context to provide to the model
            max_tokens: Maximum number of tokens to generate
            
        Returns:
            Generated response text or None if failed
        """
        try:
            # Construct the full prompt
            if context:
                full_prompt = f"""Context information:
{context}

Based on the context above, please answer the following question:
{prompt}

Please provide a comprehensive answer based on the context provided. If the context doesn't contain relevant information to answer the question, please say so."""
            else:
                full_prompt = prompt
            
            # Generate response
            response = self.model.generate_content(
                full_prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=self.temperature,
                    max_output_tokens=max_tokens,
                )
            )
            
            return response.text
            
        except Exception as e:
            print(f"Error generating response: {str(e)}")
            return None
    
    def generate_rag_response(self, query: str, retrieved_documents: list, max_tokens: int = 2048) -> Optional[str]:
        """
        Generate a RAG response using retrieved documents.
        
        Args:
            query: The user's query
            retrieved_documents: List of retrieved documents
            max_tokens: Maximum number of tokens to generate
            
        Returns:
            Generated response text or None if failed
        """
        if not retrieved_documents:
            return "I don't have enough information to answer your question based on the available documents."
        
        # Format the context from retrieved documents
        context_parts = []
        for i, doc in enumerate(retrieved_documents):
            source = doc.metadata.get('filename', 'unknown')
            similarity = doc.metadata.get('similarity_score', 0.0)
            
            context_parts.append(f"""
Document {i+1} (Source: {source}, Relevance: {similarity:.3f}):
{doc.page_content}
""")
        
        context = "\n".join(context_parts)
        
        # Generate response with context
        return self.generate_response(query, context, max_tokens)
    
    def chat(self, message: str, conversation_history: list = None) -> Optional[str]:
        """
        Chat with the model, optionally maintaining conversation history.
        
        Args:
            message: Current message
            conversation_history: List of previous messages
            
        Returns:
            Generated response text or None if failed
        """
        try:
            if conversation_history:
                # Build conversation context
                context = "\n".join([f"User: {msg}" if i % 2 == 0 else f"Assistant: {msg}" 
                                   for i, msg in enumerate(conversation_history)])
                full_prompt = f"{context}\nUser: {message}\nAssistant:"
            else:
                full_prompt = message
            
            response = self.model.generate_content(
                full_prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=self.temperature,
                )
            )
            
            return response.text
            
        except Exception as e:
            print(f"Error in chat: {str(e)}")
            return None
    
    def summarize_documents(self, documents: list, max_tokens: int = 1024) -> Optional[str]:
        """
        Summarize a list of documents.
        
        Args:
            documents: List of documents to summarize
            max_tokens: Maximum number of tokens for summary
            
        Returns:
            Summary text or None if failed
        """
        if not documents:
            return "No documents provided for summarization."
        
        # Combine document contents
        combined_text = "\n\n".join([doc.page_content for doc in documents])
        
        prompt = f"""Please provide a comprehensive summary of the following documents:

{combined_text}

Summary:"""
        
        return self.generate_response(prompt, max_tokens=max_tokens)
    
    def extract_key_points(self, text: str, num_points: int = 5) -> Optional[str]:
        """
        Extract key points from text.
        
        Args:
            text: Text to extract key points from
            num_points: Number of key points to extract
            
        Returns:
            Key points text or None if failed
        """
        prompt = f"""Please extract the {num_points} most important key points from the following text:

{text}

Key Points:"""
        
        return self.generate_response(prompt)
    
    def get_model_info(self) -> Dict[str, Any]:
        """
        Get information about the current model.
        
        Returns:
            Dictionary with model information
        """
        return {
            'model_name': self.model_name,
            'temperature': self.temperature,
            'api_configured': bool(self.api_key)
        } 