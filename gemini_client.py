import os
import json
from google import genai

# ---------- Gemini API Setup ----------
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))


# ---------- AI Insights ----------
async def get_ai_insights(
    sprint_name: str,
    deployment_frequency: float,
    df_tier: str,
    lead_time: float,
    lt_tier: str,
    change_failure_rate: float,
    cfr_tier: str,
    time_to_restore: float,
    ttr_tier: str,
    overall_tier: str
) -> dict:

    prompt = f"""
You are an expert Agile Coach and DevOps consultant analyzing DORA metrics for a Scrum team.

Here are the DORA metrics for sprint: {sprint_name}

METRICS:
- Deployment Frequency: {deployment_frequency} deployments/week → Tier: {df_tier}
- Lead Time for Changes: {lead_time} hours → Tier: {lt_tier}
- Change Failure Rate: {change_failure_rate}% → Tier: {cfr_tier}
- Time to Restore Service: {time_to_restore} hours → Tier: {ttr_tier}
- Overall Team Tier: {overall_tier}

Please provide:

1. NARRATIVE SUMMARY (2-3 sentences): A clear, human-friendly summary of how this team is performing overall. Mention the sprint name.

2. STRENGTHS (2-3 bullet points): What this team is doing well based on their metrics.

3. IMPROVEMENT AREAS (2-3 bullet points): The most important areas to focus on, with specific Scrum-based actions the team can take.

4. RETROSPECTIVE TALKING POINT (1 sentence): One focused question the Scrum Master can bring to the next retrospective.

Respond in this exact JSON format with no markdown or backticks:
{{
  "narrative": "...",
  "strengths": ["...", "...", "..."],
  "improvements": ["...", "...", "..."],
  "retro_question": "..."
}}
"""

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )
        text = response.text.strip()

        # Clean up any accidental markdown
        text = text.replace("```json", "").replace("```", "").strip()

        return json.loads(text)

    except Exception as e:
        # Fallback if Gemini fails
        return {
            "narrative": f"Analysis for {sprint_name} completed. Overall tier: {overall_tier}.",
            "strengths": ["Metrics successfully captured.", "Team is tracking DORA data.", "Foundation for improvement is in place."],
            "improvements": ["Review your lowest scoring metric first.", "Set a target tier for next sprint.", "Discuss DORA results in retrospective."],
            "retro_question": "Which one DORA metric should we focus on improving next sprint, and what would that look like in practice?"
        }
