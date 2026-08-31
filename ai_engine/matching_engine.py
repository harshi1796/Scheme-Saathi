import json
from pathlib import Path


# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

SCHEMES_FILE = BASE_DIR / "schemes.json"


# ============================================================
# LOAD SCHEMES
# ============================================================

def load_schemes():
    """
    Load all schemes from schemes.json.
    """

    if not SCHEMES_FILE.exists():
        raise FileNotFoundError(
            f"schemes.json not found at: {SCHEMES_FILE}"
        )

    with open(
        SCHEMES_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        data = json.load(file)

    if not isinstance(data, list):
        raise ValueError(
            "schemes.json must contain a JSON array."
        )

    return data


# ============================================================
# NORMALIZATION
# ============================================================

def normalize(value):
    """
    Normalize text values for comparison.

    Example:
        "Scheduled Caste" -> "scheduled caste"
        " Karnataka " -> "karnataka"
    """

    if value is None:
        return None

    if isinstance(value, str):
        return value.strip().lower()

    return value


def normalize_list(values):
    """
    Convert a value or list into a normalized list.
    """

    if values is None:
        return []

    if not isinstance(values, list):
        values = [values]

    return [
        normalize(value)
        for value in values
    ]


# ============================================================
# VALUE COMPARISON HELPERS
# ============================================================

def values_match(user_value, allowed_value):
    """
    Compare two values after normalization.
    """

    return normalize(user_value) == normalize(
        allowed_value
    )


def list_contains(user_value, allowed_values):
    """
    Check whether a user value matches one of
    the allowed values.
    """

    allowed_values = normalize_list(
        allowed_values
    )

    if isinstance(user_value, list):

        user_values = normalize_list(
            user_value
        )

        return any(
            value in allowed_values
            for value in user_values
        )

    return normalize(user_value) in allowed_values


# ============================================================
# OPERATOR ENGINE
# ============================================================

def apply_operator(user_value, rule):
    """
    Generic matching operator engine.

    Supported operators:

        equals
        not_equals
        contains
        contains_any
        contains_all
        not_contains_any
        greater_than
        less_than
        greater_than_or_equal
        less_than_or_equal
        between
    """

    operator = rule.get("operator")

    allowed_values = rule.get(
        "allowed_values",
        []
    )

    # --------------------------------------------------------
    # EQUALS
    # --------------------------------------------------------

    if operator == "equals":

        expected = rule.get(
            "value"
        )

        if expected is None:

            values = normalize_list(
                allowed_values
            )

            if isinstance(user_value, list):

                user_values = normalize_list(
                    user_value
                )

                return any(
                    value in values
                    for value in user_values
                )

            return normalize(user_value) in values

        return values_match(
            user_value,
            expected
        )

    # --------------------------------------------------------
    # NOT EQUALS
    # --------------------------------------------------------

    if operator == "not_equals":

        expected = rule.get(
            "value"
        )

        return not values_match(
            user_value,
            expected
        )

    # --------------------------------------------------------
    # CONTAINS
    # --------------------------------------------------------

    if operator == "contains":

        if isinstance(user_value, list):

            user_values = normalize_list(
                user_value
            )

            return any(
                value in normalize_list(
                    allowed_values
                )
                for value in user_values
            )

        user_text = normalize(
            user_value
        )

        if not isinstance(
            user_text,
            str
        ):
            return False

        allowed = normalize_list(
            allowed_values
        )

        return any(
            value in user_text
            for value in allowed
        )

    # --------------------------------------------------------
    # CONTAINS ANY
    # --------------------------------------------------------

    if operator == "contains_any":

        return list_contains(
            user_value,
            allowed_values
        )

    # --------------------------------------------------------
    # CONTAINS ALL
    # --------------------------------------------------------

    if operator == "contains_all":

        if not isinstance(
            user_value,
            list
        ):
            return False

        user_values = normalize_list(
            user_value
        )

        required_values = normalize_list(
            allowed_values
        )

        return all(
            value in user_values
            for value in required_values
        )

    # --------------------------------------------------------
    # NOT CONTAINS ANY
    # --------------------------------------------------------

    if operator == "not_contains_any":

        if isinstance(
            user_value,
            list
        ):

            user_values = normalize_list(
                user_value
            )

            excluded = normalize_list(
                rule.get(
                    "excluded_values",
                    []
                )
            )

            return not any(
                value in excluded
                for value in user_values
            )

        user_value_normalized = normalize(
            user_value
        )

        excluded = normalize_list(
            rule.get(
                "excluded_values",
                []
            )
        )

        return user_value_normalized not in excluded

    # --------------------------------------------------------
    # GREATER THAN
    # --------------------------------------------------------

    if operator == "greater_than":

        expected = rule.get(
            "value"
        )

        try:
            return float(user_value) > float(
                expected
            )
        except (
            TypeError,
            ValueError
        ):
            return False

    # --------------------------------------------------------
    # LESS THAN
    # --------------------------------------------------------

    if operator == "less_than":

        expected = rule.get(
            "value"
        )

        try:
            return float(user_value) < float(
                expected
            )
        except (
            TypeError,
            ValueError
        ):
            return False

    # --------------------------------------------------------
    # GREATER THAN OR EQUAL
    # --------------------------------------------------------

    if operator == "greater_than_or_equal":

        minimum = rule.get(
            "min",
            rule.get("value")
        )

        try:
            return float(user_value) >= float(
                minimum
            )
        except (
            TypeError,
            ValueError
        ):
            return False

    # --------------------------------------------------------
    # LESS THAN OR EQUAL
    # --------------------------------------------------------

    if operator == "less_than_or_equal":

        maximum = rule.get(
            "max",
            rule.get("value")
        )

        try:
            return float(user_value) <= float(
                maximum
            )
        except (
            TypeError,
            ValueError
        ):
            return False

    # --------------------------------------------------------
    # BETWEEN
    # --------------------------------------------------------

    if operator == "between":

        minimum = rule.get(
            "min"
        )

        maximum = rule.get(
            "max"
        )

        try:

            value = float(
                user_value
            )

            if minimum is not None:

                if value < float(
                    minimum
                ):
                    return False

            if maximum is not None:

                if value > float(
                    maximum
                ):
                    return False

            return True

        except (
            TypeError,
            ValueError
        ):
            return False

    # --------------------------------------------------------
    # UNKNOWN OPERATOR
    # --------------------------------------------------------

    raise ValueError(
        f"Unsupported operator: {operator}"
    )


# ============================================================
# USER FIELD MAPPING
# ============================================================

def get_user_value(
    user_profile,
    field
):
    """
    Convert scheme rule field names into
    user profile fields.

    This allows schemes to use simple fields such as:

        state
        age
        gender
        annual_income
        business_purpose

    while the user profile can remain structured.
    """

    field_mapping = {

        # Personal
        "age":
            "personal.age",

        "gender":
            "personal.gender",

        "social_category":
            "personal.social_category",

        "annual_income":
            "personal.annual_income",

        "income":
            "personal.annual_income",

        "disability":
            "personal.disability",

        # Residency
        "state":
            "residency.state",

        "district":
            "residency.district",

        # Business
        "business_status":
            "business.business_status",

        "business_purpose":
            "business.business_purpose",

        "business_type":
            "business.business_purpose",

        "business_sector":
            "business.business_sector",

        # Location
        "location_type":
            "location.location_type",

        "location":
            "location.location_type",

        # Education
        "education":
            "education.education_level",

        "education_level":
            "education.education_level",

        # Employment
        "employment_status":
            "employment.employment_status",

        # Other common fields
        "palanhar_beneficiary":
            "additional.palanhar_beneficiary",

        "skill_training_completed":
            "additional.skill_training_completed",

        "udyam_registration":
            "additional.udyam_registration",

        "udyam_registered":
            "additional.udyam_registration",

        "relevant_business_experience":
            "additional.relevant_business_experience",

        "land_proof":
            "additional.land_proof",

        "has_outstanding_loan":
            "additional.has_outstanding_loan",

        "previous_government_subsidy_or_loan":
            "additional.previous_government_subsidy_or_loan",

        "entrepreneur_status":
            "additional.entrepreneur_status",

        "sc_st_ownership_percentage":
            "additional.sc_st_ownership_percentage",

        "organization_type":
            "business.organization_type"
    }

    actual_field = field_mapping.get(
        field,
        field
    )

    current = user_profile

    for part in actual_field.split("."):

        if not isinstance(
            current,
            dict
        ):
            return None

        current = current.get(
            part
        )

        if current is None:
            return None

    return current


# ============================================================
# LOCATION CHECK
# ============================================================

def check_location_rule(
    user_profile,
    rule
):
    """
    Special handling for Rural / Urban.

    Example:

        ["Urban", "Rural"]

    means:

        Urban OR Rural

    Therefore an Urban user passes.
    A Rural user also passes.
    """

    field = rule.get(
        "field",
        "location_type"
    )

    user_value = get_user_value(
        user_profile,
        field
    )

    if user_value is None:

        return {
            "status": "missing",
            "field": field,
            "user_value": None,
            "reason": (
                f"User information missing for {field}"
            )
        }

    allowed_types = rule.get(
        "allowed_values",
        []
    )

    # If no location values are specified,
    # location should not restrict eligibility.
    if not allowed_types:

        return {
            "status": "matched",
            "field": field,
            "user_value": user_value,
            "reason": "Location restriction not specified"
        }

    user_location = normalize(
        user_value
    )

    allowed_locations = normalize_list(
        allowed_types
    )

    # Urban OR Rural
    if user_location in allowed_locations:

        return {
            "status": "matched",
            "field": field,
            "user_value": user_value,
            "reason": (
                f"User location '{user_value}' "
                f"is allowed"
            )
        }

    return {
        "status": "failed",
        "field": field,
        "user_value": user_value,
        "reason": (
            f"User location '{user_value}' "
            f"is not allowed"
        )
    }


# ============================================================
# CHECK ONE CONDITION
# ============================================================

def check_condition(
    user_profile,
    condition_name,
    rule
):
    """
    Check one scheme eligibility rule.
    """

    # Location gets special handling
    if condition_name == "location":

        result = check_location_rule(
            user_profile,
            rule
        )

        result["condition"] = (
            condition_name
        )

        return result

    field = rule.get(
        "field"
    )

    if field is None:

        return {
            "condition":
                condition_name,

            "status":
                "failed",

            "field":
                None,

            "user_value":
                None,

            "reason":
                "Rule does not specify a field"
        }

    user_value = get_user_value(
        user_profile,
        field
    )

    # --------------------------------------------------------
    # Missing information
    # --------------------------------------------------------

    if user_value is None:

        return {

            "condition":
                condition_name,

            "status":
                "missing",

            "field":
                field,

            "user_value":
                None,

            "reason":
                f"User information missing for {field}"
        }

    # --------------------------------------------------------
    # Check operator
    # --------------------------------------------------------

    try:

        matched = apply_operator(
            user_value,
            rule
        )

    except ValueError as error:

        return {

            "condition":
                condition_name,

            "status":
                "failed",

            "field":
                field,

            "user_value":
                user_value,

            "reason":
                str(error)
        }

    # --------------------------------------------------------
    # Matched
    # --------------------------------------------------------

    if matched:

        return {

            "condition":
                condition_name,

            "status":
                "matched",

            "field":
                field,

            "user_value":
                user_value,

            "reason":
                f"{condition_name} condition matched"
        }

    # --------------------------------------------------------
    # Failed
    # --------------------------------------------------------

    return {

        "condition":
            condition_name,

        "status":
            "failed",

        "field":
            field,

        "user_value":
            user_value,

        "reason":
            f"{condition_name} condition not satisfied"
    }


# ============================================================
# CHECK MANDATORY CONDITION
# ============================================================

def is_mandatory(
    condition_name,
    mandatory_conditions
):
    """
    Determine whether a condition is mandatory.
    """

    return condition_name in (
        mandatory_conditions
    )


# ============================================================
# EVALUATE ONE SCHEME
# ============================================================

def evaluate_scheme(
    user_profile,
    scheme
):
    """
    Evaluate one complete scheme.
    """

    matching_rules = scheme.get(
        "matching_rules",
        {}
    )

    mandatory_conditions = matching_rules.get(
        "mandatory",
        []
    )

    rules = matching_rules.get(
        "rules",
        {}
    )

    matched_conditions = []

    failed_conditions = []

    missing_information = []

    mandatory_failures = []

    mandatory_missing = []

    # --------------------------------------------------------
    # Check every rule
    # --------------------------------------------------------

    for condition_name, rule in rules.items():

        result = check_condition(
            user_profile,
            condition_name,
            rule
        )

        status = result.get(
            "status"
        )

        # Matched
        if status == "matched":

            matched_conditions.append(
                result
            )

        # Failed
        elif status == "failed":

            failed_conditions.append(
                result
            )

            if is_mandatory(
                condition_name,
                mandatory_conditions
            ):

                mandatory_failures.append(
                    condition_name
                )

        # Missing
        elif status == "missing":

            missing_information.append(
                result
            )

            if is_mandatory(
                condition_name,
                mandatory_conditions
            ):

                mandatory_missing.append(
                    condition_name
                )

    # --------------------------------------------------------
    # Conditions listed as mandatory but
    # missing completely from rules
    # --------------------------------------------------------

    for mandatory_condition in mandatory_conditions:

        if mandatory_condition not in rules:

            mandatory_missing.append(
                mandatory_condition
            )

    # Remove duplicates
    mandatory_failures = list(
        dict.fromkeys(
            mandatory_failures
        )
    )

    mandatory_missing = list(
        dict.fromkeys(
            mandatory_missing
        )
    )

    # --------------------------------------------------------
    # Determine eligibility
    # --------------------------------------------------------

    if mandatory_failures:

        eligible = False

    elif mandatory_missing:

        eligible = None

    else:

        eligible = True

    # --------------------------------------------------------
    # Calculate score
    # --------------------------------------------------------

    total_rules = len(
        rules
    )

    matched_count = len(
        matched_conditions
    )

    if total_rules > 0:

        match_score = (
            matched_count /
            total_rules
        ) * 100

    else:

        match_score = 0

    match_score = round(
        match_score,
        2
    )

    # --------------------------------------------------------
    # Generate reasons
    # --------------------------------------------------------

    reasons = []

    if eligible is True:

        reasons.append(
            "Applicant satisfies all mandatory eligibility conditions."
        )

    elif eligible is False:

        reasons.append(
            "Applicant does not satisfy one or more mandatory eligibility conditions."
        )

        if mandatory_failures:

            reasons.append(
                "Failed mandatory conditions: "
                + ", ".join(
                    mandatory_failures
                )
            )

    else:

        reasons.append(
            "Eligibility cannot be completely determined because required user information is missing."
        )

        if mandatory_missing:

            reasons.append(
                "Missing mandatory information: "
                + ", ".join(
                    mandatory_missing
                )
            )

    # --------------------------------------------------------
    # Return scheme result
    # --------------------------------------------------------

    return {

        "scheme_id":
            scheme.get(
                "scheme_id"
            ),

        "scheme_name":
            scheme.get(
                "scheme_name"
            ),

        "state":
            scheme.get(
                "state"
            ),

        "eligible":
            eligible,

        "match_score":
            match_score,

        "matched_conditions":
            matched_conditions,

        "failed_conditions":
            failed_conditions,

        "missing_user_information":
            missing_information,

        "mandatory_failures":
            mandatory_failures,

        "mandatory_missing":
            mandatory_missing,

        "reasons":
            reasons,

        "benefits":
            scheme.get(
                "benefits",
                {}
            ),

        "documents_required":
            scheme.get(
                "documents_required",
                []
            ),

        "application":
            scheme.get(
                "application",
                {}
            )
    }


# ============================================================
# RANKING
# ============================================================

def ranking_key(result):
    """
    Rank results.

    Order:

        1. Eligible schemes
        2. Schemes needing more information
        3. Not eligible schemes

    Within each group:
        Higher score first.
    """

    eligibility_rank = {

        True: 0,

        None: 1,

        False: 2
    }

    return (

        eligibility_rank.get(
            result.get(
                "eligible"
            ),
            3
        ),

        -result.get(
            "match_score",
            0
        )
    )


# ============================================================
# MATCH ALL SCHEMES
# ============================================================

def match_schemes(
    user_profile
):
    """
    Match the user against every scheme.
    """

    schemes = load_schemes()

    results = []

    for scheme in schemes:

        result = evaluate_scheme(
            user_profile,
            scheme
        )

        results.append(
            result
        )

    # --------------------------------------------------------
    # Sort results
    # --------------------------------------------------------

    results.sort(
        key=ranking_key
    )

    return results


# ============================================================
# MAIN MATCHING FUNCTION
# ============================================================

def match_user(
    user_profile
):
    """
    Main function that the backend can call.

    Input:
        user_profile JSON

    Output:
        Matching results JSON
    """

    if not isinstance(
        user_profile,
        dict
    ):

        raise ValueError(
            "user_profile must be a JSON object."
        )

    results = match_schemes(
        user_profile
    )

    eligible_count = sum(
        1
        for result in results
        if result.get(
            "eligible"
        ) is True
    )

    missing_count = sum(
        1
        for result in results
        if result.get(
            "eligible"
        ) is None
    )

    not_eligible_count = sum(
        1
        for result in results
        if result.get(
            "eligible"
        ) is False
    )

    return {

        "success":
            True,

        "total_schemes_checked":
            len(results),

        "eligible_schemes":
            eligible_count,

        "needs_more_information":
            missing_count,

        "not_eligible_schemes":
            not_eligible_count,

        "results":
            results
    }


# ============================================================
# DIRECT TEST
# ============================================================

if __name__ == "__main__":

    print()
    print(
        "=========================================="
    )
    print(
        " AI SCHEME MATCHING ENGINE"
    )
    print(
        "=========================================="
    )

    schemes = load_schemes()

    print(
        f"Loaded schemes: {len(schemes)}"
    )

    print(
        "Matching engine is ready."
    )

    print(
        "=========================================="
    )