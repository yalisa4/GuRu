from shiny import ui
from shinywidgets import output_widget

from faicons import icon_svg
from definitions.terms_and_styles import placeholder_panel

from .welcome_page_backend import reporter_colors
page_id = 'welcome'

def welcome_page_header():

    return ui.div(
        ui.div(
            ui.span(
                "Generation R Cohort",
                class_="hero-eyebrow"
            )
        ),
        ui.h1(
            "Welcome to GuRu",
            class_="hero-title"
        ),
        ui.p(
            "Explore the Generation R Study, inspect collection waves, "
            "and compare participant sample overlap.",
            class_="hero-subtitle"
        ),
        class_="welcome-hero"
    )

def timeline_header():
    return ui.div(
        ui.div(
            icon_svg("calendar-days"),
            class_="timeline-header-icon"
        ),
        ui.div(
            ui.h2(
                "Explore the timeline",
                class_="timeline-header-title"
            ),
            ui.p(
                "Select a wave to inspect its metadata and associated files.",
                class_="timeline-header-subtitle"
            ),
            class_="timeline-header-content"
        ),
        class_="timeline-header"
    )

def information_about_wave():
    return ui.div(
        ui.span(
            "Information about",
            class_="timeline-information-about-span"
        ),
        *[
            ui.div(
                ui.span(
                    class_="reporter-dot",
                    style=f"background-color: {color};"
                ),
                ui.span(key.title()),
                class_="reporter-legend-item"
            )
            for key, color in reporter_colors.items()
        ],
        class_="timeline-information-about-div"
    )

def welcome_page(tab_name):
    return ui.nav_panel(
        ' Welcome!',
        # placeholder_panel(
        #     'This *Timeline* plot is a placeholder, the age spans and assessment ids need to be cleaned and updated with additional info.'
        #     '&ensp;A **sample size overlap tool** based on the same data is also currently under development'
        # ),
        ui.page_fluid(
            welcome_page_header(),
            timeline_header(),
            information_about_wave(),

            ui.div(
                # Timeline
                ui.div(
                    output_widget("timeline", fillable=True),
                    id="timeline-container"
                ),

                # Side panel
                ui.div(
                    ui.tags.button(
                        "×",
                        id="close-panel"
                    ),
                    ui.span(id="blob-reporter"),
                    ui.h3(id="blob-title"),
                    ui.p(id="blob-data-group"),
                    id="blob-panel"
                ),
                id="timeline-layout"
            )
        ),

        ui.include_js("www/custom_js_components/timeline.js"),
        icon=icon_svg('gamepad'),
        value=tab_name
    )