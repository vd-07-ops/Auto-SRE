# Auto-SRE: Autonomous Self-Healing Agentic Framework

Auto-SRE is a production-inspired multi-agent system designed to autonomously diagnose, research, and remediate software defects. By leveraging **Llama 3.3 70B** and **LangGraph**, the system moves beyond simple prompting into a stateful, cyclic workflow that guarantees code health through iterative verification.



## 🚀 Architectural Overview
The system is modeled as a **Directed Acyclic Graph (DAG)** with cyclic recovery loops:

1. **SRE Node (Observer):** Executes the target environment and captures runtime telemetry (Tracebacks/Logs).
2. **Librarian Node (Researcher):** Performs **Real-Time RAG** using the Tavily Search API to cross-reference errors against 2026 documentation, eliminating knowledge-cutoff hallucinations.
3. **Developer Node (Healer):** Synthesizes code fixes based on the intersection of runtime logs and retrieved documentation.
4. **Verification Loop:** The SRE node re-evaluates the patched code. The graph only terminates upon a `0-exit code` or a max-iteration safety trigger.

## 🛠️ Tech Stack
- **Orchestration:** LangGraph (Stateful Agentic Loops)
- **Inference:** Llama-3.3-70B-Versatile (via Groq LPU™ for <500ms latency)
- **Real-Time Search:** Tavily API (Search-Augmented Generation)
- **Logic:** Python 3.10+

## 📈 Impact & Differentiation
Unlike static tools (Cursor/ChatGPT), this framework:
- **Prevents Legacy Hallucinations:** By performing a "Librarian Audit" before every fix.
- **Ensures Zero-Human Intervention:** Autonomous recovery from cascading failures (where one fix triggers a new bug).
- **Optimized for Low-Compute:** Designed to run heavy-duty reasoning on standard consumer hardware via API orchestration.

## ⚙️ Installation & Usage
1. `pip install -r requirements.txt`
2. Configure `.env` with `GROQ_API_KEY` and `TAVILY_API_KEY`.
3. `python graph_agent.py`
