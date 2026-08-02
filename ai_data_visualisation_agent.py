import io
import re
import contextlib
import warnings

import matplotlib.pyplot as plt
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from google import genai


warnings.filterwarnings("ignore")


# ============================================================
# CONFIGURATION
# ============================================================

MODEL_NAME = "gemini-3.6-flash"


# ============================================================
# EXTRACT PYTHON CODE
# ============================================================

def extract_python_code(response_text: str) -> str:
    """
    Extract Python code from Gemini response.
    Handles both plain Python and Markdown code blocks.
    """

    if not response_text:
        return ""

    response_text = response_text.strip()

    # If Gemini returned ```python ... ```
    match = re.search(
        r"```(?:python)?\s*(.*?)```",
        response_text,
        re.DOTALL | re.IGNORECASE
    )

    if match:
        return match.group(1).strip()

    # Remove accidental markdown markers
    response_text = re.sub(
        r"```python",
        "",
        response_text,
        flags=re.IGNORECASE
    )

    response_text = re.sub(
        r"```",
        "",
        response_text
    )

    return response_text.strip()


# ============================================================
# EXECUTE GENERATED PYTHON CODE
# ============================================================

def execute_generated_code(
    code: str,
    df: pd.DataFrame
):
    """
    Execute Gemini-generated Python code.

    Available objects:
        df
        pd
        plt
        go
    """

    output_buffer = io.StringIO()

    local_vars = {
        "pd": pd,
        "df": df,
        "plt": plt,
        "go": go,
    }

    try:

        # Clear old Matplotlib figures
        plt.close("all")

        with contextlib.redirect_stdout(output_buffer):

            exec(
                code,
                {
                    "__builtins__": __builtins__
                },
                local_vars
            )

        # ----------------------------------------------------
        # Capture Matplotlib figures
        # ----------------------------------------------------

        matplotlib_figures = []

        for fig_num in plt.get_fignums():

            figure = plt.figure(fig_num)

            matplotlib_figures.append(
                figure
            )

        # Store figures separately
        local_vars["_matplotlib_figures"] = (
            matplotlib_figures
        )

        return (
            output_buffer.getvalue(),
            local_vars,
            None
        )

    except Exception as e:

        return (
            output_buffer.getvalue(),
            local_vars,
            f"{type(e).__name__}: {e}"
        )


# ============================================================
# CALL GEMINI
# ============================================================

def call_gemini(
    api_key: str,
    question: str,
    dataframe: pd.DataFrame
):
    """
    Call Gemini using the current Google GenAI SDK.

    Gemini returns a JSON-like structured response containing:
        explanation
        code
    """

    try:

        # ----------------------------------------------------
        # Create Gemini client
        # ----------------------------------------------------

        client = genai.Client(
            api_key=api_key
        )

        # ----------------------------------------------------
        # Dataset information
        # ----------------------------------------------------

        columns = list(
            dataframe.columns
        )

        preview = dataframe.head(
            10
        ).to_string()

        dtypes = dataframe.dtypes.to_string()

        # ----------------------------------------------------
        # Prompt
        # ----------------------------------------------------

        prompt = f"""
You are an expert Data Scientist and AI Data Visualization Assistant.

You are analyzing a pandas DataFrame named df.

DATASET INFORMATION
===================

Rows:
{dataframe.shape[0]}

Columns:
{dataframe.shape[1]}

Column names:
{columns}

Data types:
{dtypes}

First 10 rows:
{preview}


USER REQUEST
============

{question}


YOUR TASK
=========

Analyze the user's request and produce:

1. A short, clear human-readable explanation.
2. Executable Python code that performs the requested analysis or visualization.


IMPORTANT
=========

The Python code will be executed directly against the existing dataframe.

The dataframe is already available as:

df

The following libraries are already available:

pd
plt
go


PYTHON RULES
============

- Use the existing dataframe named df.
- Never use input().
- Never ask the user for additional information.
- Never read another CSV.
- Never use file paths.
- Never download data.
- Never access external files.
- Use pandas for analysis.
- Use matplotlib or Plotly for visualization.
- Store important calculated results in variables.
- Use meaningful variable names.
- Do not use plt.show().
- Do not use print() unless the user explicitly requests printed output.
- Always use plt.tight_layout() for Matplotlib charts.
- For Plotly, store the chart in a variable named fig.


CHART STYLE
===========

Create clean, readable charts.

Do not specify custom colors unless the user explicitly asks for colors.

For Matplotlib:

plt.figure(figsize=(8, 5))

...

plt.tight_layout()


OUTPUT FORMAT
=============

Return exactly in this format:

EXPLANATION:
<short natural language explanation>

CODE:
<executable Python code>

Do not use Markdown code fences.

Do not add any text before EXPLANATION.

Do not add any text after the Python code.
"""

        # ----------------------------------------------------
        # Gemini request
        # ----------------------------------------------------

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        if response is None:
            raise RuntimeError(
                "Gemini returned an empty response."
            )

        response_text = response.text

        if not response_text:
            raise RuntimeError(
                "Gemini returned no text."
            )

        return response_text.strip()

    except Exception as e:

        raise RuntimeError(
            f"Gemini API Error: {type(e).__name__}: {e}"
        )


# ============================================================
# PARSE GEMINI RESPONSE
# ============================================================

def parse_gemini_response(
    response_text: str
):
    """
    Separate Gemini's explanation and Python code.
    """

    explanation = ""
    code = ""

    # --------------------------------------------------------
    # Find EXPLANATION
    # --------------------------------------------------------

    explanation_match = re.search(
        r"EXPLANATION:\s*(.*?)\s*CODE:",
        response_text,
        re.DOTALL | re.IGNORECASE
    )

    if explanation_match:

        explanation = (
            explanation_match.group(1)
            .strip()
        )

    # --------------------------------------------------------
    # Find CODE
    # --------------------------------------------------------

    code_match = re.search(
        r"CODE:\s*(.*)",
        response_text,
        re.DOTALL | re.IGNORECASE
    )

    if code_match:

        code = (
            code_match.group(1)
            .strip()
        )

    # --------------------------------------------------------
    # Fallback
    # --------------------------------------------------------

    if not code:

        code = extract_python_code(
            response_text
        )

    return (
        explanation,
        code
    )


# ============================================================
# ANALYZE DATASET
# ============================================================

def analyze_dataset(
    api_key: str,
    question: str,
    df: pd.DataFrame
):

    # --------------------------------------------------------
    # Call Gemini
    # --------------------------------------------------------

    try:

        response_text = call_gemini(
            api_key,
            question,
            df
        )

    except Exception as e:

        st.error(
            str(e)
        )

        return None, None, None

    # --------------------------------------------------------
    # Parse response
    # --------------------------------------------------------

    explanation, code = parse_gemini_response(
        response_text
    )

    # --------------------------------------------------------
    # Validate code
    # --------------------------------------------------------

    if not code:

        st.error(
            "Gemini did not return executable Python code."
        )

        st.code(
            response_text
        )

        return None, None, None

    # --------------------------------------------------------
    # Display AI Explanation
    # --------------------------------------------------------

    if explanation:

        st.subheader(
            "💡 AI Explanation"
        )

        st.info(
            explanation
        )

    # --------------------------------------------------------
    # Display generated code
    # --------------------------------------------------------

    st.subheader(
        "💻 Generated Python Code"
    )

    st.code(
        code,
        language="python"
    )

    # --------------------------------------------------------
    # Execute code
    # --------------------------------------------------------

    output, namespace, error = (
        execute_generated_code(
            code,
            df
        )
    )

    # --------------------------------------------------------
    # Handle execution error
    # --------------------------------------------------------

    if error:

        st.error(
            "❌ Error while executing generated Python code:"
        )

        st.code(
            error
        )

        return None, None, None

    # --------------------------------------------------------
    # Store output
    # --------------------------------------------------------

    namespace["_python_output"] = output

    return (
        explanation,
        code,
        namespace
    )


# ============================================================
# DISPLAY RESULTS
# ============================================================

def display_results(
    namespace
):
    """
    Display generated DataFrames, Series,
    Matplotlib figures and Plotly figures.
    """

    if namespace is None:
        return

    result_found = False

    # ========================================================
    # PYTHON OUTPUT
    # ========================================================

    python_output = namespace.get(
        "_python_output",
        ""
    )

    if python_output.strip():

        result_found = True

        st.subheader(
            "📄 Analysis Output"
        )

        st.code(
            python_output
        )

    # ========================================================
    # DATAFRAMES
    # ========================================================

    dataframe_found = False

    for name, value in namespace.items():

        if name.startswith("_"):
            continue

        if isinstance(
            value,
            pd.DataFrame
        ):

            if not dataframe_found:

                st.subheader(
                    "📋 Data Analysis Results"
                )

                dataframe_found = True

            result_found = True

            st.markdown(
                f"**{name}**"
            )

            st.dataframe(
                value,
                use_container_width=True
            )

        elif isinstance(
            value,
            pd.Series
        ):

            if not dataframe_found:

                st.subheader(
                    "📋 Data Analysis Results"
                )

                dataframe_found = True

            result_found = True

            st.markdown(
                f"**{name}**"
            )

            st.dataframe(
                value,
                use_container_width=True
            )

    # ========================================================
    # MATPLOTLIB
    # ========================================================

    matplotlib_figures = namespace.get(
        "_matplotlib_figures",
        []
    )

    if matplotlib_figures:

        result_found = True

        st.subheader(
            "📈 Visualization"
        )

        for figure in matplotlib_figures:

            st.pyplot(
                figure,
                use_container_width=True
            )

    # ========================================================
    # PLOTLY
    # ========================================================

    plotly_figures = []

    for name, value in namespace.items():

        if name.startswith("_"):
            continue

        if isinstance(
            value,
            go.Figure
        ):

            plotly_figures.append(
                value
            )

    if plotly_figures:

        result_found = True

        st.subheader(
            "📊 Interactive Visualization"
        )

        for figure in plotly_figures:

            st.plotly_chart(
                figure,
                use_container_width=True
            )

    # ========================================================
    # NO RESULT
    # ========================================================

    if not result_found:

        st.warning(
            "The generated code executed successfully, "
            "but no displayable result was produced."
        )

    # ========================================================
    # CLEANUP
    # ========================================================

    plt.close("all")


# ============================================================
# STREAMLIT APPLICATION
# ============================================================

def main():

    # ========================================================
    # PAGE CONFIGURATION
    # ========================================================

    st.set_page_config(
        page_title="AI Data Visualization Agent",
        page_icon="📊",
        layout="wide"
    )

    # ========================================================
    # HEADER
    # ========================================================

    st.title(
        "📊 AI Data Visualization Agent"
    )

    st.write(
        "Upload a CSV dataset and ask Gemini to "
        "analyze your data or create visualizations."
    )

    # ========================================================
    # SIDEBAR
    # ========================================================

    with st.sidebar:

        st.header(
            "⚙️ Configuration"
        )

        gemini_api_key = st.text_input(
            "Gemini API Key",
            type="password",
            help="Enter your Google Gemini API key."
        )

        st.info(
            "Get your Gemini API key from Google AI Studio."
        )

        st.markdown(
            "[🔑 Get Gemini API Key]"
            "(https://aistudio.google.com/app/apikey)"
        )

        st.divider()

        st.caption(
            f"Model: {MODEL_NAME}"
        )

    # ========================================================
    # FILE UPLOAD
    # ========================================================

    uploaded_file = st.file_uploader(
        "📁 Upload CSV Dataset",
        type=["csv"]
    )

    if uploaded_file is None:

        st.info(
            "Please upload a CSV file to begin."
        )

        return

    # ========================================================
    # READ DATASET
    # ========================================================

    try:

        df = pd.read_csv(
            uploaded_file
        )

    except Exception as e:

        st.error(
            f"❌ Unable to read CSV file: {e}"
        )

        return

    # ========================================================
    # DATASET SUMMARY
    # ========================================================

    st.subheader(
        "📋 Dataset Overview"
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.metric(
            "Rows",
            df.shape[0]
        )

    with col2:

        st.metric(
            "Columns",
            df.shape[1]
        )

    with col3:

        st.metric(
            "Missing Values",
            int(
                df.isnull()
                .sum()
                .sum()
            )
        )

    with col4:

        st.metric(
            "Duplicate Rows",
            int(
                df.duplicated()
                .sum()
            )
        )

    # ========================================================
    # DATASET PREVIEW
    # ========================================================

    show_data = st.checkbox(
        "Show complete dataset"
    )

    if show_data:

        st.dataframe(
            df,
            use_container_width=True
        )

    else:

        st.dataframe(
            df.head(10),
            use_container_width=True
        )

    # ========================================================
    # DATASET INFORMATION
    # ========================================================

    with st.expander(
        "🔎 Dataset Information"
    ):

        info_col1, info_col2 = st.columns(2)

        with info_col1:

            st.write(
                "**Column Names**"
            )

            st.write(
                list(df.columns)
            )

        with info_col2:

            st.write(
                "**Data Types**"
            )

            dtype_df = pd.DataFrame({
                "Column": df.columns,
                "Data Type": [
                    str(dtype)
                    for dtype in df.dtypes
                ]
            })

            st.dataframe(
                dtype_df,
                use_container_width=True
            )

    st.divider()

    # ========================================================
    # USER QUESTION
    # ========================================================

    st.subheader(
        "🤖 Ask the AI"
    )

    question = st.text_area(
        "Ask something about your data",
        placeholder="""
Examples:

• Show customer churn distribution

• Plot sales by category

• Find missing values

• Compare average revenue

• Create a correlation heatmap

• Show the top 10 products by sales

• Calculate average sales by region

• Find the highest-selling product
""",
        height=160
    )

    # ========================================================
    # ANALYZE BUTTON
    # ========================================================

    analyze_button = st.button(
        "🚀 Analyze Data",
        type="primary",
        use_container_width=True
    )

    if not analyze_button:
        return

    # ========================================================
    # VALIDATE API KEY
    # ========================================================

    if not gemini_api_key:

        st.error(
            "❌ Please enter your Gemini API key "
            "in the sidebar."
        )

        return

    # ========================================================
    # VALIDATE QUESTION
    # ========================================================

    if not question.strip():

        st.warning(
            "⚠️ Please enter a question about your data."
        )

        return

    # ========================================================
    # GEMINI ANALYSIS
    # ========================================================

    with st.spinner(
        "🤖 Gemini is analyzing your dataset..."
    ):

        (
            explanation,
            code,
            namespace
        ) = analyze_dataset(
            gemini_api_key,
            question,
            df
        )

    # ========================================================
    # RESULTS
    # ========================================================

    if namespace is not None:

        st.divider()

        st.subheader(
            "📊 Results"
        )

        display_results(
            namespace
        )


# ============================================================
# APPLICATION ENTRY POINT
# ============================================================

if __name__ == "__main__":

    main()