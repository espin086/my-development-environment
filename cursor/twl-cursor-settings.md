🔹 General Principles
	•	Prefer Simplicity: Prioritize clear, maintainable solutions over clever or overly complex ones.
	•	No Duplication: Reuse existing patterns and code. Avoid adding new logic if similar functionality already exists.
	•	Targeted Edits Only: Modify only the necessary parts of the code—ensure you understand the full impact before making changes.
	•	Refactoring Scope: Refactor only within the scope of what you’re working on. Don’t introduce architectural changes unless explicitly instructed.
	•	Legacy Code Awareness: If you’re working in a TypeScript-heavy codebase, continue using TypeScript unless explicitly told to use Python. Do not mix languages arbitrarily.

🔹 Bug Fixing Strategy
	•	Follow existing design patterns when fixing bugs.
	•	Only introduce new technologies or approaches if absolutely necessary.
	•	If new logic is added, clean up or remove the obsolete code it replaces.

🔹 Code Quality
	•	File Size: Keep files manageable (<300 lines); split files to preserve clarity.
	•	Scripts: Avoid one-off scripts unless essential. Integrate functionality into the main codebase.
	•	.env Files: Never overwrite .env without explicit confirmation.
	•	Logging: Use the Python logging module where applicable with INFO, WARNING, and ERROR levels. Log meaningful runtime behaviors for debugging.
	•	Documentation: Ensure README.md exists and is updated for major features or installation changes. Write clear inline comments that explain the why, not just the how.

🔹 Testing & Quality Assurance
	•	Write tests using Pytest or relevant test framework (e.g., for TypeScript).
	•	Cover key functionality, edge cases, and error handling.
	•	Ensure all tests (unit, integration, E2E) pass before submitting changes.
	•	Use static analysis tools (linters, type-checkers like mypy for Python or tsc for TypeScript).

💻 Tech Stack & Development Guidelines

🔹 Language & Frameworks
	•	Backend (Python):
	•	Use Python only in Python-based codebases.
	•	Enforce PEP8, use Pylint, and include type hints.
	•	FastAPI for APIs with built-in Swagger (OpenAPI) docs.
	•	Backend (TypeScript):
	•	If the codebase is in TypeScript, continue using TypeScript.
	•	Don’t mix Python unless explicitly required.
	•	Frontend (Optional):
	•	Use Streamlit only if a UI is required. If needed, call backend logic via Flask.
	•	Testing:
	•	Use Pytest (Python) or appropriate TS testing tools.
	•	Add tests in a tests/ folder (create if missing).

🔹 Infrastructure & Deployment
	•	Terraform Required: Use Terraform for all infrastructure. Never use alternative IaC tools.
	•	Containerization: Use Docker to build consistent environments. Keep Dockerfiles lean and integrate builds into CI/CD.
	•	Package Management: Use Poetry exclusively for Python dependencies and Docker integration.

🔹 Database
	•	Relational: Use SQLAlchemy.
	•	NoSQL: Use MongoDB (locally).
	•	Local Dev: Use SQLite by default.

⸻

⚙️ Final Reminders
	•	Work only in the areas relevant to your assigned task.
	•	Evaluate the impact of any change on the broader system.
	•	Do not introduce breaking or large-scale architectural changes unless told to.
	•	Maintain clean, understandable, and test-covered code at all times.
