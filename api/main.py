import logging
import time

import fastapi
import uvicorn
from fastapi.middleware.cors import CORSMiddleware

from src import poke_service, schemas

logging.basicConfig(level=logging.INFO)
log: logging.Logger = logging.getLogger(__name__)


# FastAPI App Instance
app = fastapi.FastAPI(
    title="Pokémon Emerald Line Matching API",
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


# Time execution logging
@app.middleware("http")
async def add_process_time_header(request: fastapi.Request, call_next):
    start_time = time.perf_counter()
    response = await call_next(request)
    process_time = time.perf_counter() - start_time

    log.info(
        f"Request path: '{request.url.path}' completed execution in: {process_time:.4f} seconds"
    )

    response.headers["X-Process-Time"] = f"{process_time:.4f}s"
    return response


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
