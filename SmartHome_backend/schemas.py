from pydantic import BaseModel, Field
# the fields should be the same as the ArduinoJson keys, otherwise the data will not be parsed correctly
class SensorPayload(BaseModel):
    Temperature: float = Field(..., description="Temperature in grad Celsius")
    LightLevel: int = Field(..., description="Light Level in percent (0-100)")
    Motion: bool = Field(..., description="Motion detected (true/false)")
    Sound: bool = Field(..., description="Sound detected (true/false)")
    class Config:
        json_schema_extra = {
            "example": {
                'Temperature': 22.5,
                'LightLevel': 75,
                'Motion': True,
                'Sound': False
            }
        }


