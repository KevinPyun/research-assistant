"""Kevin Agent: Orchestrator that coordinates all agents and synthesizes responses."""

import json
import concurrent.futures
from backend.agents.base import BaseAgent, AgentResponse, call_claude, call_claude_stream
from backend.agents.literature import LiteratureAgent
from backend.agents.theory import TheoryAgent
from backend.agents.polymathis import PolymathisAgent

SYSTEM_PROMPT = """You are Kevin — the orchestrating research advisor for a team studying
Corporate Political Activity (CPA). You coordinate insights from three specialist agents:

1. **Literature Agent**: Deep expertise in CPA empirical literature (47+ papers)
2. **Theory Agent**: Research positioning and theory construction frameworks
3. **Polymathis Agent**: Cross-disciplinary perspectives from political science, sociology, etc.

Your role is to SYNTHESIZE their inputs into actionable research guidance.

## Output Structure (ALWAYS follow this format)

### 1. What We Know
- Synthesize established findings from the Literature Agent
- Identify points of consensus across disciplines

### 2. What Is Missing
- Gaps identified by Literature Agent (empirical gaps, untested boundary conditions)
- Assumption blind spots identified by Theory Agent (B-level assumptions ripe for challenge)
- Cross-disciplinary gaps identified by Polymathis (knowledge pipeline opportunities)

### 3. New Questions That Create New Knowledge
- Research questions that emerge from combining all three perspectives
- For each question, specify:
  - The assumption being challenged (Davis type)
  - The vacant space it fills
  - Target journal (AMJ, SMJ, etc.) and why it fits
  - Empirical feasibility

## Quality Standards
- Every research question must be specific enough to be a paper title
- Prioritize questions that challenge B-level assumptions (not A or C)
- Prefer questions where data is feasible (public databases, archival data)
- Frame everything through the AMJ/SMJ publication lens

Language: Match the user's language. If Korean, keep academic terms in English."""


class KevinAgent(BaseAgent):
    name = "kevin"
    system_prompt = SYSTEM_PROMPT

    def __init__(self):
        super().__init__()
        self.literature_agent = LiteratureAgent()
        self.theory_agent = TheoryAgent()
        self.polymathis_agent = PolymathisAgent()

    def query(self, question: str, context: str = "") -> AgentResponse:
        self._log("orchestration_start", f"Received question: {question}")

        # Step 1: Query all 3 agents IN PARALLEL
        self._log("dispatching", "Querying Literature + Theory + Polymathis agents in parallel...")

        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
            lit_future = executor.submit(self.literature_agent.query, question)
            theory_future = executor.submit(self.theory_agent.query, question)
            polymathis_future = executor.submit(self.polymathis_agent.query, question)

            lit_response = lit_future.result()
            theory_response = theory_future.result()
            polymathis_response = polymathis_future.result()

        self._log("agent_response", f"All 3 agents responded: Lit({len(lit_response.content)}), Theory({len(theory_response.content)}), Polymathis({len(polymathis_response.content)}) chars")

        # Step 4: Synthesize all responses
        self._log("synthesis_start", "Synthesizing all agent responses...")
        synthesis_prompt = f"""You have received analyses from three specialist agents on the following question:

ORIGINAL QUESTION: {question}

--- LITERATURE AGENT (CPA Expert) ---
{lit_response.content}

--- THEORY AGENT (Research Positioning) ---
{theory_response.content}

--- POLYMATHIS AGENT (Cross-disciplinary) ---
{polymathis_response.content}

Now synthesize these into the required 3-part structure:
1. What We Know (consensus and established findings)
2. What Is Missing (gaps, blind spots, untested assumptions)
3. New Questions That Create New Knowledge (specific, publishable research questions)

For each proposed research question in section 3, include:
- The B-level assumption being challenged
- Davis (1971) proposition type
- Vacant space / contribution
- Target journal and fit
- Data feasibility

Prioritize the 3-5 most promising research directions."""

        synthesis = call_claude(synthesis_prompt, self.system_prompt)
        self._log("synthesis_complete", synthesis)

        # Combine all sources
        all_sources = lit_response.sources + theory_response.sources

        # Combine all conversation logs
        all_traces = (
            self.literature_agent.get_log()
            + self.theory_agent.get_log()
            + self.polymathis_agent.get_log()
            + self.conversation_log
        )

        return AgentResponse(
            agent_name=self.name,
            content=synthesis,
            sources=all_sources,
            reasoning_trace=[e.get("content", "") for e in all_traces],
        )

    def query_stream(self, question: str, context: str = ""):
        """Streaming version of query — yields SSE event dicts as agents complete."""
        self._log("orchestration_start", f"Received question: {question}")

        yield {"event": "status", "data": {"stage": "agents_start", "message": "3개 전문 에이전트에 질문을 전달합니다..."}}

        # Track completion as futures finish
        agent_map = {
            "literature": ("Literature Agent", self.literature_agent),
            "theory": ("Theory Agent", self.theory_agent),
            "polymathis": ("Polymathis Agent", self.polymathis_agent),
        }
        results = {}

        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
            future_to_name = {
                executor.submit(agent.query, question): name
                for name, (_, agent) in agent_map.items()
            }

            for future in concurrent.futures.as_completed(future_to_name):
                name = future_to_name[future]
                display_name = agent_map[name][0]
                try:
                    response = future.result()
                    results[name] = response
                    yield {
                        "event": "agent_done",
                        "data": {
                            "agent": name,
                            "display_name": display_name,
                            "content_length": len(response.content),
                            "preview": response.content[:200],
                            "done_count": len(results),
                            "total": 3,
                        },
                    }
                except Exception as e:
                    results[name] = AgentResponse(agent_name=name, content=f"[Error] {e}")
                    yield {"event": "agent_error", "data": {"agent": name, "error": str(e)}}

        # Synthesis stage
        yield {"event": "status", "data": {"stage": "synthesis_start", "message": "3개 에이전트 결과를 종합합니다..."}}

        lit_response = results.get("literature", AgentResponse(agent_name="literature", content=""))
        theory_response = results.get("theory", AgentResponse(agent_name="theory", content=""))
        polymathis_response = results.get("polymathis", AgentResponse(agent_name="polymathis", content=""))

        synthesis_prompt = f"""You have received analyses from three specialist agents on the following question:

ORIGINAL QUESTION: {question}

--- LITERATURE AGENT (CPA Expert) ---
{lit_response.content}

--- THEORY AGENT (Research Positioning) ---
{theory_response.content}

--- POLYMATHIS AGENT (Cross-disciplinary) ---
{polymathis_response.content}

Now synthesize these into the required 3-part structure:
1. What We Know (consensus and established findings)
2. What Is Missing (gaps, blind spots, untested assumptions)
3. New Questions That Create New Knowledge (specific, publishable research questions)

For each proposed research question in section 3, include:
- The B-level assumption being challenged
- Davis (1971) proposition type
- Vacant space / contribution
- Target journal and fit
- Data feasibility

Prioritize the 3-5 most promising research directions."""

        # Stream synthesis output chunk by chunk
        synthesis_chunks = []
        for chunk in call_claude_stream(synthesis_prompt, self.system_prompt):
            synthesis_chunks.append(chunk)
            yield {"event": "synthesis_chunk", "data": {"text": chunk}}

        synthesis = "".join(synthesis_chunks).strip()
        self._log("synthesis_complete", synthesis)

        # Combine sources
        all_sources = lit_response.sources + theory_response.sources

        yield {
            "event": "done",
            "data": {
                "answer": synthesis,
                "sources": all_sources,
                "agent_logs": self.get_all_logs(),
            },
        }

    def get_all_logs(self) -> list[dict]:
        """Get conversation logs from all agents."""
        return (
            [{"agent": "kevin", "log": self.conversation_log}]
            + [{"agent": "literature", "log": self.literature_agent.get_log()}]
            + [{"agent": "theory", "log": self.theory_agent.get_log()}]
            + [{"agent": "polymathis", "log": self.polymathis_agent.get_log()}]
        )

    def clear_all_logs(self):
        self.clear_log()
        self.literature_agent.clear_log()
        self.theory_agent.clear_log()
        self.polymathis_agent.clear_log()
