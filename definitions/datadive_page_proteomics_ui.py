from shiny import ui
from faicons import icon_svg
from shinywidgets import output_widget


def proteomics_page():

    return ui.div(

        # Breadcrumb navigation
        ui.div(
            ui.input_action_link(
                "datadive_proteomics_home",
                "Data Dives"
            ),

            icon_svg("chevron-right", height="0.7em"),

            ui.input_action_link(
                "datadive_back_proteomics",
                "OMICS"
            ),

            icon_svg("chevron-right", height="0.7em"),

            ui.span(
                "Proteomics",
                style="color: #203d89; font-weight: 600;"
            ),

            class_="omics-breadcrumb"
        ),

        # Page introduction
        ui.div(
            "MOLECULAR DATA",
            class_="omics-eyebrow"
        ),

        ui.h1(
            "Proteomics",
            class_="omics-title"
        ),

        ui.p(
            "Explore protein expression, detection rates, "
            "longitudinal relationships, and biological variation "
            "within Generation R.",
            class_="omics-description"
        ),

        ui.div(
            # Left panel - Proteomics table
            ui.div(

                ui.h3("Proteomics data"),

                ui.output_ui("proteomics_table"),

                class_="proteomics-table-container"
            ),

            # Right panel - Protein distribution
            ui.div(
                # Close button
                ui.tags.button(
                    icon_svg("xmark"),
                    type="button",
                    class_="proteomics-close-button",
                    id="proteomics_close_panel",
                    title="Close distribution panel",
                    aria_label="Close distribution panel"
                ),
                ui.output_ui("proteomics_details"),
                ui.div(
                    ui.span(
                        "Measurement wave",
                        class_="proteomics-wave-label"
                    ),
                    ui.input_radio_buttons(
                        "proteomics_distribution_age",
                        None,
                        choices={
                            "age_9": "Age 9",
                            "age_17": "Age 17",
                            "Both": "Both"
                        },
                        selected="Both",
                        inline=True
                    ),

                    class_="proteomics-wave-selector"
                ),
                # Protein distribution chart
                ui.div(

                    output_widget(
                        "proteomics_distribution",
                        width="100%",
                        height="360px"
                    ),

                    class_="proteomics-chart-container"
                ),

                # Missing data notification
                ui.div(
                    ui.output_text(
                        "proteomics_distribution_note"
                    ),
                    class_="proteomics-distribution-note"
                ),
                id="proteomics_distribution_panel",
                class_="proteomics-distribution-panel"
            ),
            id="proteomics_content_grid",
            class_="proteomics-content-grid"
        ),
    )
