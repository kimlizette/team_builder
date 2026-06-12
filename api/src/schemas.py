import pydantic


class TeamGenerationRequest(pydantic.BaseModel):
    starter: int
    encounter: str
    custom: list[int] | None = None


class PokemonMember(pydantic.BaseModel):
    name: str
    type: list[str]
    pokedexId: int


class TeamOption(pydantic.BaseModel):
    name: str
    team: list[PokemonMember]


class TeamGenerationResponse(pydantic.BaseModel):
    teams: list[TeamOption]
    items: list[str]
    berries: list[str]
    tips: list[str]
