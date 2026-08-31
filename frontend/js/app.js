// ======================================================
// SCHEME SAATHI - MAIN APP.JS
// SIH26092
// ======================================================


// ======================================================
// STORAGE
// ======================================================

const STORAGE_KEY = "schemeSaathiUser";
const MATCHING_KEY = "matchingResults";


// ======================================================
// USER FUNCTIONS
// ======================================================

function getUser() {
    try {
        return JSON.parse(
            localStorage.getItem(STORAGE_KEY)
        ) || {};
    } catch (error) {
        return {};
    }
}


function saveUser(user) {
    localStorage.setItem(
        STORAGE_KEY,
        JSON.stringify(user)
    );
}


function logout() {

    localStorage.removeItem(STORAGE_KEY);
    localStorage.removeItem(MATCHING_KEY);

    window.location.href = "login.html";
}


// ======================================================
// PASSWORD SHOW / HIDE
// ======================================================

document.querySelectorAll(".toggle-password").forEach(button => {

    button.addEventListener("click", () => {

        const targetId =
            button.getAttribute("data-target");

        const input =
            document.getElementById(targetId);

        if (!input) return;

        if (input.type === "password") {

            input.type = "text";
            button.textContent = "Hide";

        } else {

            input.type = "password";
            button.textContent = "Show";
        }
    });
});


// ======================================================
// LOGIN
// ======================================================

const loginForm =
    document.getElementById("loginForm");

if (loginForm) {

    loginForm.addEventListener(
        "submit",
        function (e) {

            e.preventDefault();

            const emailInput =
                document.getElementById("loginEmail");

            const passwordInput =
                document.getElementById("loginPassword");

            if (!emailInput) return;

            const email =
                emailInput.value.trim();

            const password =
                passwordInput
                    ? passwordInput.value
                    : "";

            if (!email) {

                alert("Please enter your email.");
                return;
            }

            if (!password) {

                alert("Please enter your password.");
                return;
            }


            const existingUser =
                getUser();


            // If an account already exists
            if (
                existingUser.email &&
                existingUser.email !== email
            ) {

                alert(
                    "This email does not match the registered account."
                );

                return;
            }


            // Demo login
            if (!existingUser.email) {

                saveUser({
                    ...existingUser,
                    name:
                        email.split("@")[0],
                    email: email
                });
            }


            window.location.href =
                "profile.html";
        }
    );
}


// ======================================================
// REGISTER
// ======================================================

const registerForm =
    document.getElementById("registerForm");

if (registerForm) {

    registerForm.addEventListener(
        "submit",
        function (e) {

            e.preventDefault();


            const nameInput =
                document.getElementById("regName");

            const emailInput =
                document.getElementById("regEmail");

            const passwordInput =
                document.getElementById("regPassword");


            const name =
                nameInput
                    ? nameInput.value.trim()
                    : "Entrepreneur";

            const email =
                emailInput
                    ? emailInput.value.trim()
                    : "";

            const password =
                passwordInput
                    ? passwordInput.value
                    : "";


            if (!name || !email || !password) {

                alert(
                    "Please fill all required fields."
                );

                return;
            }


            saveUser({
                name: name,
                email: email,
                password: password
            });


            alert(
                "Account created successfully!"
            );


            window.location.href =
                "profile.html";
        }
    );
}


// ======================================================
// PROFILE
// ======================================================

const profileForm =
    document.getElementById("profileForm");

if (profileForm) {

    const user =
        getUser();


    // Fill existing profile data
    const fields = [
        "age",
        "gender",
        "category",
        "state",
        "district",
        "area",
        "businessName",
        "sector",
        "stage",
        "income",
        "investment",
        "employees",
        "entrepreneurType",
        "registered",
        "support"
    ];


    fields.forEach(id => {

        const element =
            document.getElementById(id);

        if (
            element &&
            user[id] !== undefined
        ) {

            element.value =
                user[id];
        }
    });


    profileForm.addEventListener(
        "submit",
        async function (e) {

            e.preventDefault();


            const updated = {

                ...getUser(),

                age:
                    document.getElementById(
                        "age"
                    )?.value || "",

                gender:
                    document.getElementById(
                        "gender"
                    )?.value || "",

                category:
                    document.getElementById(
                        "category"
                    )?.value || "",

                state:
                    document.getElementById(
                        "state"
                    )?.value || "",

                district:
                    document.getElementById(
                        "district"
                    )?.value.trim() || "",

                area:
                    document.getElementById(
                        "area"
                    )?.value || "",

                businessName:
                    document.getElementById(
                        "businessName"
                    )?.value.trim() || "",

                sector:
                    document.getElementById(
                        "sector"
                    )?.value || "",

                stage:
                    document.getElementById(
                        "stage"
                    )?.value || "",

                income:
                    document.getElementById(
                        "income"
                    )?.value || "",

                investment:
                    document.getElementById(
                        "investment"
                    )?.value || "",

                employees:
                    document.getElementById(
                        "employees"
                    )?.value || "",

                entrepreneurType:
                    document.getElementById(
                        "entrepreneurType"
                    )?.value || "",

                registered:
                    document.getElementById(
                        "registered"
                    )?.value || "",

                support:
                    document.getElementById(
                        "support"
                    )?.value || ""
            };


            saveUser(updated);


            // ==========================================
            // CALL MEMBER 3 MATCHING API
            // ==========================================

            try {

                const response =
                    await fetch(
                        "/api/match",
                        {
                            method: "POST",

                            headers: {
                                "Content-Type":
                                    "application/json"
                            },

                            body:
                                JSON.stringify(
                                    updated
                                )
                        }
                    );


                if (!response.ok) {

                    throw new Error(
                        "Matching API returned " +
                        response.status
                    );
                }


                const matchingResults =
                    await response.json();


                console.log(
                    "MATCHING RESULT:",
                    matchingResults
                );


                // Save real backend results
                localStorage.setItem(
                    MATCHING_KEY,
                    JSON.stringify(
                        matchingResults
                    )
                );


                window.location.href =
                    "dashboard.html";


            } catch (error) {

                console.error(
                    "Matching error:",
                    error
                );


                alert(
                    "Unable to get scheme recommendations. " +
                    "Please make sure the backend server is running."
                );
            }
        }
    );
}


// ======================================================
// DASHBOARD
// ======================================================

const schemeList =
    document.getElementById(
        "schemeList"
    );


if (schemeList) {

    const user =
        getUser();


    const name =
        user.name ||
        "Entrepreneur";


    const initial =
        name
            .charAt(0)
            .toUpperCase();


    function setText(
        id,
        value
    ) {

        const element =
            document.getElementById(id);

        if (element) {

            element.textContent =
                value || "—";
        }
    }


    setText(
        "welcomeName",
        name.split(" ")[0]
    );

    setText(
        "dashUser",
        name
    );

    setText(
        "summaryName",
        name
    );

    setText(
        "profileAvatar",
        initial
    );

    setText(
        "summaryBusiness",
        user.businessName ||
        "Business profile"
    );

    setText(
        "summaryLocation",
        [
            user.district,
            user.state
        ]
            .filter(Boolean)
            .join(", ")
    );

    setText(
        "summarySector",
        user.sector
    );

    setText(
        "summaryStage",
        user.stage
    );

    setText(
        "summaryInvestment",
        user.investment
            ? "₹" +
              Number(
                  user.investment
              ).toLocaleString(
                  "en-IN"
              )
            : "—"
    );


    // ==========================================
    // GET REAL MATCHING RESULTS
    // ==========================================

    let matchingData = {};

    try {

        matchingData =
            JSON.parse(
                localStorage.getItem(
                    MATCHING_KEY
                )
            ) || {};

    } catch (error) {

        console.error(
            "Could not read matching results",
            error
        );
    }


    const dashboardResults =
        matchingData.results || [];


    // ONLY REAL ELIGIBLE SCHEMES
    const schemes =
        dashboardResults

            .filter(
                scheme =>
                    scheme.eligible === true
            )

            .map(
                scheme => ({

                    scheme_id:
                        scheme.scheme_id,

                    name:
                        scheme.scheme_name,

                    subtitle:
                        scheme.state ||
                        "Government Scheme",

                    match:
                        scheme.match_score ||
                        0,

                    support:
                        "Support available",

                    reason:
                        scheme.reasons &&
                        scheme.reasons.length
                            ? scheme.reasons[0]
                            : "Applicant satisfies all mandatory eligibility conditions."
                })
            );


    // ==========================================
    // SHOW NUMBER OF MATCHES
    // ==========================================

    const potentialMatches =
        document.querySelector(
            ".stat-card:nth-child(2) strong"
        );

    if (potentialMatches) {

        potentialMatches.textContent =
            schemes.length;
    }


    // ==========================================
    // SHOW TOP MATCH
    // ==========================================

    const topMatch =
        schemes.length > 0
            ? Math.max(
                  ...schemes.map(
                      s => s.match
                  )
              )
            : 0;


    const topMatchElement =
        document.querySelector(
            ".stat-card:nth-child(3) strong"
        );

    if (topMatchElement) {

        topMatchElement.textContent =
            topMatch + "%";
    }


    // ==========================================
    // NO MATCHES
    // ==========================================

    if (schemes.length === 0) {

        schemeList.innerHTML = `
            <div class="detail-card">
                <h3>No eligible schemes found</h3>
                <p>
                    We could not find an eligible scheme
                    based on the information provided.
                </p>
            </div>
        `;

    } else {


        // ==========================================
        // DISPLAY REAL SCHEMES
        // ==========================================

        schemeList.innerHTML =
            schemes
                .map(
                    scheme => `

                    <article class="scheme-card">

                        <div class="match-top">

                            <span class="pill ${
                                scheme.match >= 90
                                    ? "success"
                                    : ""
                            }">
                                ${scheme.match}% Match
                            </span>

                            <span>
                                ${scheme.reason}
                            </span>

                        </div>


                        <h3>
                            ${scheme.name}
                        </h3>


                        <p>
                            ${scheme.subtitle}
                        </p>


                        <div class="scheme-meta">

                            <div>
                                <span>
                                    Potential support
                                </span>

                                <strong>
                                    ${scheme.support}
                                </strong>
                            </div>


                            <div>
                                <span>
                                    Location
                                </span>

                                <strong>
                                    ${
                                        user.state ||
                                        "Based on profile"
                                    }
                                </strong>
                            </div>


                            <a
                                href="scheme-details.html?scheme_id=${encodeURIComponent(
                                    scheme.scheme_id
                                )}"
                                class="btn btn-primary"
                            >
                                View Details →
                            </a>

                        </div>

                    </article>
                `
                )
                .join("");
    }
}


// ======================================================
// SCHEME DETAILS
// ======================================================

const detailTitle =
    document.getElementById(
        "detailTitle"
    );


if (detailTitle) {


    async function loadSchemeDetails() {

        try {


            // ==========================================
            // GET SCHEME ID FROM URL
            // ==========================================

            const params =
                new URLSearchParams(
                    window.location.search
                );


            const schemeId =
                params.get(
                    "scheme_id"
                );


            if (!schemeId) {

                console.error(
                    "Scheme ID not found in URL."
                );

                return;
            }


            // ==========================================
            // GET USER
            // ==========================================

            const user =
                getUser();


            // ==========================================
            // GET MATCHING RESULTS
            // ==========================================

            let matchingData = {};

            try {

                matchingData =
                    JSON.parse(
                        localStorage.getItem(
                            MATCHING_KEY
                        )
                    ) || {};

            } catch (error) {

                console.error(
                    "Unable to read matching results",
                    error
                );
            }


            const matchingResults =
                matchingData.results || [];


            // ==========================================
            // FIND SELECTED SCHEME
            // ==========================================

            const selectedResult =
                matchingResults.find(
                    scheme =>
                        scheme.scheme_id ===
                        schemeId
                );


            if (!selectedResult) {

                console.error(
                    "Selected scheme not found:",
                    schemeId
                );

                detailTitle.textContent =
                    "Scheme not found";

                return;
            }


            console.log(
                "SELECTED SCHEME:",
                selectedResult
            );


            // ==========================================
            // SHOW REAL SCHEME INFORMATION
            // ==========================================

            detailTitle.textContent =
                selectedResult.scheme_name ||
                "Government Scheme";


            const detailSubtitle =
                document.getElementById(
                    "detailSubtitle"
                );


            if (detailSubtitle) {

                detailSubtitle.textContent =
                    selectedResult.state ||
                    "Government Scheme";
            }


            const matchScore =
                document.querySelector(
                    ".match-score strong"
                );


            if (matchScore) {

                matchScore.textContent =
                    (
                        selectedResult.match_score ||
                        0
                    ) + "%";
            }


            const matchPill =
                document.querySelector(
                    ".detail-hero .pill"
                );


            if (matchPill) {

                matchPill.textContent =
                    (
                        selectedResult.match_score ||
                        0
                    ) + "% MATCH";
            }


            // ==========================================
            // USER PROFILE DETAILS
            // ==========================================

            const detailAge =
                document.getElementById(
                    "detailAge"
                );


            if (detailAge) {

                detailAge.textContent =
                    user.age || "—";
            }


            const detailBusinessType =
                document.getElementById(
                    "detailBusinessType"
                );


            if (detailBusinessType) {

                detailBusinessType.textContent =
                    user.entrepreneurType ||
                    user.stage ||
                    "—";
            }


            const detailLocation =
                document.getElementById(
                    "detailLocation"
                );


            if (detailLocation) {

                detailLocation.textContent =
                    [
                        user.district,
                        user.state
                    ]
                        .filter(Boolean)
                        .join(", ") ||
                    selectedResult.state ||
                    "—";
            }


            const detailCategory =
                document.getElementById(
                    "detailCategory"
                );


            if (detailCategory) {

                detailCategory.textContent =
                    user.category ||
                    "—";
            }


            // ==========================================
            // CALL MEMBER 5 EXPLANATION API
            // ==========================================

            const aiExplanation =
                document.getElementById(
                    "aiExplanation"
                );


            if (aiExplanation) {

                aiExplanation.innerHTML =
                    "<p>Loading AI explanation...</p>";
            }


            const response =
                await fetch(
                    "/api/explain",
                    {

                        method: "POST",

                        headers: {
                            "Content-Type":
                                "application/json"
                        },

                        body:
                            JSON.stringify({

                                user_profile:
                                    user,

                                matching_result: {

                                    ...matchingData,

                                    results: [
                                        selectedResult
                                    ]
                                }
                            })
                    }
                );


            if (!response.ok) {

                throw new Error(
                    "Explanation API returned " +
                    response.status
                );
            }


            const explanationData =
                await response.json();


            console.log(
                "MEMBER 5 RESPONSE:",
                explanationData
            );


            // ==========================================
            // FIND SELECTED EXPLANATION
            // ==========================================

            const explanation =
                explanationData.explanations &&
                explanationData.explanations.find(
                    item =>
                        item.scheme_id ===
                        schemeId
                );


            if (!explanation) {

                console.error(
                    "No explanation returned for:",
                    schemeId
                );

                if (aiExplanation) {

                    aiExplanation.innerHTML =
                        "<p>No AI explanation available.</p>";
                }

                return;
            }


            // ==========================================
            // AI EXPLANATION
            // ==========================================

            const eligibility =
                explanation
                    .eligibility_explanation ||
                {};


            if (aiExplanation) {

                let html = "";


                // WHY YOU QUALIFY
                if (
                    eligibility.why_you_qualify &&
                    eligibility.why_you_qualify.length
                ) {

                    html += `
                        <h3>Why you qualify</h3>
                    `;


                    eligibility
                        .why_you_qualify
                        .forEach(
                            item => {

                                html += `
                                    <div class="ai-reason">
                                        ✓ ${
                                            item.message ||
                                            ""
                                        }
                                    </div>
                                `;
                            }
                        );
                }


                // WHY NOT ELIGIBLE
                if (
                    eligibility.why_not_eligible &&
                    eligibility.why_not_eligible.length
                ) {

                    html += `
                        <h3>Why you may not qualify</h3>
                    `;


                    eligibility
                        .why_not_eligible
                        .forEach(
                            item => {

                                html += `
                                    <div class="ai-reason">
                                        ✗ ${
                                            item.message ||
                                            ""
                                        }
                                    </div>
                                `;
                            }
                        );
                }


                // MISSING INFORMATION
                if (
                    eligibility.missing_information &&
                    eligibility.missing_information.length
                ) {

                    html += `
                        <h3>Missing information</h3>
                    `;


                    eligibility
                        .missing_information
                        .forEach(
                            item => {

                                html += `
                                    <div class="ai-reason">
                                        ⚠ ${
                                            item.message ||
                                            item ||
                                            ""
                                        }
                                    </div>
                                `;
                            }
                        );

                } else {

                    html += `
                        <h3>Missing information</h3>

                        <div class="ai-reason">
                            ✓ No additional information required.
                        </div>
                    `;
                }


                aiExplanation.innerHTML =
                    html ||
                    "<p>No explanation available.</p>";
            }


            // ==========================================
            // WHY THIS SCHEME MATCHES YOU
            // ==========================================

            const reasonList =
                document.getElementById(
                    "reasonList"
                );


            if (reasonList) {

                let reasonsHTML = "";


                if (
                    eligibility.why_you_qualify &&
                    eligibility.why_you_qualify.length
                ) {

                    eligibility
                        .why_you_qualify
                        .forEach(
                            item => {

                                reasonsHTML += `
                                    <div>
                                        ✓
                                        <span>
                                            ${
                                                item.message ||
                                                ""
                                            }
                                        </span>
                                    </div>
                                `;
                            }
                        );

                } else {

                    reasonsHTML = `
                        <div>
                            ✓
                            <span>
                                Applicant profile evaluated against the scheme eligibility criteria.
                            </span>
                        </div>
                    `;
                }


                reasonList.innerHTML =
                    reasonsHTML;
            }


            // ==========================================
            // DOCUMENTS
            // ==========================================

            const documentList =
                document.getElementById(
                    "documentList"
                );


            if (documentList) {
               const documents = explanation.documents || {};
               const requiredDocuments = 
                  documents.required_documents || [];

                if (
                     Array.isArray(requiredDocuments) &&
                     requiredDocuments.length > 0
                ) {
 
                     documentList.innerHTML =
                         requiredDocuments
                            .map(document => `
                                <li>
                                    ${document}
                                </li>
                            `)
                            .join("");

            } else {
 
                documentList.innerHTML = `
                    <li>
                       Document information not available.
                     </li>
               `;
            }
            } 


            // ==========================================
            // FINANCIAL SUPPORT
            // ==========================================

            const supportAmount =
                document.getElementById(
                    "supportAmount"
                );


            const supportDescription =
                document.querySelector(
                    ".support-box p"
                );


            const schemeDetails =
                explanation.scheme_details ||
                {};


            if (supportAmount) {

                const financialSupport =
                    schemeDetails.financial_support;


                if (
                    financialSupport
                ) {

                    supportAmount.textContent =
                        financialSupport;

                } else {

                    supportAmount.textContent =
                        "Support information available";
                }
            }


            if (supportDescription) {

                const description =
                    schemeDetails.description ||
                    schemeDetails.support_description;


                if (description) {

                    supportDescription.textContent =
                        description;
                } else {

                    supportDescription.textContent =
                        "Support details fetched from the scheme database.";
                }
            }


            // ==========================================
            //  APPLICATION URL
            // ==========================================

            const applicationButton =
                document.querySelector(
                   ".apply-card button"
                );

            const applicationUrl =
                schemeDetails.application &&
                schemeDetails.application.portal_url;

            if (
                applicationButton &&
                applicationUrl  
            ) {

                applicationButton.onclick =
                    function () {
 
                        window.open(
                             applicationUrl,
                             "_blank"
                         );
                    };

                applicationButton.textContent =
                     "Go to Application →";
            }


        } catch (error) {

            console.error(
                "Member 5 integration error:",
                error
            );


            const aiExplanation =
                document.getElementById(
                    "aiExplanation"
                );


            if (aiExplanation) {

                aiExplanation.innerHTML = `
                    <p>
                        Unable to load AI explanation.
                        Please make sure the backend server is running.
                    </p>
                `;
            }
        }
    }


    loadSchemeDetails();
}


// ======================================================
// END OF APP.JS
// ======================================================