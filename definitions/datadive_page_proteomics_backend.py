from pathlib import Path

import pandas as pd
import plotly.graph_objects as go

from shiny import reactive, render, req, ui
from shinywidgets import render_widget
from faicons import icon_svg


def load_proteomics_data():
    # Path to the proteomics Excel file
    df = pd.read_excel(
        "assets/proteomics_summary.xlsx",
        sheet_name="Summary"
    )

    return df


def load_proteomics_histogram():
    # Load precomputed histogram data
    df = pd.read_excel(
        "assets/proteomics_summary.xlsx",
        sheet_name="Histogram"
    )

    return df

def get_distribution_note(hist, selected_age):

    if selected_age == "Both":
        ages = ["age_9", "age_17"]
    else:
        ages = [selected_age]

    missing_ages = []

    for age in ages:
        column = f"Count_{age}"

        if column not in hist.columns:
            missing_ages.append(
                age.replace("_", " ").capitalize()
            )

        elif not hist[column].notna().any():
            missing_ages.append(
                age.replace("_", " ").capitalize()
            )

    if missing_ages:
        return (
            "No NPX data available for "
            + " and ".join(missing_ages)
            + "."
        )

    return ""

def proteomics_server(input, output, session):

    # Load proteomics summary data
    @reactive.calc
    def summary_data():
        return load_proteomics_data()

    # Load proteomics histogram data
    @reactive.calc
    def histogram_data():
        return load_proteomics_histogram()

    # Get selected protein
    @reactive.calc
    def selected_protein():

        protein_id = input.proteomics_selected_id()
        req(protein_id)

        df = summary_data()

        protein = df[
            df["OlinkID"].astype(str) == str(protein_id)
        ]

        req(not protein.empty)

        return protein.iloc[0]

    # Get histogram data for selected protein
    @reactive.calc
    def selected_histogram():

        protein = selected_protein()
        df = histogram_data()

        protein_histogram = df[
            df["OlinkID"].astype(str) == str(protein["OlinkID"])
        ].sort_values("BinStart")

        return protein_histogram

    # Display selected protein information
    @render.ui
    def proteomics_details():

        protein = selected_protein()

        return ui.div(

            ui.div(
                "SELECTED PROTEIN",
                class_="omics-eyebrow"
            ),

            ui.h3(
                "Protein Expression Distribution"
            ),

            ui.div(
                ui.strong(
                    str(protein["Assay"])
                ),

                ui.span(
                    str(protein["OlinkID"]),
                    class_="proteomics-detail-meta"
                ),

                class_="proteomics-selected-protein"
            )
        )

    # Display a message when NPX data is unavailable
    @render.text
    def proteomics_distribution_note():

        hist = selected_histogram()
        selected_age = input.proteomics_distribution_age()

        return get_distribution_note(hist, selected_age)

    # Render protein expression distribution
    @render_widget
    def proteomics_distribution():

        hist = selected_histogram()
        selected_age = input.proteomics_distribution_age()

        fig = go.Figure()

        ages = [
            ("age_9", "Age 9", "#84a8cc"),
            ("age_17", "Age 17", "#496ca7")
        ]

        # Determine available measurement waves
        available_columns = []

        for age, label, color in ages:

            column = f"Count_{age}"

            if (
                column in hist.columns
                and hist[column].notna().any()
            ):
                available_columns.append(column)

        # Determine maximum count based on stacked bars
        # Keep the y-axis consistent across measurement waves
        if available_columns:
            max_count = float(
                hist[available_columns].sum(axis=1).max()
            )
        else:
            max_count = 0

        # Add histogram bars per measurement wave
        for age, label, color in ages:

            column = f"Count_{age}"

            # Skip unavailable measurement waves
            if column not in hist.columns:
                continue

            if not hist[column].notna().any():
                continue

            # Only display selected measurement waves
            if selected_age not in ("Both", age):
                continue

            fig.add_trace(
                go.Bar(
                    x=hist["BinCenter"],
                    y=hist[column],
                    width=hist["BinWidth"] * 0.88,
                    name=label,

                    marker=dict(
                        color=color,
                        line=dict(width=0)
                    ),

                    customdata=hist[
                        ["BinStart", "BinEnd"]
                    ].to_numpy(),

                    hovertemplate=(
                        "NPX: %{customdata[0]:.1f}"
                        " – %{customdata[1]:.1f}"
                        "<br>Count: %{y}"
                        "<extra></extra>"
                    )
                )
            )

        fig.update_layout(
            barmode="stack",
            bargap=0.12,
            barcornerradius=3,
            template="plotly_white",

            height=360,
            autosize=True,

            paper_bgcolor="white",
            plot_bgcolor="white",

            margin=dict(
                l=50,
                r=15,
                t=15,
                b=70
            ),
            xaxis=dict(
                title=dict(
                    text="NPX",
                    standoff=12
                ),
                showgrid=False,
                zeroline=False,
                showline=True,
                linecolor="#D7E0EF",
                linewidth=1,
                tickfont=dict(
                    size=11,
                    color="#64748B"
                ),
                ticks=""
            ),
            yaxis=dict(
                title=dict(
                    text="Count",
                    standoff=12
                ),
                range=[0, max(1, max_count * 1.12)],
                gridcolor="#EDF1F6",
                gridwidth=1,
                zeroline=False,
                showline=False,
                tickfont=dict(
                    size=11,
                    color="#64748B"
                ),
                ticks=""
            ),

            legend=dict(
                orientation="h",
                x=0.5,
                xanchor="center",
                y=-0.23,
                traceorder="normal",
                font=dict(
                    size=11,
                    color="#64748B"
                )
            ),

            font=dict(
                family="inherit",
                color="#34435C",
                size=12
            ),

            hoverlabel=dict(
                bgcolor="white",
                bordercolor="#D7E0EF",
                font_color="#203D89",
                font_size=12
            )
        )

        if not hist.empty:

            fig.update_xaxes(
                range=[
                    float(hist["BinStart"].min()),
                    float(hist["BinEnd"].max())
                ]
            )

        # Display a message when no histogram data is available
        if not fig.data:
            fig.add_annotation(
                text="No NPX data available",
                x=0.5,
                y=0.5,
                xref="paper",
                yref="paper",
                showarrow=False,
                font=dict(
                    size=14,
                    color="#64748b"
                )
            )

        return fig

    @render.ui
    def proteomics_table():
        df = summary_data()
        columns = [
            ("Assay", "Protein / Assay Name"),
            ("OlinkID", "Olink ID"),
            ("UniProt", "UniProt ID"),
            ("PercentageAboveLOD_Age9", "Above LOD — Age 9"),
            ("PercentageAboveLOD_Age17", "Above LOD — Age 17")
        ]

        headers = []
        for index, (column, label) in enumerate(columns):
            headers.append(
                ui.tags.th(
                    ui.tags.button(
                        label,
                        class_="proteomics-sort-button",
                        type="button",
                        data_col=str(index)
                    ),
                    scope="col",
                    aria_sort="none"
                )
            )

        headers.append(
            ui.tags.th(
                "View",
                class_="proteomics-view-header",
                scope="col"
            )
        )
        rows = []
        for _, row in df.iterrows():
            cells = []

            for column, label in columns:
                value = row[column]

                if pd.isna(value):
                    cell_content = "—"
                    sort_value = ""

                elif column.startswith("PercentageAboveLOD"):
                    cell_content = ui.span(
                        f"{float(value):.2f}%",
                        class_="proteomics-lod-badge"
                    )
                    sort_value = str(float(value))

                else:
                    cell_content = str(value)
                    sort_value = str(value)

                cells.append(
                    ui.tags.td(
                        cell_content,
                        data_sort=sort_value
                    )
                )

            # Add distribution view button
            cells.append(
                ui.tags.td(
                    ui.tags.button(
                        icon_svg("chevron-right", height="0.8em"),
                        type="button",
                        class_="proteomics-view-button",
                        title="View protein expression distribution",
                        aria_label=f"View distribution for {row['Assay']}"
                    ),
                    class_="proteomics-view-cell"
                )
            )

            # Make each protein row selectable
            rows.append(
                ui.tags.tr(
                    *cells,
                    class_="proteomics-selectable-row",
                    data_protein_id=str(row["OlinkID"]),
                    tabindex="0",
                    aria_label=(
                        f"View NPX distribution for {row['Assay']}"
                    )
                )
            )

        # Return the complete table
        return ui.div(
            ui.tags.table(
                ui.tags.thead(
                    ui.tags.tr(*headers)
                ),
                ui.tags.tbody(*rows),
                class_="proteomics-table"
            ),
            class_="proteomics-table-wrapper"
        )
