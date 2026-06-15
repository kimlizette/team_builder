import logging

import fastapi
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from src import schemas, poke_service

logging.basicConfig(level=logging.DEBUG)
log: logging.Logger = logging.getLogger(__name__)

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


# Endpoints
@app.post("/api/generate-team", response_model=schemas.TeamGenerationResponse)
def generate_counter_teams(payload: schemas.TeamGenerationRequest):
    """
    POST Endpoint: Runs the complete data scraping, cleaning, EDA,
    and feature engineering pipeline sequentially, then returns the
    response contract model.
    """
    #  Parameters from request
    starter_id = payload.starter
    encounter_id = str(payload.encounter).lower()
    custom_team_ids = payload.custom
    # rival = str(payload.rival) - TODO future

    log.info(f"API Triggered: Starter: {starter_id} | Encounter: {encounter_id} | Custom: {custom_team_ids}")

    try:
        response_data = poke_service.run_team_generation_pipeline(
            starter_id=starter_id,
            encounter_id=encounter_id,
            custom=custom_team_ids,
            # rival_id  - TODO future,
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


# Server boot wrapper initialization
if __name__ == "__main__":
    # Boots server on localhost http://localhost:8000
    uvicorn.run("main:app", host="localhost", port=8000, reload=True)
