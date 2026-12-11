from pathlib import Path
import json
import html

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
ASSETS = ROOT / "assets"
DOWNLOADS = ROOT / "downloads"

COLORS = {
    "bg": "#050810",
    "panel": "#0c1220",
    "panel2": "#111a2b",
    "border": "#26344b",
    "text": "#f4f7f6",
    "muted": "#a7b4c4",
    "mint": "#34d399",
    "cyan": "#22d3ee",
    "amber": "#fbbf24",
    "coral": "#f87171",
    "blue": "#60a5fa",
}
MODEL_COLORS = {
    "Isolation Forest": COLORS["cyan"],
    "Autoencoder": COLORS["blue"],
    "DBSCAN": COLORS["amber"],
    "One-Class SVM": COLORS["mint"],
    "Consensus >= 2": "#d1d5db",
    "Consensus >= 3": "#9ca3af",
}
FEATURES = [
    "overall_absorption", "dev_absorption", "rec_absorption", "osr_performance",
    "dev_budget_share", "personnel_share", "arrears_ratio", "log_budget",
]
FEATURE_LABELS = {
    "overall_absorption": "Overall absorption",
    "dev_absorption": "Development absorption",
    "rec_absorption": "Recurrent absorption",
    "osr_performance": "Own-source revenue performance",
    "dev_budget_share": "Development budget share",
    "personnel_share": "Personnel expenditure share",
    "arrears_ratio": "Arrears to budget ratio",
    "log_budget": "Log budget size",
}
MODEL_FLAGS = {
    "Isolation Forest": "iso_flag",
    "Autoencoder": "ae_flag",
    "DBSCAN": "db_flag",
    "One-Class SVM": "svm_flag",
}
PAGES = [
    "Project overview",
    "Explore counties",
    "County profiles",
    "Model comparison",
    "Validation and robustness",
    "Methods and data",
    "Conclusions and use",
]

st.set_page_config(
    page_title="Kenya County Budget Watch",
    page_icon=str(ASSETS / "favicon.png"),
    layout="wide",
    initial_sidebar_state="expanded",
)


def load_styles():
    fonts = (ASSETS / "fonts.css").read_text(encoding="utf-8")
    css = (ASSETS / "dashboard.css").read_text(encoding="utf-8")
    st.markdown(f"<style>{fonts}\n{css}</style>", unsafe_allow_html=True)


@st.cache_data
def load_project_data():
    names = [
        "county_period_predictions", "county_persistence_ranking",
        "documented_validation_reference", "extraction_audit",
        "feature_driver_summary", "model_agreement", "model_runtime",
        "review_feature_drivers", "sensitivity_analysis", "validation_metrics",
        "dbscan_parameters", "printed_total_reconciliation",
    ]
    frames = {name: pd.read_csv(DATA / f"{name}.csv") for name in names}
    frames["metadata"] = json.loads((DATA / "analysis_metadata.json").read_text(encoding="utf-8"))
    frames["geojson"] = json.loads((DATA / "kenya_counties.geojson").read_text(encoding="utf-8"))
    obs = frames["county_period_predictions"]
    assert len(obs) == 141 and obs["county"].nunique() == 47
    assert int(obs["review_flag"].sum()) == 19
    assert len(frames["extraction_audit"]) == 24
    assert frames["extraction_audit"]["passed"].all()
    return frames


D = load_project_data()
OBS = D["county_period_predictions"]
PERSIST = D["county_persistence_ranking"]
METRICS = D["validation_metrics"]
POOLED = METRICS[METRICS["period"] == "Pooled"].copy()
SENSITIVITY = D["sensitivity_analysis"]


def esc(value):
    return html.escape(str(value))


def page_header(kicker, title, description):
    st.markdown(
        f"""<div class="page-heading">
        <div class="kicker">{esc(kicker)}</div>
        <h1>{esc(title)}</h1>
        <p>{esc(description)}</p></div>""",
        unsafe_allow_html=True,
    )


def section_title(title, note=None):
    suffix = f"<span>{esc(note)}</span>" if note else ""
    st.markdown(f"<div class='section-title'><h2>{esc(title)}</h2>{suffix}</div>", unsafe_allow_html=True)


def metric_strip(items):
    cells = "".join(
        f"<div class='metric'><div class='metric-value'>{esc(value)}</div><div class='metric-label'>{esc(label)}</div></div>"
        for value, label in items
    )
    st.markdown(f"<div class='metric-strip'>{cells}</div>", unsafe_allow_html=True)


def note_box(title, text, kind="info"):
    st.markdown(
        f"<div class='note {esc(kind)}'><strong>{esc(title)}</strong><p>{esc(text)}</p></div>",
        unsafe_allow_html=True,
    )


def style_figure(fig, height=420, legend=True):
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"family": "Inter", "color": COLORS["text"], "size": 13},
        margin={"l": 18, "r": 18, "t": 42, "b": 18},
        colorway=[COLORS["mint"], COLORS["cyan"], COLORS["amber"], COLORS["blue"]],
        legend={"orientation": "h", "yanchor": "bottom", "y": 1.02, "x": 0, "title_text": ""},
        showlegend=legend,
        hoverlabel={"bgcolor": COLORS["panel2"], "font_color": COLORS["text"]},
    )
    fig.update_xaxes(gridcolor="rgba(167,180,196,0.12)", zerolinecolor="rgba(167,180,196,0.20)")
    fig.update_yaxes(gridcolor="rgba(167,180,196,0.12)", zerolinecolor="rgba(167,180,196,0.20)")
    return fig


def show_chart(fig, height=420, legend=True):
    style_figure(fig, height, legend)
    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displayModeBar": False, "responsive": True, "staticPlot": False},
    )


def go_to(page):
    st.session_state["navigation"] = page


def download_project_files():
    st.markdown("<div class='download-label'>PROJECT FILES</div>", unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    with c1:
        st.download_button(
            "Download full report",
            (DOWNLOADS / "Full_Project_Report.docx").read_bytes(),
            file_name="Full_Project_Report_County_Budget_Anomaly_Detection.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            use_container_width=True,
        )
    with c2:
        st.download_button(
            "Download executed notebook",
            (DOWNLOADS / "Full_Project_Notebook.ipynb").read_bytes(),
            file_name="Full_Project_County_Budget_Anomaly_Detection.ipynb",
            mime="application/x-ipynb+json",
            use_container_width=True,
        )
    with c3:
        st.download_button(
            "Download results archive",
            (DOWNLOADS / "Full_Project_Results.zip").read_bytes(),
            file_name="Full_Project_Results.zip",
            mime="application/zip",
            use_container_width=True,
        )


def render_sidebar():
    with st.sidebar:
        st.markdown(
            """<div class="brand"><div class="brand-mark"><span></span><span></span><span></span></div>
            <div><div class="brand-name">COUNTY BUDGET WATCH</div>
            <div class="brand-sub">Kenya | FY 2025/26</div></div></div>""",
            unsafe_allow_html=True,
        )
        st.radio("Project sections", PAGES, key="navigation", label_visibility="collapsed")
        st.markdown(
            """<div class="sidebar-status"><div class="status-line"><i></i> VERIFIED ANALYSIS</div>
            <dl><dt>Coverage</dt><dd>47 counties, 3 periods</dd>
            <dt>Records</dt><dd>141 county-periods</dd>
            <dt>Extraction</dt><dd>24 of 24 checks passed</dd>
            <dt>Methods</dt><dd>4 unsupervised models</dd></dl></div>""",
            unsafe_allow_html=True,
        )
        st.markdown(
            """<div class="sidebar-foot">Statistical flags support further professional review. They are not findings of wrongdoing.</div>""",
            unsafe_allow_html=True,
        )


def overview_page():
    st.markdown(
        """<section class="hero">
        <div class="hero-main"><div class="kicker">BSc Data Science and Analytics | Final research project</div>
        <h1>Kenya County<br>Budget Watch</h1>
        <p class="hero-title">Unsupervised Anomaly Detection in Kenyan County Government Budget Expenditure Using Machine Learning</p>
        <p class="hero-copy">A reproducible screening system that turns three official budget implementation reports into comparable county indicators, four-model anomaly evidence, and clear review explanations.</p></div>
        <aside class="hero-aside"><div class="kicker">MAIN FINDING</div>
        <div class="hero-score">0.430</div><div class="hero-score-label">Baseline F1-score | One-Class SVM</div>
        <p>The strongest baseline alignment with documented fiscal issues. The best tested setting, nu = 0.16, reached an F1-score of 0.478.</p>
        <div class="hero-rule"></div><p class="small">The result supports further validation. It does not establish irregular expenditure or wrongdoing.</p></aside></section>""",
        unsafe_allow_html=True,
    )
    st.button("Explore the county evidence", on_click=go_to, args=("Explore counties",), type="primary")
    metric_strip([
        ("47", "Counties"), ("141", "County-period observations"), ("8", "Fiscal features"),
        ("4", "Approved models"), ("19", "Consensus review observations"), ("24 / 24", "Extraction checks passed"),
    ])

    section_title("The project in one view", "Public data, consistent screening, professional review")
    left, right = st.columns([1.45, 1], gap="large")
    with left:
        chart = POOLED.sort_values("f1")
        fig = px.bar(
            chart, x="f1", y="model", orientation="h", color="model", color_discrete_map=MODEL_COLORS,
            text=chart["f1"].map(lambda x: f"{x:.3f}"), title="Baseline F1-score against the documented reference",
        )
        fig.update_traces(textposition="outside", cliponaxis=False)
        fig.update_xaxes(range=[0, 0.52], title="F1-score")
        fig.update_yaxes(title="")
        show_chart(fig, 390, False)
    with right:
        st.markdown(
            """<div class="finding-list">
            <div><b>19</b><p>county-period observations received review flags from at least two models.</p></div>
            <div><b>4</b><p>counties showed persistence: Nairobi and Samburu in all three periods; Mombasa and Isiolo in two.</p></div>
            <div><b>6 + 5</b><p>review observations had arrears ratio and OSR performance as their largest single drivers, respectively.</p></div>
            <div><b>0.322</b><p>mean pairwise Jaccard agreement. Models often detect different forms of deviation.</p></div>
            </div>""",
            unsafe_allow_html=True,
        )

    section_title("From official reports to review evidence")
    st.markdown(
        """<div class="pipeline">
        <div><span>01</span><b>Acquire</b><p>Three public OCoB reports with file hashes.</p></div>
        <div><span>02</span><b>Extract</b><p>County-anchored PDF parsing and 24 audits.</p></div>
        <div><span>03</span><b>Engineer</b><p>Eight features, standardised within each period.</p></div>
        <div><span>04</span><b>Detect</b><p>Isolation, reconstruction, density, and boundary models.</p></div>
        <div><span>05</span><b>Validate</b><p>Documented reference, agreement, and sensitivity.</p></div>
        <div><span>06</span><b>Review</b><p>Rankings, persistence, and feature explanations.</p></div>
        </div>""",
        unsafe_allow_html=True,
    )
    note_box(
        "How to use this dashboard",
        "Start with Explore counties for the map and review queue. Use County profiles for period-by-period explanations, Model comparison for performance, and Validation and robustness for the evidence limits. Methods and data documents every source and setting.",
    )
    download_project_files()


def explore_page():
    page_header(
        "INTERACTIVE EVIDENCE EXPLORER",
        "Explore counties",
        "Filter all 141 observations, inspect the geography of reported fiscal profiles, and export the exact review set shown on screen.",
    )
    with st.container(border=True):
        r1c1, r1c2, r1c3 = st.columns([1.25, 0.85, 1.2])
        with r1c1:
            periods = st.multiselect("Reporting periods", ["Q1", "Q2", "Q3"], default=["Q1", "Q2", "Q3"])
        with r1c2:
            min_consensus = st.slider("Minimum model consensus", 0, 4, 0)
        with r1c3:
            counties = st.multiselect("Counties", sorted(OBS["county"].unique()), placeholder="All counties")
        r2c1, r2c2, r2c3 = st.columns([1.25, 0.85, 1.2])
        with r2c1:
            search = st.text_input("Search county", placeholder="Type part of a county name")
        with r2c2:
            review_only = st.checkbox("Review observations only", value=False)
        with r2c3:
            map_metric = st.selectbox(
                "Map indicator",
                ["consensus", "overall_absorption", "dev_absorption", "osr_performance", "arrears_ratio"],
                format_func=lambda x: FEATURE_LABELS.get(x, "Model consensus"),
            )

    filtered = OBS[OBS["period"].isin(periods)].copy()
    filtered = filtered[filtered["consensus"] >= min_consensus]
    if counties:
        filtered = filtered[filtered["county"].isin(counties)]
    if search.strip():
        filtered = filtered[filtered["county"].str.contains(search.strip(), case=False, regex=False)]
    if review_only:
        filtered = filtered[filtered["review_flag"] == 1]

    metric_strip([
        (len(filtered), "Filtered observations"),
        (filtered["county"].nunique(), "Counties in view"),
        (int(filtered["review_flag"].sum()), "Consensus review observations"),
        (int(filtered["high_priority_flag"].sum()), "High-priority observations"),
    ])
    if filtered.empty:
        st.warning("No observations match these filters. Reduce the minimum consensus or clear a filter.")
        return

    left, right = st.columns([1.5, 1], gap="large")
    with left:
        section_title("County indicator map", "Mean indicator and maximum consensus across selected periods")
        geo = D["geojson"]
        grouped = filtered.groupby("county", as_index=False).agg(
            value=(map_metric, "mean"), max_consensus=("consensus", "max"),
            observations=("period", "count"), review_periods=("review_flag", "sum"),
        )
        grouped["shapeName"] = grouped["county"].replace({"Taita-Taveta": "Taita Taveta", "Tharaka-Nithi": "Tharaka"})
        all_geo = pd.DataFrame({"shapeName": [f["properties"]["shapeName"] for f in geo["features"]]})
        map_data = all_geo.merge(grouped, on="shapeName", how="left")
        fig = px.choropleth(
            map_data, geojson=geo, locations="shapeName", featureidkey="properties.shapeName",
            color="value", color_continuous_scale=["#111a2b", "#155e63", "#22d3ee", "#34d399"],
            hover_name="county",
            hover_data={"value": ":.2f", "max_consensus": True, "review_periods": True, "shapeName": False},
            fitbounds="locations",
        )
        fig.update_geos(visible=False, bgcolor="rgba(0,0,0,0)", projection_type="mercator")
        fig.update_coloraxes(colorbar_title=FEATURE_LABELS.get(map_metric, "Consensus"), colorbar_thickness=12)
        show_chart(fig, 520, False)
        st.caption("Grey areas are outside the current filter. Boundaries: geoBoundaries through the Humanitarian Data Exchange.")
    with right:
        section_title("Review queue", "Highest consensus first")
        queue = filtered.sort_values(["consensus", "period"], ascending=[False, True]).head(14)
        fig = px.bar(
            queue.iloc[::-1], x="consensus", y="county", color="period", orientation="h",
            color_discrete_map={"Q1": COLORS["cyan"], "Q2": COLORS["blue"], "Q3": COLORS["mint"]},
            text="consensus",
        )
        fig.update_traces(textposition="outside", cliponaxis=False)
        fig.update_xaxes(range=[0, 4.5], dtick=1, title="Models flagging the observation")
        fig.update_yaxes(title="")
        show_chart(fig, 520, True)

    section_title("Multivariate view", "Each point is one county-period observation")
    c1, c2 = st.columns([0.8, 2.2])
    with c1:
        x_feature = st.selectbox("Horizontal axis", FEATURES[:7], index=0, format_func=lambda x: FEATURE_LABELS[x])
        y_feature = st.selectbox("Vertical axis", FEATURES[:7], index=3, format_func=lambda x: FEATURE_LABELS[x])
        st.markdown("<div class='interpretation'>Points further from the main group are candidates for review. Colour shows model consensus, and symbol shows the reporting period.</div>", unsafe_allow_html=True)
    with c2:
        fig = px.scatter(
            filtered, x=x_feature, y=y_feature, color="consensus", symbol="period",
            size="budget_total", size_max=24, hover_name="county",
            hover_data={"budget_total": ":,.0f", "arrears_ratio": ":.2f", "consensus": True},
            color_continuous_scale=["#334155", "#22d3ee", "#34d399"], range_color=[0, 4],
            labels={x_feature: FEATURE_LABELS[x_feature], y_feature: FEATURE_LABELS[y_feature]},
        )
        fig.update_coloraxes(colorbar_title="Consensus", colorbar_dtick=1)
        show_chart(fig, 460, True)

    section_title("Filtered records", "Sorted by review priority and consensus")
    table_cols = [
        "period", "county", "consensus", "review_flag", "overall_absorption",
        "dev_absorption", "osr_performance", "arrears_ratio", "reference_reason", "explanation",
    ]
    display = filtered[table_cols].sort_values(["review_flag", "consensus", "period"], ascending=[False, False, True])
    st.dataframe(
        display,
        use_container_width=True,
        hide_index=True,
        height=430,
        column_config={
            "review_flag": st.column_config.CheckboxColumn("Review"),
            "consensus": st.column_config.ProgressColumn("Consensus", min_value=0, max_value=4, format="%d"),
            "overall_absorption": st.column_config.NumberColumn("Overall absorption", format="%.1f%%"),
            "dev_absorption": st.column_config.NumberColumn("Development absorption", format="%.1f%%"),
            "osr_performance": st.column_config.NumberColumn("OSR performance", format="%.1f%%"),
            "arrears_ratio": st.column_config.NumberColumn("Arrears ratio", format="%.1f%%"),
            "explanation": st.column_config.TextColumn("Feature explanation", width="large"),
            "reference_reason": st.column_config.TextColumn("Documented reference", width="medium"),
        },
    )
    st.download_button(
        "Download filtered observations",
        filtered.to_csv(index=False),
        file_name="filtered_county_budget_review.csv",
        mime="text/csv",
        type="primary",
    )


def profiles_page():
    page_header(
        "COUNTY-LEVEL INTERPRETATION",
        "County profiles",
        "Trace each county across Q1, Q2, and Q3, compare model support, and inspect the fiscal features behind a selected observation.",
    )
    c1, c2 = st.columns([1.5, 1])
    with c1:
        county = st.selectbox("County", sorted(OBS["county"].unique()), index=sorted(OBS["county"].unique()).index("Nairobi"))
    with c2:
        focus_period = st.selectbox("Focus period", ["Q3", "Q2", "Q1"])
    county_data = OBS[OBS["county"] == county].sort_values("period_order")
    focus = county_data[county_data["period"] == focus_period].iloc[0]
    rank = PERSIST[PERSIST["county"] == county].iloc[0]

    metric_strip([
        (int(rank["periods_flagged"]), "Periods with review flag"),
        (f"{rank['mean_consensus']:.2f}", "Mean model consensus"),
        (int(rank["total_model_flags"]), "Total model flags"),
        (int(rank["reference_periods"]), "Periods in documented reference"),
    ])
    left, right = st.columns([1.2, 1], gap="large")
    with left:
        section_title("Fiscal trajectory", "Values are percentages; budget size is excluded")
        indicator = st.selectbox(
            "Indicator",
            ["overall_absorption", "dev_absorption", "rec_absorption", "osr_performance", "arrears_ratio", "dev_budget_share", "personnel_share"],
            format_func=lambda x: FEATURE_LABELS[x],
            key="profile_indicator",
        )
        compare = OBS.groupby("period")[indicator].mean().reindex(["Q1", "Q2", "Q3"])
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=county_data["period"], y=county_data[indicator], mode="lines+markers+text",
            text=county_data[indicator].map(lambda x: f"{x:.1f}"), textposition="top center",
            line={"color": COLORS["mint"], "width": 3}, marker={"size": 11}, name=county,
        ))
        fig.add_trace(go.Scatter(
            x=compare.index, y=compare.values, mode="lines+markers", line={"color": COLORS["muted"], "width": 2, "dash": "dot"},
            marker={"size": 8}, name="47-county mean",
        ))
        fig.update_yaxes(title="Percent")
        show_chart(fig, 400, True)
    with right:
        section_title("Model support by period", "A coloured cell means the model flagged that observation")
        matrix = np.array([[int(county_data[county_data["period"] == p][col].iloc[0]) for p in ["Q1", "Q2", "Q3"]] for col in MODEL_FLAGS.values()])
        fig = go.Figure(go.Heatmap(
            z=matrix, x=["Q1", "Q2", "Q3"], y=list(MODEL_FLAGS.keys()),
            colorscale=[[0, "#111a2b"], [1, COLORS["mint"]]], zmin=0, zmax=1,
            text=np.where(matrix == 1, "FLAG", "clear"), texttemplate="%{text}", showscale=False,
            hovertemplate="%{y} | %{x}: %{text}<extra></extra>",
        ))
        show_chart(fig, 400, False)

    section_title(f"What distinguishes {county} in {focus_period}", "Period-standardised deviations from the county mean")
    zcols = [f"z_{f}" for f in FEATURES]
    zvalues = focus[zcols].astype(float).values
    driver = pd.DataFrame({"feature": [FEATURE_LABELS[f] for f in FEATURES], "deviation": zvalues})
    driver = driver.sort_values("deviation")
    fig = px.bar(
        driver, x="deviation", y="feature", orientation="h", color="deviation",
        color_continuous_scale=[COLORS["coral"], "#334155", COLORS["cyan"]], range_color=[-3, 3],
        text=driver["deviation"].map(lambda x: f"{x:+.2f} SD"),
    )
    fig.update_traces(textposition="outside", cliponaxis=False)
    fig.update_coloraxes(showscale=False)
    fig.update_xaxes(title="Standardised deviation", zeroline=True)
    fig.update_yaxes(title="")
    show_chart(fig, 430, False)

    c1, c2 = st.columns([1, 1])
    with c1:
        note_box(
            f"{focus_period} review status: {'review observation' if focus['review_flag'] else 'no consensus review flag'}",
            str(focus["explanation"]) if pd.notna(focus["explanation"]) else "No top-three feature explanation was recorded for this observation.",
            "warning" if focus["review_flag"] else "info",
        )
    with c2:
        reference_text = county_data[county_data["reference_reason"].notna()][["period", "reference_reason"]]
        text = " | ".join(f"{r.period}: {r.reference_reason}" for r in reference_text.itertuples()) if len(reference_text) else "This county is absent from the documented proxy reference in all three periods. That is not proof that no issue exists."
        note_box("Documented fiscal reference", text)
    st.dataframe(
        county_data[["period", "consensus", "overall_absorption", "dev_absorption", "osr_performance", "arrears_ratio", "reference_reason", "explanation"]],
        use_container_width=True, hide_index=True,
    )
    st.download_button("Download this county profile", county_data.to_csv(index=False), file_name=f"{county.lower().replace(' ', '_')}_profile.csv", mime="text/csv")


def model_comparison_page():
    page_header(
        "COMPARATIVE MODEL EVIDENCE",
        "Model comparison",
        "Compare baseline detection volume, alignment with documented issues, period variation, model agreement, and computational cost.",
    )
    note_box(
        "Interpretation",
        "Precision, recall, and F1-score measure agreement with a 63-observation proxy reference. They do not measure proven fraud detection. The baseline One-Class SVM has the strongest F1-score, while low agreement shows that the models capture different patterns.",
    )
    models = st.multiselect(
        "Methods to display",
        list(MODEL_COLORS.keys()),
        default=["Isolation Forest", "Autoencoder", "DBSCAN", "One-Class SVM", "Consensus >= 2"],
    )
    if not models:
        st.warning("Select at least one method.")
        return
    data = POOLED[POOLED["model"].isin(models)]
    section_title("Baseline validation performance", "Pooled across all three reporting periods")
    long = data.melt(id_vars="model", value_vars=["precision", "recall", "f1"], var_name="measure", value_name="score")
    long["measure"] = long["measure"].map({"precision": "Precision", "recall": "Recall", "f1": "F1-score"})
    fig = px.bar(
        long, x="model", y="score", color="measure", barmode="group",
        color_discrete_map={"Precision": COLORS["cyan"], "Recall": COLORS["amber"], "F1-score": COLORS["mint"]},
        text=long["score"].map(lambda x: f"{x:.3f}"),
    )
    fig.update_traces(textposition="outside", cliponaxis=False)
    fig.update_yaxes(range=[0, 0.82], title="Score")
    fig.update_xaxes(title="")
    show_chart(fig, 440, True)

    left, right = st.columns([1, 1], gap="large")
    with left:
        section_title("F1-score by period", "Performance is not stable across cumulative reports")
        period_data = METRICS[(METRICS["period"] != "Pooled") & (METRICS["model"].isin(models))]
        pivot = period_data.pivot(index="model", columns="period", values="f1").reindex(columns=["Q1", "Q2", "Q3"])
        fig = go.Figure(go.Heatmap(
            z=pivot.values, x=pivot.columns, y=pivot.index,
            colorscale=[[0, "#111a2b"], [0.5, "#155e63"], [1, COLORS["mint"]]], zmin=0, zmax=0.65,
            text=np.vectorize(lambda x: f"{x:.3f}")(pivot.values), texttemplate="%{text}",
            colorbar={"title": "F1-score", "thickness": 12},
        ))
        show_chart(fig, 400, False)
    with right:
        section_title("Model agreement", "Jaccard overlap between model flag sets")
        pairs = D["model_agreement"]
        base_models = ["Isolation Forest", "Autoencoder", "DBSCAN", "One-Class SVM"]
        matrix = pd.DataFrame(np.eye(4), index=base_models, columns=base_models)
        for r in pairs.itertuples():
            matrix.loc[r.model_a, r.model_b] = r.jaccard
            matrix.loc[r.model_b, r.model_a] = r.jaccard
        fig = go.Figure(go.Heatmap(
            z=matrix.values, x=matrix.columns, y=matrix.index,
            colorscale=[[0, "#111a2b"], [1, COLORS["cyan"]]], zmin=0, zmax=1,
            text=np.vectorize(lambda x: f"{x:.3f}")(matrix.values), texttemplate="%{text}",
            colorbar={"title": "Jaccard", "thickness": 12},
        ))
        show_chart(fig, 400, False)

    left, right = st.columns([1.3, 1], gap="large")
    with left:
        section_title("Flag volume by period", "DBSCAN varies most across reports")
        flag_data = METRICS[(METRICS["period"] != "Pooled") & (METRICS["model"].isin(models))]
        fig = px.bar(
            flag_data, x="period", y="flagged", color="model", barmode="group",
            color_discrete_map=MODEL_COLORS, text="flagged", category_orders={"period": ["Q1", "Q2", "Q3"]},
        )
        fig.update_traces(textposition="outside", cliponaxis=False)
        fig.update_yaxes(title="Flagged observations", range=[0, 17])
        show_chart(fig, 410, True)
    with right:
        section_title("Runtime", "Mean fit and score time per period")
        runtime = D["model_runtime"].groupby("model", as_index=False)["seconds"].mean().sort_values("seconds")
        fig = px.bar(runtime, x="seconds", y="model", orientation="h", color="model", color_discrete_map=MODEL_COLORS, text=runtime["seconds"].map(lambda x: f"{x:.3f} s"))
        fig.update_traces(textposition="outside", cliponaxis=False)
        fig.update_xaxes(title="Seconds", type="log")
        fig.update_yaxes(title="")
        show_chart(fig, 410, False)
    st.caption("Runtimes are environment-specific and are included for reproducibility, not as universal benchmarks.")


def validation_page():
    page_header(
        "PROXY VALIDATION AND ROBUSTNESS",
        "Validation and robustness",
        "Examine how model outputs align with documented fiscal issues and how sensitive the results are to parameter choices.",
    )
    reference_counts = OBS.groupby("period")["reference_flag"].sum().reindex(["Q1", "Q2", "Q3"])
    metric_strip([
        ("63", "Proxy reference observations"),
        (int(reference_counts["Q1"]), "Q1 reference observations"),
        (int(reference_counts["Q2"]), "Q2 reference observations"),
        (int(reference_counts["Q3"]), "Q3 reference observations"),
    ])
    note_box(
        "The reference is not complete ground truth",
        "The reference codes low OSR performance, low development absorption, large arrears or receivables, and Q3 OSR above 100 percent of annual target. A county may have a documented issue without being a multivariate outlier, and a flagged county may have a reasonable explanation.",
        "warning",
    )
    section_title("Precision and recall trade-off", "Point labels show F1-score")
    fig = px.scatter(
        POOLED, x="recall", y="precision", color="model", size="flagged", size_max=32,
        color_discrete_map=MODEL_COLORS, hover_name="model",
        text=POOLED["f1"].map(lambda x: f"F1 {x:.3f}"),
        labels={"recall": "Recall", "precision": "Precision", "flagged": "Flags"},
    )
    fig.update_traces(textposition="top center")
    fig.update_xaxes(range=[0, 0.38])
    fig.update_yaxes(range=[0.35, 0.75])
    show_chart(fig, 450, True)
    st.dataframe(
        POOLED[["model", "flagged", "true_positives", "precision", "recall", "f1"]].sort_values("f1", ascending=False),
        use_container_width=True, hide_index=True,
        column_config={
            "precision": st.column_config.NumberColumn("Precision", format="%.3f"),
            "recall": st.column_config.NumberColumn("Recall", format="%.3f"),
            "f1": st.column_config.NumberColumn("F1-score", format="%.3f"),
        },
    )

    section_title("Parameter sensitivity", "Compare each tested setting with its baseline")
    c1, c2 = st.columns([0.75, 2.25])
    with c1:
        selected_model = st.selectbox("Model", SENSITIVITY["model"].unique())
        model_sens = SENSITIVITY[SENSITIVITY["model"] == selected_model].copy()
        best = model_sens.loc[model_sens["f1"].idxmax()]
        st.markdown(
            f"<div class='best-setting'><span>BEST TESTED SETTING</span><b>{esc(best['parameter'])} = {esc(best['value'])}</b><p>F1-score {best['f1']:.3f} | precision {best['precision']:.3f} | recall {best['recall']:.3f}</p></div>",
            unsafe_allow_html=True,
        )
        st.markdown("<div class='interpretation'>A stronger tested setting is evidence for refinement, not a reason to replace the baseline silently.</div>", unsafe_allow_html=True)
    with c2:
        model_sens["setting"] = model_sens["parameter"].astype(str) + " = " + model_sens["value"].astype(str)
        fig = go.Figure()
        for measure, color in [("precision", COLORS["cyan"]), ("recall", COLORS["amber"]), ("f1", COLORS["mint"])]:
            fig.add_trace(go.Scatter(
                x=model_sens["setting"], y=model_sens[measure], mode="lines+markers+text",
                text=model_sens[measure].map(lambda x: f"{x:.3f}"), textposition="top center",
                line={"color": color, "width": 3}, marker={"size": 10}, name=measure.title(),
            ))
        fig.update_yaxes(title="Score", range=[0, 0.9])
        show_chart(fig, 430, True)
    st.dataframe(model_sens, use_container_width=True, hide_index=True)

    section_title("Explore the documented reference", "The proxy labels used in validation")
    ref = OBS[OBS["reference_flag"] == 1][["period", "county", "reference_reason", "consensus", "review_flag"]].copy()
    c1, c2 = st.columns(2)
    with c1:
        ref_period = st.multiselect("Reference periods", ["Q1", "Q2", "Q3"], default=["Q1", "Q2", "Q3"])
    with c2:
        ref_search = st.text_input("Search reference county")
    ref = ref[ref["period"].isin(ref_period)]
    if ref_search.strip():
        ref = ref[ref["county"].str.contains(ref_search.strip(), case=False, regex=False)]
    st.dataframe(ref.sort_values(["period", "county"]), use_container_width=True, hide_index=True, height=360)


def methods_page():
    page_header(
        "RESEARCH DESIGN AND REPRODUCIBILITY",
        "Methods and data",
        "Inspect the study scope, official sources, feature definitions, extraction audits, model settings, and reproduction files.",
    )
    st.markdown(
        """<div class="method-lead"><div><span>DESIGN</span><b>Comparative computational study</b><p>Four unsupervised algorithms are applied to the same county-period dataset and evaluated with a common proxy reference.</p></div>
        <div><span>UNIT OF ANALYSIS</span><b>County-period observation</b><p>47 counties x 3 cumulative FY 2025/26 reports, producing 141 observations.</p></div>
        <div><span>ETHICAL SCOPE</span><b>Public aggregate records only</b><p>No human participants, private records, named officials, procurement files, or individual transactions.</p></div></div>""",
        unsafe_allow_html=True,
    )
    section_title("Official data sources", "Office of the Controller of Budget")
    for report in D["metadata"]["source_reports"]:
        with st.expander(f"{report['period']} | {report['filename']} | Published {report['publication']}"):
            st.markdown(f"[Open the official OCoB source]({report['url']})")
            st.code(f"SHA-256\n{report['sha256']}", language="text")
    st.caption("Q2 and Q3 are cumulative reports for the same financial year, not independent financial years.")

    section_title("Feature engineering", "All features are standardised separately within Q1, Q2, and Q3")
    feature_definitions = pd.DataFrame([
        ("Overall absorption", "Total expenditure divided by total approved budget."),
        ("Development absorption", "Development expenditure divided by development budget."),
        ("Recurrent absorption", "Recurrent expenditure divided by recurrent budget."),
        ("Own-source revenue performance", "Actual own-source revenue divided by the annual target."),
        ("Development budget share", "Development budget as a share of the total budget."),
        ("Personnel expenditure share", "Employee compensation as a share of total expenditure."),
        ("Arrears to budget ratio", "Reported arrears and receivables relative to the total budget."),
        ("Log budget size", "Natural logarithm of total budget to control scale differences."),
    ], columns=["Feature", "Definition"])
    st.dataframe(feature_definitions, use_container_width=True, hide_index=True)
    note_box(
        "Why period-specific standardisation matters",
        "Cumulative absorption and revenue indicators change as the financial year progresses. Standardising within each period reduces the risk that a county appears unusual only because of reporting timing.",
    )

    section_title("Extraction quality", "Every required table was tested before modelling")
    audits = D["extraction_audit"]
    metric_strip([
        (f"{int(audits['passed'].sum())} / {len(audits)}", "Audit checks passed"),
        ("47 x 12", "County table extractions per period set"),
        ("Kshs 0.05m", "Maximum reconciliation tolerance"),
        ("3", "Source files verified by SHA-256"),
    ])
    st.dataframe(audits, use_container_width=True, hide_index=True, height=390)

    section_title("Approved algorithms", "Different assumptions provide complementary review evidence")
    model_table = pd.DataFrame([
        ("Isolation Forest", "Random isolation", "300 trees; contamination 0.12; random state 42", "Shorter isolation paths indicate unusual observations."),
        ("Autoencoder", "Neural reconstruction", "8-4-2-4-8; Adam 0.01; 300 epochs; batch 47", "Higher reconstruction error indicates a poorer fit to the learned pattern."),
        ("DBSCAN", "Density-based clustering", "min_samples 3; period-specific epsilon from k-distance knee", "Noise points are treated as anomalies; clusters are not themselves accusations."),
        ("One-Class SVM", "Boundary estimation", "RBF kernel; gamma scale; baseline nu 0.12", "Observations outside the learned support boundary receive flags."),
    ], columns=["Model", "Principle", "Baseline settings", "Review interpretation"])
    st.dataframe(model_table, use_container_width=True, hide_index=True)
    st.markdown(
        """<div class="architecture"><div class="kicker">AUTOENCODER ARCHITECTURE</div>
        <div class="architecture-flow"><b>8</b><span>input features</span><i></i><b>4</b><span>encoder</span><i></i><b>2</b><span>latent representation</span><i></i><b>4</b><span>decoder</span><i></i><b>8</b><span>reconstruction</span></div></div>""",
        unsafe_allow_html=True,
    )
    section_title("Consensus, persistence, and explanation")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("**Consensus review flag**")
        st.write("At least two of the four models flag the same county-period observation.")
    with c2:
        st.markdown("**High-priority flag**")
        st.write("At least three models flag the observation. Fourteen observations meet this rule.")
    with c3:
        st.markdown("**Persistence**")
        st.write("The number of reporting periods in which a county receives a consensus review flag.")
    st.write("Feature explanations rank the largest absolute period-standardised deviations for review observations. They describe the reported fiscal profile; they do not infer intent or cause.")

    section_title("Reproduction package")
    st.write("The executed notebook contains 43 cells, including guarded package installation, resumable downloads, integrity checks, extraction, modelling, validation, sensitivity analysis, and export. All 27 code cells completed in order during final verification.")
    download_project_files()
    st.caption("County boundary geometry: geoBoundaries, Kenya ADM1 simplified, obtained through the Humanitarian Data Exchange. Used for visualisation only.")


def conclusions_page():
    page_header(
        "FINDINGS, LIMITS, AND PRACTICAL USE",
        "Conclusions and use",
        "The study supports structured fiscal screening. Its outputs are review priorities with explanations, not audit findings or accusations.",
    )
    section_title("Answers to the research questions")
    answers = [
        ("Which algorithm performed best?", "One-Class SVM achieved the strongest baseline F1-score of 0.430, with precision 0.667 and recall 0.317. The tested nu value of 0.16 improved F1-score to 0.478."),
        ("Which fiscal features mattered most?", "Arrears ratio was the largest single driver in six review observations. OSR performance was largest in five. Personnel share and development budget share each led in two."),
        ("How well did outputs align with documented issues?", "Alignment varied by model and period. The proxy reference contained 63 observations, but it is not complete ground truth, so recall remained limited."),
        ("Which counties showed persistence?", "Nairobi and Samburu received review flags in all three periods. Mombasa and Isiolo received them in two periods."),
        ("How sensitive were the results?", "Sensitivity was material. One-Class SVM with nu 0.16 performed best among tested settings, while DBSCAN results changed substantially with epsilon."),
    ]
    for idx, (question, answer) in enumerate(answers, start=1):
        st.markdown(
            f"<div class='answer'><span>{idx:02d}</span><div><b>{esc(question)}</b><p>{esc(answer)}</p></div></div>",
            unsafe_allow_html=True,
        )

    section_title("Recommended use")
    left, right = st.columns([1, 1], gap="large")
    with left:
        st.markdown("### For oversight practice")
        st.write("Use One-Class SVM as the primary comparative candidate in the next validation cycle, while retaining the other models for alternative forms of deviation.")
        st.write("Review persistent counties through their specific feature drivers rather than applying one interpretation to every flag.")
        st.write("Combine model screening with explicit fiscal rules, especially for low development absorption, and record the outcome of every professional follow-up.")
    with right:
        st.markdown("### For system development")
        st.write("Add professionally reviewed outcomes from county-specific OCoB and Auditor-General follow-up, with clear audit-period mapping.")
        st.write("Extend the panel to additional financial years before introducing temporal models.")
        st.write("Publish model settings and sensitivity summaries with every quarterly ranking, and avoid presenting uncalibrated scores as probabilities.")

    section_title("Limits that must remain visible")
    st.markdown(
        """<div class="limits"><div><b>Small, related sample</b><p>Only 47 observations are available per period, and the three reports are cumulative within one financial year.</p></div>
        <div><b>Proxy labels</b><p>The reference is incomplete. Counties outside it may still warrant review, and counties inside it may have valid explanations.</p></div>
        <div><b>No causal claims</b><p>The models identify statistical deviations. They do not estimate fraud, financial loss, responsibility, or intent.</p></div>
        <div><b>Model dependence</b><p>Rankings change with parameters and reporting period. Results should not be treated as a universal algorithm ranking.</p></div></div>""",
        unsafe_allow_html=True,
    )
    note_box(
        "Pilot to full project",
        "The pilot used one annual FY 2024/25 report and 47 counties. Its two-model consensus F1-score was 0.63. On the larger FY 2025/26 panel, consensus F1-score was 0.244 and One-Class SVM became the leading baseline. This change shows why pilot rankings must be tested again.",
        "warning",
    )
    st.markdown(
        """<div class="closing"><div class="kicker">RESPONSIBLE INTERPRETATION</div>
        <h2>Use the flags to decide where to look next.</h2>
        <p>Professional judgement, supporting records, and documented follow-up remain essential.</p></div>""",
        unsafe_allow_html=True,
    )
    download_project_files()


load_styles()
render_sidebar()
page = st.session_state.get("navigation", PAGES[0])
if page == "Project overview":
    overview_page()
elif page == "Explore counties":
    explore_page()
elif page == "County profiles":
    profiles_page()
elif page == "Model comparison":
    model_comparison_page()
elif page == "Validation and robustness":
    validation_page()
elif page == "Methods and data":
    methods_page()
elif page == "Conclusions and use":
    conclusions_page()

st.markdown(
    "<div class='app-footer'>Claire Wangui Mwarari | BSc Data Science and Analytics | Public OCoB data | FY 2025/26</div>",
    unsafe_allow_html=True,
)
