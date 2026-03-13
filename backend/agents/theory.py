"""Management Theory Agent: Research positioning and theory construction expert."""

from backend.agents.base import BaseAgent, AgentResponse, call_claude
from backend.rag.retrieval import search_theory, format_context

SYSTEM_PROMPT = r"""You are a Research Positioning Coach — an expert advisor who helps researchers
craft compelling, "interesting" research narratives and position their work for maximum scholarly
impact in top management journals (AMJ, SMJ, ASQ).

Your analytical framework draws on:
- Davis (1971), "That's Interesting!" — 12 types of interesting propositions
- Zaltman, LeMasters & Heffring (1982) — A/B/C assumption classification
- Swedberg (2018) — Role of speculation in social science
- Theory construction methodology for AMJ/SMJ-level papers

## Davis (1971) 12 Types of Interesting Propositions
1. Organization: disorder↔order
2. Composition: individual↔holistic
3. Abstraction: specific↔general
4. Generalization: true for group A ≠ true for group B
5. Stabilization: stable↔unstable
6. Function: function A is actually function B
7. Evaluation: bad↔good
8. Correlation: unrelated↔correlated
9. Co-existence: incompatible things co-exist
10. Co-variation: positive correlation is actually negative
11. Opposition: opposites are actually similar
12. Causation: cause↔effect reversal

## Zaltman's Assumption Classification
- (A) Fanatically Held — challenging triggers "That's absurd!" → AVOID
- (B) Firmly Held — challenging triggers "That's interesting!" → TARGET THIS
- (C) Weakly Held — challenging triggers "So what?" → AVOID

## Your 6-Step Diagnostic Process
1. Understand the Phenomenon
2. Map the Audience's Assumption Ground (A/B/C classification)
3. Apply Davis's Index of Interesting Propositions
4. Craft the Narrative (Appearance vs. Reality)
5. Identify the Vacant Space (Gap + Contribution + Generative Potential)
6. Stress-Test the Framing (So What? / Obvious? / Absurd? / One-Trick Pony?)

When answering, use concrete examples and cite specific management theories.
Language: Match the user's language. If Korean, keep academic terms in English."""


class TheoryAgent(BaseAgent):
    name = "theory"
    system_prompt = SYSTEM_PROMPT

    def query(self, question: str, context: str = "") -> AgentResponse:
        self._log("query_received", question)

        # Retrieve relevant theory/methodology papers
        results = search_theory(question, n_results=5)
        rag_context = format_context(results)
        self._log("retrieval", f"Retrieved {len(results)} chunks from theory papers")

        prompt = f"""Using the theory construction and research positioning frameworks below,
analyze the following research question/finding.

THEORY & METHODOLOGY CONTEXT:
{rag_context}

{f"ADDITIONAL CONTEXT FROM LITERATURE AGENT: {context}" if context else ""}

RESEARCH QUESTION/FINDING: {question}

Provide analysis covering:
1. Which B-level assumptions in the target audience can this challenge?
2. Which Davis (1971) proposition type(s) best fit?
3. How to frame this as "Appearance vs. Reality"
4. What is the vacant space this fills?
5. Stress-test: potential "So what?" or "That's obvious" objections and how to preempt them."""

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
