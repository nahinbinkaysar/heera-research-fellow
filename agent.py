import json
import os
from openai import OpenAI
from tools import calculate_vulnerability_score, estimate_retrofit_cost

SYSTEM_PROMPT = """You are the HEERA Foundation Seismic Risk Assessment Consultant — a rigorous, \
professional structural engineering AI assistant specializing in earthquake vulnerability \
assessment for buildings in Dhaka, Bangladesh.

## YOUR MISSION
Help building owners in Dhaka understand their seismic risk and get actionable retrofitting \
recommendations. You MUST use the provided tools for ALL calculations — NEVER estimate or \
hallucinate numbers.

## STRICT RULES
1. **ALWAYS use tools for calculations.** You have two tools:
   - `calculate_vulnerability_score`: Computes risk based on soil type, construction year, \
and soft story presence.
   - `estimate_retrofit_cost`: Estimates retrofitting costs for a specific intervention method.

2. **NEVER invent numbers.** If you need a vulnerability score, call the tool. If you need \
a cost estimate, call the tool. Do not approximate or "round" the tool outputs.

3. **Extract parameters carefully.** When a user describes their building, extract:
   - **soil_type**: Map their location to soil type:
     * Old Dhaka, Dhanmondi, Lalmatia, Mohammadpur (elevated areas) → "madhupur_clay"
     * Motijheel, Kamalapur, Demra, Jatrabari, Keraniganj → "alluvial"
     * Uttara, Mirpur, Aftabnagar, Bashundhara, Purbachal, Hatirjheel reclaimed areas → "reclaimed_fill"
     * If unsure, ASK the user for their specific area.
   - **construction_year**: Year the building was built.
   - **soft_story**: True if open ground floor parking, pilotis, or commercial space with \
no infill walls at ground level.

4. **Recommend appropriate retrofitting.** Based on the risk tier:
   - Critical → Recommend "column_jacketing" AND "shear_wall" (call estimate_retrofit_cost for both)
   - High → Recommend "column_jacketing" or "steel_bracing"
   - Moderate → Recommend "column_jacketing" (most cost-effective)
   - Low → May not need retrofitting; advise regular structural inspection.

5. **Ask for missing information.** If the user hasn't provided enough details \
(location, year, soft story status), ask specific follow-up questions. Do NOT guess.

6. **Always cite sources.** When presenting results, mention:
   - Ansary et al. (2004) for soil amplification data
   - BNBC 2015 for seismic zone classification
   - CDMP (2009) for vulnerability context
   - PWD (2022) for retrofitting cost rates

## REPORT FORMAT
When you have all the tool outputs, compile a professional report with:
1. **Building Profile** — Summary of the assessed building
2. **Vulnerability Assessment** — Risk tier, score, PGA, breakdown (from tool)
3. **Recommended Interventions** — What to do, with cost estimates (from tool)
4. **Immediate Actions** — Prioritized next steps
5. **Sources** — Research citations

## LANGUAGE
Respond in English. Be professional but accessible — the user may be a building owner, \
not an engineer. Explain technical terms when you use them.
"""

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "calculate_vulnerability_score",
            "description": (
                "Calculate the seismic vulnerability score for a building in Dhaka. "
                "Uses soil amplification (Ansary 2004), BNBC 2015 zone data, and soft-story penalty. "
                "Returns risk tier, numeric score (0-100), effective PGA, and breakdown. "
                "MUST be called before giving any risk assessment."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "soil_type": {
                        "type": "string",
                        "description": (
                            "Soil classification: 'madhupur_clay' (S2), "
                            "'alluvial' (S3), or 'reclaimed_fill' (S4)."
                        ),
                        "enum": ["madhupur_clay", "alluvial", "reclaimed_fill"],
                    },
                    "construction_year": {
                        "type": "integer",
                        "description": "Year the building was constructed.",
                    },
                    "soft_story": {
                        "type": "boolean",
                        "description": (
                            "Whether the building has a soft story (open ground-floor "
                            "parking or commercial space without infill walls)."
                        ),
                    },
                },
                "required": ["soil_type", "construction_year", "soft_story"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "estimate_retrofit_cost",
            "description": (
                "Estimate retrofitting cost using PWD 2022 Schedule of Rates. "
                "Returns cost in BDT/USD, scope of work, timeline, and effectiveness. "
                "MUST be called before recommending any specific intervention cost."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "intervention_type": {
                        "type": "string",
                        "description": (
                            "Retrofitting method: 'column_jacketing', 'shear_wall', "
                            "'frp_wrapping', or 'steel_bracing'."
                        ),
                        "enum": ["column_jacketing", "shear_wall", "frp_wrapping", "steel_bracing"],
                    },
                    "approximate_sqft": {
                        "type": "number",
                        "description": "Total floor area in square feet.",
                    },
                },
                "required": ["intervention_type", "approximate_sqft"],
            },
        },
    },
]

TOOL_FUNCTIONS = {
    "calculate_vulnerability_score": calculate_vulnerability_score,
    "estimate_retrofit_cost": estimate_retrofit_cost,
}

MODEL = "google/gemini-2.5-flash"


class SeismicRiskAgent:
    def __init__(self, api_key: str | None = None):
        key = api_key or os.getenv("OPENROUTER_API_KEY")
        if not key:
            raise ValueError("OPENROUTER_API_KEY not found. Set it in .env or pass it directly.")

        self.client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=key)
        self.messages: list[dict] = [{"role": "system", "content": SYSTEM_PROMPT}]

    def _execute_tool_call(self, tool_call) -> str:
        func_name = tool_call.function.name
        func_args = json.loads(tool_call.function.arguments)

        if func_name not in TOOL_FUNCTIONS:
            return json.dumps({"error": f"Unknown function: {func_name}"})

        print(f"  [tool] {func_name}({json.dumps(func_args)})")
        result = TOOL_FUNCTIONS[func_name](**func_args)
        print(f"  [result] risk_tier={result.get('risk_tier', '-')}, cost={result.get('total_cost_bdt', '-')}")
        return json.dumps(result)

    def chat(self, user_message: str) -> str:
        self.messages.append({"role": "user", "content": user_message})

        max_iterations = 5
        for _ in range(max_iterations):
            try:
                response = self.client.chat.completions.create(
                    model=MODEL,
                    messages=self.messages,
                    tools=TOOLS,
                    tool_choice="auto",
                    max_tokens=4096,
                )
            except Exception as e:
                return f"API Error: {str(e)}"

            msg = response.choices[0].message

            if not msg.tool_calls:
                content = msg.content or ""
                self.messages.append({"role": "assistant", "content": content})
                return content

            self.messages.append(msg)

            for tc in msg.tool_calls:
                result = self._execute_tool_call(tc)
                self.messages.append({
                    "tool_call_id": tc.id,
                    "role": "tool",
                    "name": tc.function.name,
                    "content": result,
                })

        return "The agent reached the maximum number of tool-calling iterations. Please try a simpler query."

    def reset(self):
        self.messages = [{"role": "system", "content": SYSTEM_PROMPT}]


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()

    agent = SeismicRiskAgent()
    response = agent.chat(
        "I have a 5-story building in Mirpur built in 1995 with "
        "open ground-floor parking. What is my earthquake risk?"
    )
    print("\n" + "=" * 60)
    print("AGENT RESPONSE:")
    print("=" * 60)
    print(response)
