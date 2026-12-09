
import streamlit as st
import requests
import pandas as pd

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

API_URL = "http://127.0.0.1:8000"

STATUSES = [
    "Reported",
    "Acknowledged",
    "In Progress",
    "Resolved"
]

st.set_page_config(
    page_title="CivicSignal",
    page_icon="🏙️",
    layout="wide"
)


# --------------------------------------------------
# DATABASE / API FUNCTIONS
# --------------------------------------------------

def get_issues():
    """Retrieve all community issues from the backend."""
    try:
        response = requests.get(
            f"{API_URL}/issues/",
            timeout=10
        )

        response.raise_for_status()
        return response.json(), True

    except requests.exceptions.RequestException:
        return [], False


def submit_issue(issue_data):
    """Submit a new issue to the backend."""
    response = requests.post(
        f"{API_URL}/issues/",
        json=issue_data,
        timeout=10
    )

    response.raise_for_status()
    return response.json()


def update_issue_status(issue_id, new_status):
    """Update the status of an existing issue."""
    try:
        response = requests.patch(
            f"{API_URL}/issues/{issue_id}/status",
            json={"status": new_status},
            timeout=10
        )

        response.raise_for_status()
        return response.json(), True

    except requests.exceptions.RequestException as error:
        return str(error), False


# Fetch issues from backend
issues, api_available = get_issues()


# --------------------------------------------------
# CUSTOM STYLING
# --------------------------------------------------

st.markdown("""
<style>

    .stApp {
        background-color: #F5F8FC;
    }

    .main-title {
        color: #123B55;
        font-size: 42px;
        font-weight: 800;
    }

    .subtitle {
        color: #475569;
        font-size: 16px;
    }

    .stApp p,
    .stApp label,
    .stApp li {
        color: #263B50;
    }

    .stApp h1,
    .stApp h2,
    .stApp h3 {
        color: #123B55 !important;
        font-weight: 700;
    }

    div[data-testid="stMetric"] {
        background: white;
        padding: 18px;
        border-radius: 12px;
        border: 1px solid #D8E2EC;
    }

    div[data-testid="stMetricLabel"],
    div[data-testid="stMetricLabel"] p {
        color: #475569 !important;
        font-weight: 600;
    }

    div[data-testid="stMetricValue"] {
        color: #123B55 !important;
        font-weight: 750;
    }

    .stTextInput label,
    .stSelectbox label,
    .stTextArea label {
        color: #263B50 !important;
        font-weight: 600;
    }

    .stTabs button {
        color: #263B50 !important;
        font-weight: 600;
    }

    .stButton button,
    .stFormSubmitButton button {
        background-color: #123B55;
        color: white;
        border-radius: 8px;
        border: none;
    }

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown(
    '<div class="main-title">🏙️ CivicSignal</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Your community. Your voice. A clearer signal for change.'
    '</div>',
    unsafe_allow_html=True
)

if "success_message" in st.session_state:
    st.success(st.session_state.success_message)
    del st.session_state.success_message

st.divider()


# --------------------------------------------------
# COMMUNITY OVERVIEW
# --------------------------------------------------


# --------------------------------------------------
# COMMUNITY OVERVIEW
# --------------------------------------------------

st.subheader("Community Overview")

if api_available:

    total_reports = len(issues)

    acknowledged = sum(
        1 for issue in issues
        if issue["status"] == "Acknowledged"
    )

    in_progress = sum(
        1 for issue in issues
        if issue["status"] == "In Progress"
    )

    resolved = sum(
        1 for issue in issues
        if issue["status"] == "Resolved"
    )

    # Calculate community insights
    unresolved = total_reports - resolved

    resolution_rate = (
        (resolved / total_reports) * 100
        if total_reports > 0
        else 0
    )

    # Display overview metrics
    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Reports", total_reports)
    col2.metric("Acknowledged", acknowledged)
    col3.metric("In Progress", in_progress)
    col4.metric("Resolved", resolved)

    # Display additional insights
    insight_col1, insight_col2 = st.columns(2)

    insight_col1.metric(
        "Unresolved Reports",
        unresolved
    )

    insight_col2.metric(
        "Resolution Rate",
        f"{resolution_rate:.1f}%"
    )

    # --------------------------------------------------
    # COMMUNITY ANALYTICS
    # --------------------------------------------------

    st.divider()
    st.subheader("Community Analytics")

    if total_reports > 0:

        # Count reports by status
        status_counts = {
            status: sum(
                1 for issue in issues
                if issue["status"] == status
            )
            for status in STATUSES
        }

        # Count reports by category
        category_counts = {}

        for issue in issues:
            category = issue["category"]

            category_counts[category] = (
                category_counts.get(category, 0) + 1
            )

        chart_col1, chart_col2 = st.columns(2)

        with chart_col1:

            st.markdown("**Reports by Status**")

            status_df = pd.DataFrame({
                "Status": list(status_counts.keys()),
                "Reports": list(status_counts.values())
            })

            st.bar_chart(
                status_df,
                x="Status",
                y="Reports"
            )

        with chart_col2:

            st.markdown("**Reports by Category**")

            category_df = pd.DataFrame({
                "Category": list(category_counts.keys()),
                "Reports": list(category_counts.values())
            })

            st.bar_chart(
                category_df,
                x="Category",
                y="Reports"
            )

    else:

        st.info(
            "Analytics will appear when community reports are submitted."
        )

else:

    st.warning(
        "Cannot connect to the backend. "
        "Please make sure the FastAPI server is running."
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Reports", "—")
    col2.metric("Acknowledged", "—")
    col3.metric("In Progress", "—")
    col4.metric("Resolved", "—")

st.divider()


# --------------------------------------------------
# MAIN WORKSPACE
# --------------------------------------------------

report_tab, dashboard_tab = st.tabs([
    "📝 Report an Issue",
    "📊 Community Dashboard"
])


# --------------------------------------------------
# REPORT AN ISSUE
# --------------------------------------------------

with report_tab:

    st.subheader("Raise a Community Issue")

    st.write(
        "Help your community bring local problems into focus."
    )

    with st.form("issue_form"):

        title = st.text_input(
            "Issue Title",
            placeholder="Example: Damaged road near bus stop"
        )

        category = st.selectbox(
            "Issue Category",
            [
                "Road Damage",
                "Waste Management",
                "Streetlight",
                "Drainage",
                "Water Supply",
                "Other"
            ]
        )

        location = st.text_input(
            "Location",
            placeholder="Enter the affected area"
        )

        description = st.text_area(
            "Describe the Issue",
            placeholder=(
                "Explain what happened and "
                "why it needs attention..."
            )
        )

        submitted = st.form_submit_button(
            "Submit Report",
            use_container_width=True
        )

    if submitted:

        if (
            title.strip()
            and location.strip()
            and description.strip()
        ):

            issue_data = {
                "title": title.strip(),
                "category": category,
                "location": location.strip(),
                "description": description.strip()
            }

            try:
                result = submit_issue(issue_data)

                st.session_state.success_message = (
                    f"Issue submitted successfully! "
                    f"Issue ID: {result['issue_id']}"
                )

                st.rerun()

            except requests.exceptions.RequestException as error:

                st.error(
                    f"Could not submit your report: {error}"
                )

        else:

            st.error(
                "Please complete the title, location "
                "and description."
            )


# --------------------------------------------------
# COMMUNITY DASHBOARD
# --------------------------------------------------


with dashboard_tab:

    st.subheader("Community Reports")

    if not api_available:

        st.error(
            "Unable to retrieve community reports. "
            "Please check your backend connection."
        )

    elif not issues:

        st.info(
            "No community reports yet. "
            "Be the first to report an issue!"
        )

    else:

        st.write(
            "Explore and filter the issues reported by your community."
        )

        # --------------------------------------------------
        # DASHBOARD FILTERS
        # --------------------------------------------------

        st.subheader("Find Community Reports")

        filter_col1, filter_col2, filter_col3 = st.columns(3)

        with filter_col1:
            search_query = st.text_input(
                "Search reports",
                placeholder="Search title or location..."
            )

        # Get categories dynamically from existing reports
        categories = sorted({
            issue["category"] for issue in issues
        })

        with filter_col2:
            selected_category = st.selectbox(
                "Filter by category",
                ["All Categories"] + categories
            )

        with filter_col3:
            selected_status = st.selectbox(
                "Filter by status",
                ["All Statuses"] + STATUSES
            )

        # --------------------------------------------------
        # APPLY FILTERS
        # --------------------------------------------------

        filtered_issues = []

        for issue in issues:

            # Search title, location and description
            search_text = (
                search_query.strip().lower()
            )

            matches_search = (
                search_text in issue["title"].lower()
                or search_text in issue["location"].lower()
                or search_text in issue["description"].lower()
            )

            matches_category = (
                selected_category == "All Categories"
                or issue["category"] == selected_category
            )

            matches_status = (
                selected_status == "All Statuses"
                or issue["status"] == selected_status
            )

            if (
                matches_search
                and matches_category
                and matches_status
            ):
                filtered_issues.append(issue)

        # --------------------------------------------------
        # DISPLAY FILTERED RESULTS
        # --------------------------------------------------

        st.divider()

        result_col1, result_col2 = st.columns(2)

        result_col1.metric(
            "Matching Reports",
            len(filtered_issues)
        )

        result_col2.metric(
            "Total Community Reports",
            len(issues)
        )

        if filtered_issues:

            st.dataframe(
                filtered_issues,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.warning(
                "No reports match your selected filters. "
                "Try changing your search or filter options."
            )

        # --------------------------------------------------
        # ADMIN STATUS MANAGEMENT
        # --------------------------------------------------

        st.divider()

        st.subheader("Admin Status Management")

        st.write(
            "Select a community report and update its status."
        )

        # Keep all reports available for administration,
        # even when dashboard filters are active.
        issue_options = {
            f"#{issue['id']} - {issue['title']}": issue['id']
            for issue in issues
        }

        selected_issue = st.selectbox(
            "Select an issue to manage",
            options=list(issue_options.keys()),
            key="admin_issue_selector"
        )

        selected_issue_id = issue_options[selected_issue]

        current_issue = next(
            issue for issue in issues
            if issue["id"] == selected_issue_id
        )

        current_status = current_issue["status"]

        st.write(
            f"Current Status: **{current_status}**"
        )

        new_status = st.selectbox(
            "Update status",
            STATUSES,
            index=STATUSES.index(current_status),
            key="admin_status_selector"
        )

        if st.button(
            "Update Status",
            key="update_status_button"
        ):

            if new_status == current_status:

                st.info(
                    "This issue already has that status."
                )

            else:

                result, success = update_issue_status(
                    selected_issue_id,
                    new_status
                )

                if success:

                    st.session_state.success_message = (
                        f"Issue #{selected_issue_id} "
                        f"status updated to {new_status}!"
                    )

                    st.rerun()

                else:

                    st.error(
                        f"Update failed: {result}"
                    )


        