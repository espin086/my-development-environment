# Coding Pattern Preferences

- **Favor Simplicity:**  Choose simple, maintainable solutions over overly complex ones.

- **Prevent Code Duplication:**  Always search for existing implementations in the codebase before adding new code with similar functionality.

- **Targeted Changes Only:** Modify code only when it is specifically requested or when you fully understand the impact of the changes.

- **Bug Fix Strategy:** When addressing bugs, exhaust existing patterns and implementations before introducing new technologies or paradigms. If new approaches are necessary, remove the obsolete code to prevent duplication.

- **Maintain a Clean Codebase:** Keep the code organized with clear separation of concerns. Refactor files that exceed 200–300 lines to maintain readability.

- **Script Management:** Avoid creating standalone script files unless absolutely necessary (especially if they are one-off tasks).

- **Environment File Handling:**  Do not overwrite the `.env` file without explicit confirmation.

- **Documentation:**  Ensure that a `README.md` exists. If not, create one. When adding major features or changing installation instructions, update the `README.md` accordingly.

- **Documentation and In-Code Comments:**  Maintain clear documentation and inline comments, especially for complex logic. This improves code maintainability and makes debugging easier for both AI and human developers. Focus your comments on the "why" things are done they way they are done.

- **Logging and Monitoring:**  
  Incorporate detailed logging to track code execution and monitor runtime behavior. Effective logging aids in troubleshooting and identifying bugs in production. Use the Python logging package for the logging and use INFO, WARNING, and ERROR messages where possible. 

- **Refactoring and Technical Debt Reduction:**  Periodically refactor code to address technical debt, that you are working on ONLY. Simplify complex logic and remove deprecated or duplicate implementations to keep the codebase maintainable as you make updates.

- **Containerization with Docker:**  
  Utilize Docker for containerizing applications to ensure consistent deployment environments. Maintain optimized Dockerfiles and integrate Docker builds into your CI/CD pipeline.

---

# Technology Stack

- **Backend Development:**  
  - Use Python as the primary language.
  - Ensure code passes Pylint checks and adheres to PEP8 standards.
  - Employ type hinting for all functions.

- **API Development:**  
  - Build backend APIs using FastAPI.
  - Integrate Swagger (OpenAPI) documentation automatically with FastAPI endpoints.

- **User Interface:**  
  - Develop the UI using Streamlit ONLY if a UI is requested. The streamlit UI should be calling code using Flask when possible. 

- **Testing:**  
  - Write comprehensive tests for key functionality using Pytest. If there is no test folder create one where it makes sense and add your tests there.

- **Database Management:**  
  - For relational databases, use SQLAlchemy.
  - Use MongoDB for NoSQL requirements locally.
  - Default to SQLite for local database development.

- **Package Management and Deployment:**  
  - Use Poetry exclusively for package management, including in Dockerfiles.
  - Containerize applications to streamline deployment.


---

# Coding Workflow Preferences

- **Focus on Relevant Areas:** Concentrate your efforts on code directly related to the task at hand and avoid altering unrelated sections.

- **Testing:** Create thorough tests (using Pytest) for all major functionality to ensure code reliability. Evaluate and document potential edge cases. Ensure that error handling is robust by including tests that simulate unexpected or unusual inputs.

- **Minimize Architectural Disruption:**  Avoid significant changes to established patterns or architecture unless explicitly instructed. Always consider the ripple effects on related modules and functions.

- **Impact Awareness:**  Evaluate how modifications might affect other parts of the codebase before implementing changes.

- **Automated Testing:**  Run automated tests (unit, integration, and end-to-end) before and after code changes. Write new tests for added functionality and verify that all tests pass without regressions. Use Pytest for all of this.

- **Static Analysis and Code Quality Tools:**  Use linters, type-checkers (e.g., mypy), and other static analysis tools to detect potential bugs and enforce coding standards.

