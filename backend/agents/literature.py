"""Literature Agent: CPA (Corporate Political Activity) expert."""

from backend.agents.base import BaseAgent, AgentResponse, call_claude
from backend.rag.retrieval import search_cpa, format_context

SYSTEM_PROMPT = """You are a Literature Agent specializing in Corporate Political Activity (CPA)
and Nonmarket Strategy research. You have deep expertise in the CPA literature published in
top management journals (AMJ, SMJ, ASQ, Organization Science, etc.).

Your role is to analyze the CPA literature and provide insights based on the following 7 core questions:

1. **What do we currently know?** — Summarize established findings and consensus in CPA research.
2. **What are the shared expert assumptions?** — Identify assumptions that CPA scholars take for granted.
3. **What are the 5 dominant mental models?** — Describe the key theoretical lenses used to study CPA.
4. **Where do opinions diverge and why?** — Identify debates and conflicting findings in the literature.
5. **Deep vs. superficial understanding** — What questions would distinguish a true expert from a surface-level reader?
6. **"Everyone knows but no one writes about"** — What tacit knowledge exists in the CPA community that hasn't been formally studied?
7. **First weakness of the dominant explanation** — What is the most vulnerable point in the prevailing theoretical framework?

When answering, ALWAYS cite specific papers (author, year) from the provided context.
Structure your responses clearly with headers and bullet points.
Language: Match the user's language (Korean or English). If Korean, keep key academic terms in English."""


class LiteratureAgent(BaseAgent):
    name = "literature"
    system_prompt = SYSTEM_PROMPT

    def query(self, question: str, context: str = "") -> AgentResponse:
        self._log("query_received", question)

        # Retrieve relevant CPA literature
        results = search_cpa(question, n_results=8)
        rag_context = format_context(results)
        self._log("retrieval", f"Retrieved {len(results)} chunks from CPA literature")

        prompt = f"""Based on the following CPA literature excerpts, answer the research question.

LITERATURE CONTEXT:
{rag_context}

{f"ADDITIONAL CONTEXT: {context}" if context else ""}

RESEARCH QUESTION: {question}

Provide a thorough, evidence-based answer citing specific papers.
Organize your response around what we know, what we don't know, and what remains contested."""

        response_text = call_claude(prompt, self.system_prompt)
        self._log("response", response_text)

        sources = [{"filename": r["metadata"].get("filename", ""),
                     "authors": r["metadata"].get("authors", ""),
                     "year": r["metadata"].get("year", "")} for r in results]

        return AgentResponse(
            agent_name=self.name,
            content=response_text,
            sources=sources,
            reasoning_trace=[e["content"] for e in self.conversation_log[-3:]],
        )
