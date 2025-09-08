from __future__ import annotations

from dataclasses import dataclass

from .models import ActivityLevel, Goal, Targets, UserProfile


@dataclass(frozen=True)
class MacroParams:
    protein_g_per_kg: float = 2.0
    fat_g_per_kg: float = 0.7


_ACTIVITY_FACTORS = {
    ActivityLevel.sedentary: 1.2,
    ActivityLevel.light: 1.375,
    ActivityLevel.moderate: 1.55,
    ActivityLevel.active: 1.725,
}


_GOAL_ADJUSTMENTS = {
    # Fractional adjustments applied to TDEE to derive daily_kcal
    Goal.cut: -0.20,
    Goal.recomp: 0.05,
    Goal.bulk: 0.10,
}


def _bmr_mifflin_st_jeor(profile: UserProfile) -> float:
    """Basal metabolic rate in kcal/day using Mifflin-St Jeor.

    male:   10*W + 6.25*H - 5*A + 5
    female: 10*W + 6.25*H - 5*A - 161
    where W=kg, H=cm, A=years
    """
    w = profile.weight_kg
    h = profile.height_cm
    a = profile.age_years
    if profile.sex == "male":
        return 10 * w + 6.25 * h - 5 * a + 5
    return 10 * w + 6.25 * h - 5 * a - 161


def compute_tdee(profile: UserProfile, activity: ActivityLevel) -> float:
    """Compute TDEE (kcal/day) from BMR and activity factor."""
    bmr = _bmr_mifflin_st_jeor(profile)
    factor = _ACTIVITY_FACTORS[activity]
    return bmr * factor


def compute_targets(
    profile: UserProfile, goal: Goal, activity: ActivityLevel, params: MacroParams | None = None
) -> Targets:
    """Compute macro targets per day.

    - Protein: 2.0 g/kg BW
    - Fat: 0.7 g/kg BW
    - Carbs: remainder from calories after protein & fat
    - Calories: TDEE adjusted by goal (cut/recomp/bulk)
    """
    params = params or MacroParams()

    tdee = compute_tdee(profile, activity)
    adj = _GOAL_ADJUSTMENTS[goal]
    daily_kcal = tdee * (1.0 + adj)

    protein_g = params.protein_g_per_kg * profile.weight_kg
    fat_g = params.fat_g_per_kg * profile.weight_kg

    # Calories consumed by protein & fat
    protein_kcal = protein_g * 4.0
    fat_kcal = fat_g * 9.0
    remaining_kcal = max(daily_kcal - protein_kcal - fat_kcal, 0.0)
    carbs_g = remaining_kcal / 4.0

    return Targets(
        tdee_kcal=round(tdee, 1),
        daily_kcal=round(daily_kcal, 1),
        protein_g=round(protein_g, 1),
        fat_g=round(fat_g, 1),
        carbs_g=round(carbs_g, 1),
    )

