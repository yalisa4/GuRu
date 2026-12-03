
from shiny import ui
from faicons import icon_svg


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

        # Proteomics content
        ui.div(
            ui.h3("Proteomics data"),

            ui.p(
                "Proteomics data and interactive visualisations "
                "will be available here."
            ),
            style="""
                background: white;
                border: 1px solid #d7e0ef;
                border-radius: 18px;
                padding: 25px;
            """
        ),
        class_="omics-page"
    )
