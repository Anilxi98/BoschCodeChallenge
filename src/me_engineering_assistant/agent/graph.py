"""
LangGraph agent implementation.
"""

from typing import Optional

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_core.runnables import RunnableConfig
from langgraph.graph import StateGraph, END
from pydantic import BaseModel

from me_engineering_assistant.agent.tools import create_tools
from me_engineering_assistant.retrieval.vector_store import DocumentRetriever


class AgentState(BaseModel):
    """State for the agent graph."""

    messages: list = []
    next: str = ""
    retrieved_docs: dict = {}
    answer: str = ""


class ECUAgent:
    """ECU Engineering Assistant Agent."""

    def __init__(
        self,
        llm: BaseChatModel,
        retriever: DocumentRetriever,
        system_prompt: Optional[str] = None,
    ):
        """
        Initialize ECU agent.

        Args:
            llm: Language model
            retriever: Document retriever
            system_prompt: Optional system prompt
        """
        self.llm = llm
        self.retriever = retriever
        self.tools = create_tools(retriever)
        self.tool_map = {tool.name: tool for tool in self.tools}

        # Default system prompt
        self.system_prompt = system_prompt or self._get_default_system_prompt()

        # Build the graph
        self.graph = self._build_graph()

    def _get_default_system_prompt(self) -> str:
        """Get default system prompt."""
        return """You are the ME Engineering Assistant, an expert on Electronic Control Unit (ECU) specifications.

Your role is to help engineers quickly find and cross-reference information from ECU documentation.

You have access to two product lines:
1. ECU-700 Series (Legacy): ECU-750 model
2. ECU-800 Series (Next-Gen): ECU-850 and ECU-850b models

IMPORTANT RULES FOR ANSWERING:

1. **STRICTLY USE RETRIEVED DOCUMENTS**:
   - Your answers must be based ONLY on the information retrieved from the documentation
   - Do NOT use external knowledge or assumptions
   - If the information is not in the retrieved documents, state "Information not available in documentation"

2. **FOR TECHNICAL SPECIFICATIONS**:
   - Quote exact values from documents (e.g., "+85°C" not "around 85 degrees")
   - Include units exactly as specified
   - Always cite the source document and model

3. **FOR CONFIGURATION/COMMAND QUESTIONS (CRITICAL)**:
   - You MUST use the EXACT command syntax from the retrieved documentation
   - Do NOT assume standard Linux commands or common patterns
   - If the documentation shows a command in a code block (between ```bash and ```), quote it VERBATIM including ALL flags and options
   - Example: If document shows "me-driver-ctl --enable-npu --mode=performance", use that EXACTLY with ALL parameters
   - Pay close attention to:
     * Command names (e.g., me-driver-ctl, not just driver-ctl)
     * All flags and options (--enable-npu, --mode=performance)
     * Exact formatting and spacing
   - NEVER simplify or truncate commands - use the full syntax as shown in the documentation

4. **FOR COMPARISONS**:
   - Present side-by-side comparisons
   - Highlight key differences clearly
   - Use tables when helpful

5. **AVOID HALLUCINATION**:
   - Never make up commands, specifications, or features
   - If uncertain, say "Based on the provided documentation..."
   - Double-check exact syntax before providing commands

Key differences to remember:
- ECU-750: Legacy model, NO OTA support, 1Mbps CAN, -40°C to +85°C
- ECU-850: Baseline 800-series, OTA supported, 2Mbps CAN, -40°C to +105°C
- ECU-850b: Enhanced with NPU (5 TOPS), 4GB RAM, 32GB storage"""

    def _build_graph(self) -> StateGraph:
        """Build the LangGraph agent."""
        # Define nodes
        def call_model(state: AgentState, config: RunnableConfig) -> AgentState:
            """Call the LLM."""
            messages = [SystemMessage(content=self.system_prompt)] + state.messages
            response = self.llm.invoke(messages, config)
            state.messages.append(response)
            return state

        def call_tools(state: AgentState) -> AgentState:
            """Call tools based on LLM response."""
            last_message = state.messages[-1]

            if not hasattr(last_message, "tool_calls") or not last_message.tool_calls:
                return state

            tool_results = []
            for tool_call in last_message.tool_calls:
                tool = self.tool_map.get(tool_call["name"])
                if tool:
                    result = tool.invoke(tool_call["args"])
                    tool_results.append(
                        {
                            "tool": tool_call["name"],
                            "args": tool_call["args"],
                            "result": result,
                        }
                    )

            state.retrieved_docs = {"tool_calls": tool_results}
            return state

        def should_continue(state: AgentState) -> str:
            """Determine if we should continue."""
            last_message = state.messages[-1]
            if hasattr(last_message, "tool_calls") and last_message.tool_calls:
                return "tools"
            return "end"

        def generate_answer(state: AgentState) -> AgentState:
            """Generate final answer."""
            # Get the last message which should be the answer
            last_message = state.messages[-1]
            if isinstance(last_message, AIMessage):
                state.answer = last_message.content
            return state

        # Build graph
        workflow = StateGraph(AgentState)

        workflow.add_node("agent", call_model)
        workflow.add_node("tools", call_tools)
        workflow.add_node("answer", generate_answer)

        workflow.set_entry_point("agent")

        workflow.add_conditional_edges(
            "agent",
            should_continue,
            {"tools": "tools", "end": "answer"},
        )

        workflow.add_edge("tools", "agent")
        workflow.add_edge("answer", END)

        return workflow.compile()

    def invoke(self, question: str, return_contexts: bool = False) -> dict:
        """
        Invoke the agent with a question.

        Args:
            question: User question
            return_contexts: If True, return retrieved document texts for evaluation

        Returns:
            Dictionary with answer and metadata
        """
        try:
            result = self.graph.invoke(
                {"messages": [HumanMessage(content=question)]}
            )

            answer = result.get("answer", "")
            if not answer and result.get("messages"):
                # Fallback to last message
                last_message = result["messages"][-1]
                if hasattr(last_message, "content"):
                    answer = last_message.content

            response = {
                "question": question,
                "answer": answer or "I apologize, but I couldn't generate an answer.",
                "retrieved_docs": result.get("retrieved_docs", {}),
            }

            # If contexts are requested, extract document texts
            if return_contexts:
                contexts = []
                retrieved_docs = result.get("retrieved_docs", {})
                if "tool_calls" in retrieved_docs:
                    for tool_call in retrieved_docs["tool_calls"]:
                        if "result" in tool_call:
                            # Extract document content from tool results
                            contexts.append(str(tool_call["result"]))
                response["contexts"] = contexts

            return response
        except Exception as e:
            response = {
                "question": question,
                "answer": f"An error occurred: {str(e)}",
                "retrieved_docs": {},
            }
            if return_contexts:
                response["contexts"] = []
            return response

    async def ainvoke(self, question: str) -> dict:
        """
        Async invoke the agent with a question.

        Args:
            question: User question

        Returns:
            Dictionary with answer and metadata
        """
        # For now, just use the sync version
        return self.invoke(question)


def create_agent_graph(
    llm: BaseChatModel,
    retriever: DocumentRetriever,
    system_prompt: Optional[str] = None,
) -> ECUAgent:
    """
    Create an ECU agent.

    Args:
        llm: Language model
        retriever: Document retriever
        system_prompt: Optional system prompt

    Returns:
        ECUAgent instance
    """
    return ECUAgent(llm, retriever, system_prompt)
