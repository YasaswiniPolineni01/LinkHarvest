from pydantic import BaseModel


class MatchResponse(BaseModel):
    supply_post_id: int
    buyer_id: int
    buyer_name: str
    business_name: str
    match_score: float