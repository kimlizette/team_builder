import logging

import fastapi
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from pathlib import Path
from tensorflow.keras.models import load_model
import joblib

from src import schemas, poke_service

logging.basicConfig(level=logging.INFO)
log: logging.Logger = logging.getLogger(__name__)

ai_assets_path: Path = Path("storage")

# AI Assets
log.debug("Loading AI assets")
model = load_model(ai_assets_path / "matchup_evaluator.keras", compile=False)
scaler = joblib.load(ai_assets_path / "stat_scaler.pkl")


# FastAPI App Instance
app = fastapi.FastAPI(
    title="Pokémon Emerald Team Builder API",
    description="Runs the full engineering pipeline and returns team responses.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/api/generate-team", response_model=schemas.TeamGenerationResponse)
def generate_counter_teams(payload: schemas.TeamGenerationRequest):
    #  Parameters from request
    starter_id = payload.starter
    encounter_id = str(payload.encounter).lower()
    custom_team_ids = payload.custom

    encounter_log = (
        f"Custom team: {custom_team_ids}"
        if encounter_id.lower() == "custom"
        else f"Encounter: {encounter_id}"
    )

    log.info(f"API Triggered: Starter: {starter_id} | {encounter_log}")

    try:
        response_data = poke_service.run_team_generation_pipeline(
            starter_id=starter_id,
            encounter_id=encounter_id,
            custom=custom_team_ids,
        )
        return response_data

    except Exception as pipeline_error:
        log.critical(
            f"Pipeline crashed during execution phase within endpoint: {str(pipeline_error)}"
        )
        raise fastapi.HTTPException(
            status_code=500,
            detail=f"Internal Recommendation Engine Pipeline Error: {str(pipeline_error)}",
        )


if __name__ == "__main__":
    uvicorn.run(
        "main:app", host="localhost", port=8000, reload=True
    )  # http://localhost:8000
