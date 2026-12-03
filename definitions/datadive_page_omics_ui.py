from shiny import ui
from faicons import icon_svg


def omics_page():

    return ui.div(

        # Breadcrumb navigation
        ui.div(
            ui.input_action_link(
                "datadive_back_omics",
                "Data Dives"
            ),
            icon_svg("chevron-right", height="0.7em"),
            ui.span(
                "OMICS",
                style="color: #203d89; font-weight: 600;"
            ),
            class_="omics-breadcrumb"
        ),

        # Page introduction
        ui.div(
            "MOLECULAR DATA DOMAINS",
            class_="omics-eyebrow"
        ),

        ui.h1(
            "OMICS",
            class_="omics-title"
        ),

        ui.p(
            "Explore the different molecular data types "
            "available within Generation R, their structure, "
            "and their potential applications in research.",
            class_="omics-description"
        ),

        # Data domain cards
        ui.div(
            ui.div(

                # Card header
                ui.div(
                    ui.div(
                        icon_svg(
                            "diagram-project",
                            height="1.5em"
                        ),
                        class_="omics-card-icon"
                    ),

                    class_="omics-card-header"
                ),

                # Card content
                ui.h3(
                    "Proteomics",
                    class_="omics-card-title"
                ),

                ui.p(
                    "Explore protein expression, detection rates, "
                    "longitudinal relationships, and biological "
                    "variation.",
                    class_="omics-card-description"
                ),

                # Open Proteomics
                ui.input_action_button(
                    "datadive_open_proteomics",
                    ui.TagList(
                        "Explore Proteomics",
                        icon_svg(
                            "chevron-right",
                            height="0.8em"
                        )
                    ),
                    class_="omics-card-button"
                ),
                class_="omics-card"
            ),
            class_="omics-card-grid"
        ),
        class_="omics-page"
    )