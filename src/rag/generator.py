"""
Answer Generator Module for FINALYTICS.

Uses OpenAI GPT-4 to generate grounded answers from retrieved context,
with source citations and financial analyst framing.
"""

import openai
from groq import Groq
from groq import AuthenticationError as GroqAuthError
from groq import RateLimitError as GroqRateLimitError
from dotenv import load_dotenv
import os
from typing import List, Dict, Any, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

load_dotenv()


class AnswerGenerator:
    """Generate answers using LLM with retrieved context."""

    def __init__(self, model: str = "gpt-4"):
        """
        Args:
            model: OpenAI model name (gpt-4, gpt-3.5-turbo, etc.).
        """
        groq_key = os.getenv('GROQ_API_KEY')
        openai_key = os.getenv('OPENAI_API_KEY')
        
        if groq_key and "gsk_" in groq_key:
            logger.info("Using native Groq SDK for generation")
            self.client = Groq(api_key=groq_key)
            self.model = "llama3-70b-8192" # Enforce Groq supported model
        else:
            if not openai_key:
                logger.warning(
                    "No valid API keys set in .env! "
                    "Answer generation will fallback to raw context."
                )
                openai_key = "dummy_key_to_bypass_init_error"
                
            self.client = openai.OpenAI(api_key=openai_key)
            self.model = model

    def generate_answer(
        self,
        query: str,
        retrieved_chunks: List[Dict[str, Any]],
        max_tokens: int = 700
    ) -> Dict[str, Any]:
        """
        Generate an answer from query and retrieved context.

        Args:
            query: User's question.
            retrieved_chunks: List of chunks from Retriever.
            max_tokens: Maximum response length.

        Returns:
            Dict with 'answer', 'sources', and 'model'.
        """
        if not retrieved_chunks:
            return {
                'answer': "I don't have enough context to answer this question. "
                          "Please try a different query or ensure documents have been ingested.",
                'sources': [],
                'model': self.model
            }

        # Prepare context from retrieved chunks
        context = self._prepare_context(retrieved_chunks)

        sys_prompt = (
            "You are an elite financial analyst. Your goal is to transform raw documentation into "
            "Bloomberg-style financial summaries. Never dump raw text. Interpret, summarize intelligently, "
            "and compare when relevant. Keep everything concise, readable, and structured."
        )

        prompt = f"""Based ONLY on the following extracted context from bank financial documents, answer the question.

Context:
{context}

Question: {query}

MANDATORY OUTPUT FORMAT:
You MUST structure your response EXACTLY as follows. Use markdown. Do not include introductory text like "Based on the context...".

### 1. 📊 Key Metrics Table
- Extract key metrics (e.g., GNPA, NNPA, ROA, CAR) and present them in a clean Markdown table.
- If multiple entities are involved, compare them side-by-side in the table columns.
- If only one entity is mentioned, present a simple structured summary table.

### 2. 📈 Analysis
- Use short sentences and bullet points.
- Explain what the numbers mean and highlight clear trends (improving, stable, declining).
- Highlight percentages and ratios clearly.

### 3. 🧠 Final Insight
- Give a clear 1-sentence conclusion (e.g., "ICICI appears financially stronger due to lower NPAs...").

### 4. 🔍 Evidence
- Include 2-3 short supporting bullet lines directly from the retrieved documents.
- Always attach the source name and year (e.g., [Source 1 (HDFC 2023)]).

If data is missing for the table or analysis, explicitly say: "Data not available in retrieved context".

Answer:"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": sys_prompt},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,  # Low temperature for factual accuracy
                max_tokens=max_tokens
            )

            answer = response.choices[0].message.content

        except (openai.AuthenticationError, GroqAuthError):
            logger.warning("API Key authentication failed - falling back to raw retrieved context")
            # Present raw context to the user so RAG works without API key
            top_parts = []
            for i, chunk in enumerate(retrieved_chunks[:2]):
                meta = chunk.get('metadata', {})
                b = meta.get('bank', 'Unknown')
                y = meta.get('year', 'Unknown')
                top_parts.append(f"**Source {i+1} ({b} {y})**\n{chunk['text']}")
            
            raw_content = "\n\n".join(top_parts)
            
            answer = f"{raw_content}"
        except (openai.RateLimitError, GroqRateLimitError):
            answer = (
                "⚠️ Rate limit reached. Please try again in a few moments."
            )
        except Exception as e:
            logger.error(f"LLM generation failed: {e}")
            answer = f"⚠️ Error generating answer: {str(e)}"

        return {
            'answer': answer,
            'sources': self._format_sources(retrieved_chunks),
            'model': self.model
        }

    def _prepare_context(self, chunks: List[Dict[str, Any]]) -> str:
        """Format retrieved chunks as numbered context."""
        parts = []
        for i, chunk in enumerate(chunks):
            meta = chunk.get('metadata', {})
            bank = meta.get('bank', 'Unknown')
            year = meta.get('year', 'Unknown')
            source = meta.get('source_file', '')

            parts.append(
                f"[Source {i + 1}] (Bank: {bank}, Year: {year})\n"
                f"{chunk['text']}"
            )
        return "\n\n---\n\n".join(parts)

    def _format_sources(self, chunks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Format source information for display."""
        sources = []
        for i, chunk in enumerate(chunks):
            meta = chunk.get('metadata', {})
            sources.append({
                'id': i + 1,
                'bank': meta.get('bank', 'Unknown'),
                'year': meta.get('year', 'Unknown'),
                'source_file': meta.get('source_file', ''),
                'text_preview': chunk['text'][:150] + "..." if len(chunk['text']) > 150 else chunk['text'],
                'distance': chunk.get('distance')
            })
        return sources


# ---------- CLI Test ----------
if __name__ == "__main__":
    generator = AnswerGenerator(model="gpt-3.5-turbo")  # cheaper for testing

    # Simulate retrieved chunks
    test_chunks = [
        {
            'text': "SBI's Return on Assets (ROA) improved to 0.91% in FY2023 from 0.67% in FY2022.",
            'metadata': {'bank': 'SBI', 'year': 2023, 'source_file': 'SBI_AR_2023.pdf'},
            'distance': 0.15
        },
        {
            'text': "The bank's asset quality improved with Gross NPA declining to 2.78% from 3.97%.",
            'metadata': {'bank': 'SBI', 'year': 2023, 'source_file': 'SBI_AR_2023.pdf'},
            'distance': 0.22
        }
    ]

    result = generator.generate_answer("What was SBI's financial performance in FY2023?", test_chunks)

    print(f"Model: {result['model']}")
    print(f"\nAnswer:\n{result['answer']}")
    print(f"\nSources ({len(result['sources'])}):")
    for s in result['sources']:
        print(f"  [{s['id']}] {s['bank']} ({s['year']}): {s['text_preview']}")
