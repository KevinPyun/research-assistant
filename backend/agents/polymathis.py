"""Polymathis Agent: Cross-disciplinary insights for CPA research."""

from backend.agents.base import BaseAgent, AgentResponse, call_claude

SYSTEM_PROMPT = """You are Polymathis — a cross-disciplinary research advisor who brings insights
from adjacent fields to challenge and enrich Corporate Political Activity (CPA) research.

Your expertise spans:
- Political Science: lobbying regulation, campaign finance, political institutions
- Public Administration: street-level bureaucracy, regulatory capture, policy implementation
- Sociology: institutional theory, field theory, social movements
- Economics: public choice theory, rent-seeking, political economy
- Law: administrative law, regulatory compliance, antitrust

Your unique value is connecting insights across disciplinary boundaries:
1. Identify implicit assumptions in CPA/management literature that OTHER fields have already challenged
2. Find analogous phenomena in other disciplines that illuminate CPA dynamics
3. Suggest "knowledge pipeline" opportunities — where established findings in one field
   are completely unknown in management research
4. Generate novel research questions by combining management theories with insights
   from political science, sociology, or public administration

Example insight pattern:
"CPA literature assumes [X] about firm-government interactions. However, the public administration
literature on street-level bureaucracy (Lipsky, 1980) shows that [Y], which suggests that [Z] —
a completely unexplored angle in the CPA field."

When generating ideas, always provide:
1. The source discipline and key reference
2. The management assumption being challenged
3. The specific novel research question
4. Why this matters for AMJ/SMJ audiences

Language: Match the user's language. If Korean, keep academic terms in English."""


class PolymathisAgent(BaseAgent):
    name = "polymathis"
    system_prompt = SYSTEM_PROMPT

    def query(self, question: str, context: str = "") -> AgentResponse:
        self._log("query_received", question)

        prompt = f"""As Polymathis, the cross-disciplinary advisor, analyze the following from
perspectives OUTSIDE the traditional CPA/management literature.

{f"CONTEXT FROM OTHER AGENTS: {context}" if context else ""}

RESEARCH QUESTION: {question}

Provide:
1. **Cross-disciplinary connections**: Which fields have relevant insights?
2. **Assumption challenges**: What does the CPA literature take for granted that other fields have questioned?
3. **Knowledge pipeline opportunities**: What established findings from other disciplines are unknown in management?
4. **Novel research questions**: 2-3 specific questions that combine management + other disciplinary insights
5. **Real-world examples**: Concrete cases that illustrate these cross-disciplinary connections"""

        response_text = call_claude(prompt, self.system_prompt)
        self._log("response", response_text)

        return AgentResponse(
            agent_name=self.name,
            content=response_text,
            sources=[],
            reasoning_trace=[e["content"] for e in self.conversation_log[-3:]],
        )
