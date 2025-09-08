from __future__ import annotations

from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field, ConfigDict, PositiveFloat, NonNegativeFloat


class Sex(str, Enum):
    male = "male"
    female = "female"


class ActivityLevel(str, Enum):
    sedentary = "sedentary"  # little or no exercise
    light = "light"  # light exercise/sports 1-3 days/week
    moderate = "moderate"  # moderate exercise/sports 3-5 days/week
    active = "active"  # hard exercise/sports 6-7 days a week


class Goal(str, Enum):
    cut = "cut"
    recomp = "recomp"
    bulk = "bulk"


class UserProfile(BaseModel):
    model_config = ConfigDict(extra="forbid")

    age_years: int = Field(ge=14, le=90)
    sex: Sex
    height_cm: PositiveFloat
    weight_kg: PositiveFloat
    body_fat_pct: Optional[float] = Field(default=None, ge=3.0, le=60.0)


class Constraints(BaseModel):
    model_config = ConfigDict(extra="forbid")

    diet: str = Field(default="omnivore")
    allergens: List[str] = Field(default_factory=list)
    dislikes: List[str] = Field(default_factory=list)
    activity: ActivityLevel = ActivityLevel.moderate
    goal: Goal = Goal.recomp
    time_caps_minutes: dict = Field(
        default_factory=lambda: {"breakfast": 10, "lunch": 15, "dinner": 30}
    )
    leftovers_mode: bool = Field(
        default=False, description="Reuse dinner as next-day lunch when True"
    )


class Budget(BaseModel):
    model_config = ConfigDict(extra="forbid")

    weekly_usd: NonNegativeFloat


class Targets(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tdee_kcal: PositiveFloat
    daily_kcal: PositiveFloat
    protein_g: NonNegativeFloat
    fat_g: NonNegativeFloat
    carbs_g: NonNegativeFloat

