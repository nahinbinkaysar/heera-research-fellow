"""
Deterministic Engineering Tools for Dhaka Seismic Risk Assessment

Research Sources:
1. Ansary et al. (2004) — Soil amplification: S2=1.2x, S3=1.8x, S4=2.4x
2. CDMP (2009) — BNBC 2015 Zone 2 PGA=0.20g, vulnerability survey data
3. Ansary & Noor (2018) — Liquefaction susceptibility in reclaimed areas
4. PWD Bangladesh (2022) — Retrofitting Schedule of Rates
"""

# Soil amplification factors — Ansary et al. (2004)
SOIL_AMPLIFICATION = {
    "madhupur_clay":  1.2,  # S2
    "alluvial":       1.8,  # S3
    "reclaimed_fill": 2.4,  # S4
}

BASE_PGA_G = 0.20  # BNBC 2015, Zone 2

BNBC_1993_YEAR = 1993
BNBC_2006_YEAR = 2006
BNBC_2015_YEAR = 2015

# PWD Schedule of Rates 2022 (BDT per sqft)
RETROFIT_COSTS_PER_SQFT_BDT = {
    "column_jacketing": 1450,
    "shear_wall":       2200,
    "frp_wrapping":     3500,
    "steel_bracing":    1800,
}



def calculate_vulnerability_score(
    soil_type: str,
    construction_year: int,
    soft_story: bool,
) -> dict:
    soil_type = soil_type.lower().strip()
    if soil_type not in SOIL_AMPLIFICATION:
        valid = ", ".join(SOIL_AMPLIFICATION.keys())
        return {"error": f"Invalid soil_type '{soil_type}'. Must be one of: {valid}",
                "risk_tier": "Unknown", "vulnerability_score": -1}

    amplification = SOIL_AMPLIFICATION[soil_type]
    effective_pga = round(BASE_PGA_G * amplification, 3)

    score = 0.0

    # Soil component (0-30 pts)
    soil_score = (amplification / 2.4) * 30
    score += soil_score

    # Code compliance component (0-35 pts)
    if construction_year < BNBC_1993_YEAR:
        code_compliance = "Pre-code: No seismic design provisions (built before BNBC 1993)"
        age_score = 35
    elif construction_year < BNBC_2006_YEAR:
        code_compliance = "Early code: Built under BNBC 1993 (basic seismic provisions, PGA 0.15g)"
        age_score = 22
    elif construction_year < BNBC_2015_YEAR:
        code_compliance = "Interim code: Built under BNBC 2006 (improved but pre-current standard)"
        age_score = 12
    else:
        code_compliance = "Current code: Built under BNBC 2015 (Zone 2, PGA 0.20g)"
        age_score = 5
    score += age_score

    # Soft story component (0-35 pts)
    if soft_story:
        soft_story_score = 35
        soft_story_detail = (
            "CRITICAL: Open ground floor creates stiffness discontinuity. "
            "Leading cause of pancake collapse in Dhaka-type RC frames (CDMP 2009)."
        )
    else:
        soft_story_score = 0
        soft_story_detail = "No soft story irregularity detected."
    score += soft_story_score

    score = round(min(score, 100), 1)

    if score >= 70:
        risk_tier = "Critical"
    elif score >= 50:
        risk_tier = "High"
    elif score >= 30:
        risk_tier = "Moderate"
    else:
        risk_tier = "Low"

    soil_labels = {
        "madhupur_clay": "Madhupur Clay (BNBC Class S2)",
        "alluvial": "Alluvial Soil (BNBC Class S3)",
        "reclaimed_fill": "Reclaimed/Filled Land (BNBC Class S4)",
    }

    details = (
        f"Building assessed on {soil_labels[soil_type]} with "
        f"amplification factor {amplification}x. "
        f"Site-adjusted PGA = {effective_pga}g "
        f"(base Dhaka PGA = {BASE_PGA_G}g per BNBC 2015 Zone 2). "
        f"Construction year {construction_year}: {code_compliance}. "
        f"Soft story: {soft_story_detail} "
        f"Composite vulnerability score: {score}/100 → Risk Tier: {risk_tier}."
    )

    return {
        "risk_tier": risk_tier,
        "vulnerability_score": score,
        "effective_pga": effective_pga,
        "amplification_factor": amplification,
        "code_compliance": code_compliance,
        "soft_story_present": soft_story,
        "soft_story_detail": soft_story_detail,
        "score_breakdown": {
            "soil_risk": round(soil_score, 1),
            "age_risk": round(age_score, 1),
            "soft_story_risk": round(soft_story_score, 1),
        },
        "details": details,
    }


def estimate_retrofit_cost(
    intervention_type: str,
    approximate_sqft: float,
) -> dict:
    intervention_type = intervention_type.lower().strip()

    if intervention_type not in RETROFIT_COSTS_PER_SQFT_BDT:
        valid = ", ".join(RETROFIT_COSTS_PER_SQFT_BDT.keys())
        return {"error": f"Invalid intervention_type '{intervention_type}'. Must be one of: {valid}",
                "total_cost_bdt": -1}

    if approximate_sqft <= 0:
        return {"error": "approximate_sqft must be positive.", "total_cost_bdt": -1}

    cost_per_sqft = RETROFIT_COSTS_PER_SQFT_BDT[intervention_type]
    total_bdt = round(cost_per_sqft * approximate_sqft)

    interventions = {
        "column_jacketing": {
            "description": "RC Column Jacketing — most common and cost-effective seismic retrofit for soft-story buildings.",
            "scope_of_work": (
                "1. Remove plaster from existing columns\n"
                "2. Drill and install dowel bars\n"
                "3. Place new reinforcement and ties\n"
                "4. Pour concrete jacket (min 75mm thickness)\n"
                "5. Cure for 28 days"
            ),
            "timeline_estimate": "4-8 weeks",
            "effectiveness": "Increases column shear and flexural capacity by 40-60%.",
        },
        "shear_wall": {
            "description": "RC Shear Walls — provides lateral stiffness, most effective for soft-story elimination.",
            "scope_of_work": (
                "1. Identify optimal wall locations (building core)\n"
                "2. Cut existing slab at connection points\n"
                "3. Install foundation (may need micro-piling)\n"
                "4. Place reinforcement and pour RC wall\n"
                "5. Connect to existing frame at each floor"
            ),
            "timeline_estimate": "8-16 weeks",
            "effectiveness": "Increases lateral stiffness by 200-400%. Eliminates soft story.",
        },
        "frp_wrapping": {
            "description": "FRP Wrapping — premium, minimally-invasive carbon/glass fiber sheets bonded to columns.",
            "scope_of_work": (
                "1. Prepare column surface (grinding, cleaning, priming)\n"
                "2. Apply epoxy adhesive\n"
                "3. Wrap FRP sheets (2-4 layers)\n"
                "4. Apply UV protection finish coat\n"
                "5. No curing time — immediate use"
            ),
            "timeline_estimate": "2-4 weeks, minimal disruption",
            "effectiveness": "Increases column confinement and ductility by 30-50%.",
        },
        "steel_bracing": {
            "description": "Steel X-Bracing — external/internal braces for soft-story ground floors.",
            "scope_of_work": (
                "1. Design bracing layout (X or V configuration)\n"
                "2. Install base plates and anchor bolts\n"
                "3. Erect steel bracing and gusset plates\n"
                "4. Bolt/weld connections to existing frame\n"
                "5. Apply corrosion protection"
            ),
            "timeline_estimate": "3-6 weeks",
            "effectiveness": "Increases lateral resistance by 100-200% at soft story level.",
        },
    }

    info = interventions[intervention_type]

    return {
        "intervention_type": intervention_type,
        "approximate_sqft": approximate_sqft,
        "cost_per_sqft_bdt": cost_per_sqft,
        "total_cost_bdt": total_bdt,
        "description": info["description"],
        "scope_of_work": info["scope_of_work"],
        "timeline_estimate": info["timeline_estimate"],
        "effectiveness": info["effectiveness"],
        "source": "PWD Bangladesh — Retrofitting Schedule of Rates 2022",
    }


if __name__ == "__main__":
    print("=== Vulnerability Score Test ===")
    r = calculate_vulnerability_score("reclaimed_fill", 1995, True)
    for k, v in r.items():
        print(f"  {k}: {v}")

    print("\n=== Retrofit Cost Test ===")
    r = estimate_retrofit_cost("column_jacketing", 5000)
    for k, v in r.items():
        print(f"  {k}: {v}")
