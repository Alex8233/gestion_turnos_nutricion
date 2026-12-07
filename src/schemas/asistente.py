from pydantic import BaseModel, Field, ConfigDict


class AsistenteRequest(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )

    pregunta: str = Field(
        min_length=3,
        max_length=1000
    )


class AsistenteResponse(BaseModel):

    respuesta: str