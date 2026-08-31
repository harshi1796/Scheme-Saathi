from fastapi import APIRouter
from ai_engine.matching_engine import match_user
from ai_engine.explanation_engine import generate_explanations

router = APIRouter()


def convert_frontend_profile(user):
    """
    Convert Member 1 frontend profile
    into Member 3 matching-engine format.
    """

    # Convert business stage
    stage_map = {
        "New business": "New",
        "Existing business": "Existing",
        "Idea / Planning": "New",
        "Expanding business": "Existing"
    }

    # Convert business sector
    sector_map = {
        "Services": "Service",
        "Manufacturing": "Manufacturing",
        "Food & Agriculture": "Business",
        "Retail": "Business",
        "Textiles & Tailoring": "Manufacturing",
        "Technology": "Service",
        "Handicrafts": "Manufacturing",
        "Other": "Business"
    }

    stage = stage_map.get(
        user.get("stage"),
        user.get("stage")
    )

    sector = sector_map.get(
        user.get("sector"),
        user.get("sector")
    )

    # Convert category
    category = user.get("category")

    if category == "Other":
        category = "General"

    # Convert registered value
    registered = user.get("registered")

    udyam_registered = (
        True if registered == "Yes"
        else False if registered == "No"
        else None
    )

    # Build standardized profile
    standardized_profile = {

        "personal": {
            "age": int(user.get("age", 0)),
            "gender": user.get("gender"),
            "social_category": category,
            "annual_income": float(user.get("income", 0)),
            "disability": False
        },

        "residency": {
            "state": user.get("state"),
            "district": user.get("district")
        },

        "location": {
            "location_type": user.get("area")
        },

        "business": {
            "business_status": stage,
            "business_purpose": sector,
            "business_sector": sector,
            "organization_type": None
        },

        "education": {
            "education_level": None
        },

        "employment": {
            "employment_status": None
        },

        "additional": {
            "palanhar_beneficiary": False,
            "skill_training_completed": False,
            "udyam_registration": udyam_registered,
            "relevant_business_experience": False,
            "land_proof": None,
            "has_outstanding_loan": False,
            "previous_government_subsidy_or_loan": False,
            "entrepreneur_status": user.get(
                "entrepreneurType"
            ),
            "sc_st_ownership_percentage": (
                100 if category == "SC" else None
            )
        }
    }

    return standardized_profile


@router.post("/match")
def match_schemes(user_profile: dict):

    standardized_profile = convert_frontend_profile(
        user_profile
    )

    result = match_user(
        standardized_profile
    )

    return result

@router.post("/explain")
def explain_schemes(payload: dict):

    user_profile = payload.get(
        "user_profile",
        {}
    )

    matching_result = payload.get(
        "matching_result",
        {}
    )

    standardized_profile = convert_frontend_profile(
        user_profile
    )

    result = generate_explanations(
        standardized_profile,
        matching_result
    )

    return result
