# HEERA Foundation — Agentic Seismic Risk Assessor

> **Track 2: Agentic Risk Assessor (Research + Logic/Tool Calling)**
> DhakaSeis-Sim Platform — Research Fellow Technical Evaluation

An AI-powered seismic risk assessment tool for buildings in Dhaka, Bangladesh. Built with agentic function calling — the LLM is constrained to use deterministic, research-backed Python tools rather than generating engineering calculations.

*YouTube: [https://youtu.be/awxUflsitOY](https://youtu.be/awxUflsitOY)*

---

## Architecture

```
User describes building
        |
        v
+---------------------------+
|   Gemini 2.5 Flash        |
|   via OpenRouter          |
|   (System prompt forces   |
|    tool usage)            |
|                           |
|   Extracts parameters:    |
|   - soil_type             |
|   - construction_year     |
|   - soft_story            |
|   - approximate_sqft      |
+-----------+---------------+
            | Function Calls
            v
+-------------------------------------------------+
|              Deterministic Tools                |
|                                                 |
|  calculate_vulnerability_score()                |
|  - Soil amplification (Ansary 2004)             |
|  - BNBC 2015 Zone 2 PGA = 0.20g                 |
|  - Code compliance check                        |
|  - Soft story penalty                           |
|                                                 |
|  estimate_retrofit_cost()                       |
|  - PWD 2022 Schedule of Rates                   |
|  - Column jacketing: BDT 1,450/sqft             |
|  - Shear walls: BDT 2,200/sqft                  |
|  - FRP wrapping: BDT 3,500/sqft                 |
|  - Steel bracing: BDT 1,800/sqft                |
+-----------+-------------------------------------+
            | Structured Results
            v
+---------------------------+
|   Gemini 2.5 Flash        |
|   Compiles final report   |
|   with citations          |
+-----------+---------------+
            |
            v
   Professional Risk Report
   (with tool outputs + citations)
```

## Research Sources (Ground Truth)

| #   | Source | Key Data Extracted |
| --- | ------ | ------------------ |
| 1   | Ansary, M.A. et al. (2004). "Site Amplification Characteristics of Dhaka City." _JCE-IEB_, Vol. 32(1). | Soil amplification factors: S2=1.2x, S3=1.8x, S4=2.4x |
| 2   | CDMP (2009). "Seismic Risk Assessment of Dhaka, Chittagong and Sylhet." Ministry of Disaster Management. | BNBC zoning, pre-code building vulnerability, predominant soil classes D/E |
| 3   | Ansary, M.A. & Noor, M.A. (2018). "Development of Liquefaction Potential Map of Dhaka City Using SPT Test." BUET. | Liquefaction-prone areas: Uttara, Mirpur, reclaimed zones |
| 4   | PWD Bangladesh (2022). "Retrofitting Schedule of Rates 2022." | Column jacketing: BDT 43,326/column, BDT 1,450/sqft baseline rate |

## Setup and Installation

### Prerequisites

- Python 3.11+
- An OpenRouter API key ([get one here](https://openrouter.ai/keys))

### Installation

```bash
git clone https://github.com/nahinbinkaysar/heera-research-fellow.git
cd heera-research-fellow

python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

pip install -r requirements.txt

cp .env.example .env
# Edit .env and add your OPENROUTER_API_KEY
```

### Running the Application

```bash
streamlit run app.py
```

The application will open at `http://localhost:8501`.

### Example Interaction

> **User:** "I have a 5-story building in Mirpur built in 1995 with open ground-floor parking. What is my earthquake risk?"
>
> **Agent:**
>
> 1. Extracts: soil_type=reclaimed_fill, year=1995, soft_story=True
> 2. Calls `calculate_vulnerability_score` — Risk: Critical (92.0/100)
> 3. Calls `estimate_retrofit_cost` for column_jacketing — BDT 7,250,000
> 4. Calls `estimate_retrofit_cost` for shear_wall — BDT 11,000,000
> 5. Compiles a professional report with research citations

## Project Structure

```
heera-research-fellow/
├── app.py              # Streamlit web interface
├── agent.py            # OpenRouter agent with function calling
├── tools.py            # Deterministic engineering tools (research-backed)
├── requirements.txt    # Python dependencies
├── .env.example        # Environment variable template
├── .gitignore          # Git ignore rules
└── README.md
```

## How Agentic Control Works

The central challenge is preventing the LLM from hallucinating engineering calculations. The following mechanisms enforce tool usage:

1. **System Prompt Engineering** — The system prompt explicitly instructs the model to never invent numbers and to call tools for all calculations.

2. **OpenAI-Compatible Function Calling** — Tool declarations are provided in OpenAI format via OpenRouter, allowing the model to emit structured function calls instead of free-text responses.

3. **Deterministic Tools** — Both `calculate_vulnerability_score` and `estimate_retrofit_cost` are pure Python functions with no LLM involvement. They use hardcoded constants derived from the referenced research.

4. **Automatic Tool Loop** — The agent handles the multi-turn cycle: User message → LLM → Function call → Local execution → Function response → LLM → Final text report.

## AI Tools Used in Development

This project was built using:

- **Cursor** (AI coding assistant) — for code generation, architecture design, and research synthesis
- **Google Search** — for locating and validating academic sources

AI tools were directed with specific engineering context to ensure the code reflects published research rather than generic assumptions.

## Disclaimer

This tool provides preliminary risk assessment only. It is not a substitute for professional structural engineering inspection. Always consult a licensed structural engineer for actual building assessments.

---

_Built for the HEERA Foundation Research Fellow Technical Evaluation — Track 2: Agentic Risk Assessor_
