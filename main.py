from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from gemini_client import get_ai_insights
import uvicorn

app = FastAPI(title="DORA Metrics Dashboard")

templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")


# ---------- DORA Input Model ----------
class DoraInput(BaseModel):
    sprint_name: str
    deployment_frequency: float      # deployments per week
    lead_time_for_changes: float     # hours
    change_failure_rate: float       # percentage (e.g. 10 for 10%)
    time_to_restore_service: float   # hours


# ---------- DORA Tier Classification ----------
def classify_deployment_frequency(value: float) -> str:
    if value >= 7:
        return "Elite"
    elif value >= 1:
        return "High"
    elif value >= 0.25:
        return "Medium"
    else:
        return "Low"

def classify_lead_time(value: float) -> str:
    if value < 1:
        return "Elite"
    elif value <= 168:       # up to 1 week
        return "High"
    elif value <= 720:       # up to 1 month
        return "Medium"
    else:
        return "Low"

def classify_change_failure_rate(value: float) -> str:
    if value <= 5:
        return "Elite"
    elif value <= 10:
        return "High"
    elif value <= 15:
        return "Medium"
    else:
        return "Low"

def classify_time_to_restore(value: float) -> str:
    if value < 1:
        return "Elite"
    elif value <= 24:
        return "High"
    elif value <= 168:
        return "Medium"
    else:
        return "Low"

TIER_SCORE = {"Elite": 4, "High": 3, "Medium": 2, "Low": 1}

def overall_tier(tiers: list) -> str:
    avg = sum(TIER_SCORE[t] for t in tiers) / len(tiers)
    if avg >= 3.5:
        return "Elite"
    elif avg >= 2.5:
        return "High"
    elif avg >= 1.5:
        return "Medium"
    else:
        return "Low"


# ---------- Routes ----------
@app.get("/")
async def home(request: Request):
    return templates.TemplateResponse(request, "index.html")

@app.post("/analyze")
async def analyze(data: DoraInput):
    # Classify each metric
    df_tier = classify_deployment_frequency(data.deployment_frequency)
    lt_tier = classify_lead_time(data.lead_time_for_changes)
    cfr_tier = classify_change_failure_rate(data.change_failure_rate)
    ttr_tier = classify_time_to_restore(data.time_to_restore_service)

    tiers = [df_tier, lt_tier, cfr_tier, ttr_tier]
    team_tier = overall_tier(tiers)

    # Get AI insights from Gemini
    ai_insights = await get_ai_insights(
        sprint_name=data.sprint_name,
        deployment_frequency=data.deployment_frequency,
        df_tier=df_tier,
        lead_time=data.lead_time_for_changes,
        lt_tier=lt_tier,
        change_failure_rate=data.change_failure_rate,
        cfr_tier=cfr_tier,
        time_to_restore=data.time_to_restore_service,
        ttr_tier=ttr_tier,
        overall_tier=team_tier
    )

    return JSONResponse({
        "sprint_name": data.sprint_name,
        "overall_tier": team_tier,
        "metrics": {
            "deployment_frequency": {
                "value": data.deployment_frequency,
                "unit": "deployments/week",
                "tier": df_tier
            },
            "lead_time_for_changes": {
                "value": data.lead_time_for_changes,
                "unit": "hours",
                "tier": lt_tier
            },
            "change_failure_rate": {
                "value": data.change_failure_rate,
                "unit": "%",
                "tier": cfr_tier
            },
            "time_to_restore_service": {
                "value": data.time_to_restore_service,
                "unit": "hours",
                "tier": ttr_tier
            }
        },
        "ai_insights": ai_insights
    })


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8080, reload=True)
