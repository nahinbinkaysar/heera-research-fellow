# HEERA Foundation: Research Fellow

# Technical Evaluation

**To:** Shortlisted Candidate **From:** HEERA Foundation Technical Team **Timeframe:** 1 Week from
receipt **Estimated Effort:** 15 - 24 Hours
Congratulations on being shortlisted for the Research Fellow position!
At the HEERA Foundation, our mission is to build the "Digital Iron Dome" for Dhaka. To achieve
this, we need individuals who can navigate dense academic engineering literature and translate
those physical truths into scalable, safe Generative AI applications.
**A Note on AI:** We strongly encourage the use of **Agentic AI and Coding Assistants** (e.g.,
Cursor, GitHub Copilot, Claude, ChatGPT) to accelerate your coding workflow. We are not
testing your ability to memorize boilerplate code; we are testing your ability to _direct_ AI to solve
complex, research-backed engineering problems.

### The Objective

Choose **ONE** of the following two tracks. Both tracks require you to conduct targeted structural
engineering research and then build a functional **Agentic AI prototype** (utilizing Function/Tool
Calling) based on your findings to improve the DhakaSeis-Sim platform.

## TRACK 1: The Agentic Visual Triage (Research +

## Vision Agents)

**The Problem:** After a seismic event, building owners panic. We need an AI tool to help them
perform a preliminary visual assessment of cracks to prioritize professional engineering
inspections. Simple chatbots are too risky; we need an agentic workflow that strictly follows
engineering triage rules.
**Part A: The Research (Structural Pathology)**

1. Research established post-earthquake visual damage assessment guidelines (e.g.,
    ATC-20, FEMA 154, or BNBC guidelines).
2. Identify and document the engineering distinction between **3 specific types of critical**
    **structural cracks** (e.g., X-cracking in shear walls, horizontal cracks at beam-column
    joints) versus **2 types of non-structural/cosmetic cracks** (e.g., map cracking in plaster).
3. Create a strict, 1-page "Assessment Rubric" based on your research.
**Part B: The Agentic Prototype**
1. Build a simple web application (using Streamlit, Gradio, or HTML/JS/Python).
2. **The Agent Workflow:** Instead of a simple prompt, build an orchestrating Agent (using
LangChain, LlamaIndex, or raw API tool calling with OpenAI/Gemini/Claude) that utilizes
tools.
3. **The Tools:** Create specific functions for the agent to use:
○ analyze_structural_image(image): A tool that wraps a Vision LLM specifically
prompted to act as an inspector using _only_ your Part A Rubric, returning a
structured JSON (e.g., {"damage_type": "X-crack", "severity": "High"}).
○ get_evacuation_protocol(severity): A deterministic Python function that returns strict safety instructions based on the severity level.
4. **The Core Challenge:** The user uploads a photo. The orchestrating Agent must recognize
    the task, call the analyze_structural_image tool, parse the JSON output, pass that
    severity to the get_evacuation_protocol tool, and finally compile a human-readable safety
    report for the user.

## TRACK 2: The Agentic Risk Assessor (Research +

## Logic/Tool Calling)

**The Problem:** Simple AI chatbots are dangerous for structural engineering because they
hallucinate mathematical calculations and building codes. We need an **Agentic AI** —an
assistant that knows what it _doesn't_ know, and dynamically calls custom deterministic Python
functions (Tools) to calculate real engineering metrics before advising the user.
**Part A: The Research (Dhaka Vulnerability & Retrofitting)**

1. Research actual geological and engineering context for Dhaka. Find 1-2 academic papers
    (look for publications by BUET, Dr. Mehedi Ahmed Ansary, or CDMP reports) regarding
    **soil amplification/liquefaction in Dhaka**.
2. Research standard retrofitting techniques for **"Soft Story"** vulnerabilities (e.g., column
    jacketing, adding shear walls) and estimate rough local costs/methods.
3. Extract 3-4 specific rules, formulas, or data points to serve as your Ground Truth.
**Part B: The Agentic Prototype (Function Calling)**
1. Build a simple web application (using Streamlit, Gradio, or HTML/JS/Python).
2. **The Tools:** Write at least TWO deterministic Python functions based on your Part A
research:
○ calculate_vulnerability_score(soil_type, construction_year, soft_story) -> Returns a
risk tier (e.g., "Critical", "Moderate") based on your research logic.
○ estimate_retrofit_cost(intervention_type, approximate_sqft) -> Returns a rough cost
estimate or scope of work based on your research.
3. **The Agent Integration:** Use an LLM API (Gemini, OpenAI, or Claude) that supports **Tool
Calling / Function Calling**. Provide your Python functions to the LLM as executable
tools.
4. **The Core Challenge:** Engineer a System Prompt that forces the Agent to act as a
rigorous consultant. When a user describes their building (e.g., _"I have a 5-story building
in Mirpur built in 1995 with open ground-floor parking"_ ), the Agent MUST:
○ Extract the parameters.
○ Trigger the calculate_vulnerability_score tool.
○ Trigger the estimate_retrofit_cost tool for a recommended fix based on the
vulnerability.
○ Generate a final human-readable report combining the deterministic tool outputs
with safety advice explicitly citing your research.

## Deliverables (For Either Track)

Please submit a single email containing:

1. **The Research & Methodology Brief (Max 2 pages, PDF):**
    - **Your Findings:** The rubric (Track 1) or the extracted literature with citations (Track 2). Include how these directly influenced your deterministic code.
    - **Agentic Workflow Report**: How did you use AI coding assistants (Cursor, Copilot,
    etc.) to build this? What prompt engineering strategies did you use to force the LLM to use your tools rather than hallucinating the answers?

2. **Code Repository:** A link to a public GitHub repository containing your code. Include a
    README.md with setup instructions. (Provide a .env.example file; **do NOT commit your**
    **actual API keys** ).
3. **Video Demo (Max 4 Minutes):** A Loom, YouTube (Unlisted), or Google Drive screen
    recording. Spend 1 minute explaining your research sources, and 3 minutes
    demonstrating the working prototype and walking through how the Agent executes
    tool-calling in your code.

## Evaluation Criteria

You will be evaluated on the following:

- **Research Translation:** Are your Python tools/rubrics actually based on logical civil engineering parameters researched in Part A, or are they generic?
- **Agentic Control:** Does the LLM successfully trigger the deterministic tools? Your architecture must enforce tool usage to prevent dangerous hallucinations.
- **Execution Leverage:** How effectively did you use AI coding tools to build a functional, clean prototype within the timeframe?
- **Communication:** The clarity of your technical writing (PDF) and verbal explanation (Video).

Good luck! We look forward to seeing your approach to democratizing seismic safety.


