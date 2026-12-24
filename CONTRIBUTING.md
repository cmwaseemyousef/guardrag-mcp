# Contributing to GuardRAG MCP

Contributions are welcome! Here's how you can help improve GuardRAG MCP:

1. **Fork the repository** and create a new branch (`git checkout -b feature/your-feature`).
2. **Set up your local environment**:
   ```bash
   python -m venv venv
   # Windows: venv\Scripts\activate | Linux/Mac: source venv/bin/activate
   pip install -r requirements.txt
   ```
3. **Make your changes** and keep functions lightweight and well-documented.
4. **Run tests & security checks** before committing:
   ```bash
   python -m pytest -v
   python -m evals.run_eval
   bandit -r app/ mcp_server.py
   ```
5. **Open a Pull Request** describing what you changed and why.
