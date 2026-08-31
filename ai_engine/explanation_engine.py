import json
from pathlib import Path

from .matching_engine import match_user


BASE_DIR = Path(__file__).resolve().parent

USER_PROFILE_FILE = BASE_DIR / "user_profile.json"
SCHEMES_FILE = BASE_DIR / "schemes.json"


def load_json(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def load_user_profile():
    return load_json(USER_PROFILE_FILE)


def load_schemes():
    return load_json(SCHEMES_FILE)


def find_scheme(schemes, scheme_id):
    for scheme in schemes:
        if scheme.get("scheme_id") == scheme_id:
            return scheme
    return None


def create_eligibility_explanation(result):

    why_you_qualify = []
    why_not_eligible = []
    missing_information = []

    for condition in result.get(
        "matched_conditions",
        []
    ):

        condition_name = condition.get(
            "condition",
            ""
        )

        user_value = condition.get(
            "user_value",
            ""
        )

        if condition_name == "residency":
            message = (
                f"You are a resident of {user_value}."
            )

        elif condition_name == "business":
            message = (
                f"Your business is in the "
                f"{user_value} sector."
            )

        elif condition_name == "location":
            message = (
                f"Your business is located in "
                f"an {user_value.lower()} area."
            )

        elif condition_name == "age":
            message = (
                f"Your age ({user_value}) "
                f"meets the scheme requirement."
            )

        elif condition_name == "gender":
            message = (
                f"Your gender ({user_value}) "
                f"matches the scheme requirement."
            )

        elif condition_name == "social_category":
            message = (
                f"Your social category "
                f"({user_value}) matches "
                f"the scheme requirement."
            )

        elif condition_name == "annual_income":
            message = (
                f"Your annual income "
                f"({user_value}) meets "
                f"the income requirement."
            )

        else:
            message = (
                f"{condition_name}: "
                f"{user_value}"
            )

        why_you_qualify.append({
            "condition": condition_name,
            "user_value": user_value,
            "message": message
        })

    for condition in result.get(
        "failed_conditions",
        []
    ):

        condition_name = condition.get(
            "condition",
            ""
        )

        user_value = condition.get(
            "user_value",
            ""
        )

        reason = condition.get(
            "reason",
            "This eligibility condition was not satisfied."
        )

        why_not_eligible.append({
            "condition": condition_name,
            "user_value": user_value,
            "message": reason
        })

    for condition in result.get(
        "missing_user_information",
        []
    ):

        field = condition.get(
            "field",
            ""
        )

        reason = condition.get(
            "reason",
            "Required information is missing."
        )

        missing_information.append({
            "field": field,
            "message": reason
        })

    return {
        "why_you_qualify": why_you_qualify,
        "why_not_eligible": why_not_eligible,
        "missing_information": missing_information
    }


def normalize_document_name(document):

    if document is None:
        return ""

    document = str(document).lower().strip()
    document = document.replace(
        " where applicable",
        ""
    )
    replacements = {
        "aadhaar card": "aadhaar",
        "aadhar card": "aadhaar",
        "aadhaar": "aadhaar",
        "aadhaar or promoter identification": "aadhaar",

        "pan card": "pan",
        "pan": "pan",

        "bank account details": "bank account",
        "bank details": "bank account",
        "bank account": "bank account",

        "udyam registration": "udyam registration",
        "udyam registration where applicable": "udyam registration",

        "business registration documents":
            "business registration",

        "company or business registration documents":
            "business registration",

        "project report": "project report",

        "land or lease documents":
            "land or lease documents",

        "investment details":
            "investment details",

        "investment documents":
            "investment documents",

        "technology or business plan":
            "technology or business plan",

        "other documents prescribed by the single window system":
            "other documents",

        "other sector-specific documents":
            "other sector-specific documents"
    }

    return replacements.get(
        document,
        document
    )


def check_documents(
    user_profile,
    required_documents
):

    user_documents = user_profile.get(
        "documents"
    )

    # If user has not provided any documents
    if user_documents is None:

        return {
            "status": "Not provided",
            "required_documents": required_documents,
            "available_documents": [],
            "missing_documents": required_documents,
            "message": (
                "User document information "
                "has not been provided yet."
            )
        }

    # Make sure documents are a list
    if not isinstance(user_documents, list):
        user_documents = []

    user_documents_normalized = set()

    for document in user_documents:

        user_documents_normalized.add(
            normalize_document_name(document)
        )

    available_documents = []
    missing_documents = []

    for document in required_documents:

        normalized = normalize_document_name(
            document
        )

        document_found = False

        for user_document in user_documents_normalized:

            if normalized == user_document:
                document_found = True
                break

            if normalized in user_document:
                document_found = True
                break

            if user_document in normalized:
                document_found = True
                break

        if document_found:

            available_documents.append(document)

        else:

            missing_documents.append(document)

    return {
        "status": "Checked",
        "required_documents": required_documents,
        "available_documents": available_documents,
        "missing_documents": missing_documents
    }
    
def create_scheme_details(scheme):

    if scheme is None:
        return {}

    return {
        "scheme_name": scheme.get(
            "scheme_name"
        ),

        "state": scheme.get(
            "state"
        ),

        "department": scheme.get(
            "department"
        ),

        "purpose": scheme.get(
            "purpose"
        ),

        "priority_groups": scheme.get(
            "priority_groups",
            []
        ),

        "special_conditions": scheme.get(
            "special_conditions",
            []
        ),

        "benefits": scheme.get(
            "benefits",
            {}
        ),

        "documents_required": scheme.get(
            "documents_required",
            []
        ),

        "application": scheme.get(
            "application",
            {}
        )
    } 

def explain_scheme(
    user_profile,
    result,
    scheme
):

    eligibility = create_eligibility_explanation(
        result
    )

    required_documents = result.get(
        "documents_required",
        scheme.get("documents_required", [])
    )

    documents = check_documents(
        user_profile,
        required_documents
    )

    scheme_details = create_scheme_details(
        scheme
    )

    if result.get("eligible") is True:
        status = "Eligible"

    elif result.get("eligible") is False:
        status = "Not Eligible"

    else:
        status = "Needs More Information"

    return {
        "scheme_id": result.get("scheme_id"),

        "scheme_name": result.get(
            "scheme_name"
        ),

        "eligibility_status": status,

        "match_score": result.get(
            "match_score",
            0
        ),

        "eligibility_explanation": eligibility,

        "documents": documents,

        "scheme_details": scheme_details
    }


def generate_explanations(user_profile, matching_result):

    schemes = load_schemes()

    explanations = []

    for result in matching_result.get(
        "results",
        []
    ):

        scheme = find_scheme(
            schemes,
            result.get("scheme_id")
        )

        explanation = explain_scheme(
            user_profile,
            result,
            scheme
        )

        explanations.append(explanation)

    return {
        "success": True,

        "total_schemes_checked":
            matching_result.get(
                "total_schemes_checked",
                0
            ),

        "eligible_schemes":
            matching_result.get(
                "eligible_schemes",
                0
            ),

        "needs_more_information":
            matching_result.get(
                "needs_more_information",
                0
            ),

        "not_eligible_schemes":
            matching_result.get(
                "not_eligible_schemes",
                0
            ),

        "explanations": explanations
    }
        
def main():

    print()
    print("===================================")
    print("       AI EXPLANATION ENGINE")
    print("===================================")

    user_profile = load_user_profile()

    result = generate_explanations(user_profile)

    print()

    print(
        "Total schemes checked:",
        result["total_schemes_checked"]
    )

    print(
        "Eligible schemes:",
        result["eligible_schemes"]
    )

    print(
        "Needs more information:",
        result["needs_more_information"]
    )

    print(
        "Not eligible schemes:",
        result["not_eligible_schemes"]
    )

    eligible = [
        explanation
        for explanation in result["explanations"]
        if explanation["eligibility_status"] == "Eligible"
    ]

    needs_information = [
        explanation
        for explanation in result["explanations"]
        if explanation["eligibility_status"]
        == "Needs More Information"
    ]

    print()
    print("===================================")
    print("       RECOMMENDED SCHEMES")
    print("===================================")

    if eligible:

        for index, explanation in enumerate(
            eligible,
            start=1
        ):

            print()
            print(
                f"{index}. "
                f"{explanation['scheme_name']}"
            )

            print(
                "   Status: ELIGIBLE"
            )

            print(
                "   Match Score:",
                f"{explanation['match_score']}%"
            )

            print()
            print("   WHY YOU QUALIFY:")

            for item in explanation[
                "eligibility_explanation"
            ]["why_you_qualify"]:

                print(
                    "      ✓",
                    item["message"]
                )

            print()
            print("   BENEFITS:")

            benefits = explanation[
                "scheme_details"
            ].get(
                "benefits",
                {}
            )

            if benefits:
                print("      ", benefits)
            else:
                print(
                    "      Benefits information not available."
                )

            print()
            print("   DOCUMENTS REQUIRED:")

            for document in explanation[
                "documents"
            ]["required_documents"]:

                print(
                    "      -",
                    document
                )

            print()
            print("   AVAILABLE DOCUMENTS:")

            available_documents = explanation[
                "documents"
            ]["available_documents"]

            if available_documents:

                for document in available_documents:

                    print(
                        "      ✓",
                        document
                    )

            else:

                print(
                    "      No matching documents found."
                )

            print()
            print("   MISSING DOCUMENTS:")

            missing_documents = explanation[
                "documents"
            ]["missing_documents"]

            if missing_documents:

                for document in missing_documents:

                    print(
                        "      ✗",
                        document
                    )

            else:

                print(
                    "      No missing documents."
                )

            print()
            print("   APPLICATION:")

            application = explanation[
                "scheme_details"
            ].get(
                "application",
                {}
            )

            if application:

                print(
                    "      ",
                    application
                )

            else:

                print(
                    "      Application information not available."
                )

            print()
            print("-----------------------------------")

    else:

        print()
        print(
            "No completely eligible schemes found."
        )

    if needs_information:

        print()
        print("===================================")
        print("   NEEDS MORE INFORMATION")
        print("===================================")

        for index, explanation in enumerate(
            needs_information,
            start=1
        ):

            print()
            print(
                f"{index}. "
                f"{explanation['scheme_name']}"
            )

            print(
                "   Match Score:",
                f"{explanation['match_score']}%"
            )

            print(
                "   Information required:"
            )

            for item in explanation[
                "eligibility_explanation"
            ]["missing_information"]:

                print(
                    "      !",
                    item["field"]
                )


if __name__ == "__main__":
    main()
