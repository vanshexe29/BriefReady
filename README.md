\# BriefReady

\### From vague client requests to execution-ready project briefs.



\*\*Ask Before You Build.\*\*



BriefReady is an AI-powered project brief analysis tool designed to help freelancers and developers understand unclear client requirements before starting development.



Clients often describe projects using incomplete or ambiguous language. Starting development without clarifying these details can lead to misunderstandings, scope changes, wasted time, and additional costs.



BriefReady helps solve this problem by converting unstructured client requests into structured, reviewable project briefs.



\## Key Features



\- \*\*AI-Powered Requirement Extraction:\*\* Extracts project requirements from natural-language client messages.

\- \*\*Evidence-Based Analysis:\*\* Preserves original client statements as evidence for extracted requirements.

\- \*\*Requirement Classification:\*\* Separates confirmed requirements, unclear details, and missing decisions.

\- \*\*Conflict Detection:\*\* Identifies potentially conflicting requirement statements for review.

\- \*\*Deliverables Checklist:\*\* Organises project requirements into an actionable checklist.

\- \*\*Client Clarification Questions:\*\* Generates questions to resolve missing or ambiguous information.

\- \*\*Editable Final Brief:\*\* Allows freelancers to review and modify the proposed brief before sharing it.

\- \*\*Readiness Assessment:\*\* Provides a project readiness status and checklist coverage indicator.



\## How It Works



1\. Paste the client's original project description.

2\. The AI extracts relevant project requirements.

3\. The rule-based decision engine classifies extracted information.

4\. BriefReady identifies unclear details and missing decisions.

5\. A deliverables checklist and clarification questions are generated.

6\. Review and edit the final brief before sharing it with the client.



\## Technology Stack



\- Python

\- Streamlit

\- Google Gemini API

\- Pytest

\- Git and GitHub



\## System Architecture



\*\*Client Input → Gemini AI Extraction → Structured Requirement Data → Rule-Based Decision Engine → Project Analysis → Editable Final Brief\*\*



The AI handles natural-language understanding and requirement extraction, while deterministic validation logic handles classification and project review.



The freelancer remains responsible for reviewing and approving the final requirements.



\## Project Structure



```text

BriefReady/

│

├── app.py

├── requirements.txt

├── README.md

│

├── prompts/

│   └── module0\_smoke\_test.txt

│

├── src/

│   ├── core/

│   │   ├── brief\_service.py

│   │   ├── checklist.py

│   │   └── decision\_engine.py

│   │

│   ├── models/

│   └── utils/

│       └── config.py

│

└── tests/

&#x20;   ├── test\_gemini\_client.py

&#x20;   ├── test\_checklist.py

&#x20;   └── test\_decision\_engine.py

```



\## Local Setup



\### 1. Clone the repository



```bash

git clone https://github.com/vanshexe29/BriefReady.git

cd BriefReady

```



\### 2. Create a virtual environment



```bash

python -m venv .venv

```



Activate it on Windows:



```bash

.venv\\Scripts\\activate

```



\### 3. Install dependencies



```bash

pip install -r requirements.txt

```



\### 4. Configure the Gemini API key



Create a `.streamlit/secrets.toml` file:



```toml

GEMINI\_API\_KEY = "YOUR\_GEMINI\_API\_KEY"

GEMINI\_MODEL = "gemini-3.5-flash-lite"

```



Never commit API keys or secret files to GitHub.



\### 5. Run the application



```bash

streamlit run app.py

```



\## Run Tests



Execute the automated test suite:



```bash

python -m pytest -q

```



\## Project Links



\- \*\*Live Application:\*\* https://briefready-jdmmczksbpy6xsb4suti5e.streamlit.app/

\- \*\*GitHub Repository:\*\* https://github.com/vanshexe29/BriefReady



\## Design Philosophy



BriefReady follows a simple principle:



\*\*AI understands. Rule Engine validates. Freelancer decides.\*\*



The goal is not to replace human decision-making but to help freelancers ask the right questions before development begins.



\## Important Note



AI-generated requirements and clarification questions are proposals. Users should review the extracted evidence and approve the final brief before sharing it with clients.

