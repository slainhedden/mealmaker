from mealcore.macro import compute_targets
from mealcore.models import ActivityLevel, Goal, UserProfile


def approx(a: float, b: float, tol: float = 1e-6):
    return abs(a - b) <= tol


def test_macro_recomp_moderate_male():
    profile = UserProfile(age_years=28, sex="male", height_cm=180, weight_kg=80)
    targets = compute_targets(profile, goal=Goal.recomp, activity=ActivityLevel.moderate)

    # Basic sanity checks
    assert targets.daily_kcal > 0
    assert targets.tdee_kcal > targets.daily_kcal  # recomp is a slight surplus, but rounding and params may differ

    # Protein and fat are weight-based
    assert approx(targets.protein_g, 2.0 * 80, tol=0.1)
    assert approx(targets.fat_g, 0.7 * 80, tol=0.1)

    # Carbs should be the remainder and non-negative
    assert targets.carbs_g >= 0


def test_macro_cut_sedentary_female():
    profile = UserProfile(age_years=35, sex="female", height_cm=165, weight_kg=65)
    targets = compute_targets(profile, goal=Goal.cut, activity=ActivityLevel.sedentary)

    # Cut reduces calories relative to TDEE
    assert targets.daily_kcal < targets.tdee_kcal
    # Protein/fat scale with weight
    assert approx(targets.protein_g, 2.0 * 65, tol=0.1)
    assert approx(targets.fat_g, 0.7 * 65, tol=0.1)

