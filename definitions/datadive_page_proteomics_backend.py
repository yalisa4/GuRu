from pathlib import Path

import pandas as pd
from shiny import render, ui


def load_proteomics_data():
    # Path to the proteomics Excel file
    df = pd.read_excel('assets/proteomics_summary.xlsx')

    return df

def proteomics_server(input, output, session):

    @render.ui
    def proteomics_table():

        df = load_proteomics_data()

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

            rows.append(ui.tags.tr(*cells))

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