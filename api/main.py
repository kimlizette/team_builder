import json
import logging
import os
import time
from pathlib import Path

import fastapi
import pandas as pd
import uvicorn
from fastapi.middleware.cors import CORSMiddleware

from src import poke_service, schemas

logging.basicConfig(level=logging.INFO)
log: logging.Logger = logging.getLogger(__name__)

API_DIR = Path(__file__).resolve().parent
REPO_ROOT = API_DIR.parent
SERVER_DATA_DIR = REPO_ROOT / "server" / "server"


def _load_static_frontend_data() -> tuple[dict, list[dict]]:
    encounters_path = SERVER_DATA_DIR / "data" / "encounters.json"
    hoenn_dex_path = SERVER_DATA_DIR / "hoenn_dex.json"
    pokemon_csv_path = API_DIR / "storage" / "pokemon_clean.csv"

    with open(encounters_path, "r", encoding="utf-8") as f:
        encounters = json.load(f)

    with open(hoenn_dex_path, "r", encoding="utf-8") as f:
        hoenn_ids = set(json.load(f).get("hoenn_regional_dex", []))

    pokemon_df = pd.read_csv(pokemon_csv_path)
    pokemon_map: dict[int, dict] = {}
    for _, row in pokemon_df.iterrows():
        pid_val = row.get("pid")
        name_val = row.get("name")
        if pd.isna(pid_val) or pd.isna(name_val):
            continue
        pid = int(pid_val)
        if pid not in hoenn_ids or pid in pokemon_map:
            continue

        types = [str(row["type1"]).strip()]
        type2 = row.get("type2")
        if pd.notna(type2) and str(type2).strip():
            types.append(str(type2).strip())

        display_name = str(name_val).strip()
        display_name = display_name[:1].upper() + display_name[1:]
        pid_str = str(pid)
        pokemon_map[pid] = {
            "id": pid_str,
            "text": f"#{pid_str} - {display_name}",
            "pokedex_id": pid_str,
            "name": display_name,
            "type": types,
        }

    pokemon_list = [pokemon_map[pid] for pid in sorted(pokemon_map.keys())]
    return encounters, pokemon_list


ENCOUNTER_DATA, HOENN_POKEMON_LIST = _load_static_frontend_data()


def _get_rival_pokemon(encounter_name: str, user_starter: str | None) -> list:
    starter_key = (user_starter or "Treecko").lower()
    encounter = ENCOUNTER_DATA.get(encounter_name, {})
    variations = encounter.get("variations")
    if variations:
        if starter_key in variations:
            return variations[starter_key]["pokemon"]
        return variations["treecko"]["pokemon"]
    return encounter.get("pokemon", [])


# FastAPI App Instance
app = fastapi.FastAPI(
    title="Pokémon Emerald Line Matching API",
    description="Runs the full engineering pipeline and returns team responses.",
    version="1.0.0",
)

cors_origins_env = os.getenv("CORS_ORIGINS", "*")
allowed_origins = (
    ["*"]
    if cors_origins_env.strip() == "*"
    else [origin.strip() for origin in cors_origins_env.split(",") if origin.strip()]
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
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


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.get("/api/encounters")
def get_encounters():
    return list(ENCOUNTER_DATA.keys())


@app.get("/api/pokemon")
def get_pokemon():
    return HOENN_POKEMON_LIST


@app.get("/api/encounter/{encounter_name:path}")
def get_encounter(encounter_name: str, starter: str | None = None):
    encounter = ENCOUNTER_DATA.get(encounter_name)
    if not encounter:
        raise fastapi.HTTPException(status_code=404, detail="Encounter not found")

    if "May/Brendan" in encounter_name:
        encounter = dict(encounter)
        encounter["pokemon"] = _get_rival_pokemon(encounter_name, starter)

    return encounter


@app.post("/api/generate-team", response_model=schemas.TeamGenerationResponse)
def generate_counter_teams(payload: schemas.TeamGenerationRequest):
    # Parameters from request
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
    port = int(os.getenv("PORT", "8000"))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)
