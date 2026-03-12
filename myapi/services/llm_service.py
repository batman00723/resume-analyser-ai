from groq import Groq
from backend.config import settings


class LLMService:
    def __init__(self):
        self.client= Groq(api_key= settings.groq_api_key)


    def generate_answer(self, query: str, context_chunks: list):
        # Join the chunks into one big string
        context_text = "\n\n".join([c.content for c in context_chunks])
        
        # This is the "System Prompt" that gives the AI its personality
        prompt = f"""
        You are an expert HR Assistant. Use the following resume fragments 
        to answer the user's question. If the answer isn't in the text, 
        say you don't know.
        
        RESUME CONTEXT:
        {context_text}
        """

        chat_completion = self.client.chat.completions.create(
            messages= [
                {"role": "system", "content": prompt},
                {"role": "user", "content": query}
            ],
            model= 'llama-3.3-70b-versatile',
            temperature= 0.2
        )

        return chat_completion.choices[0].message.content