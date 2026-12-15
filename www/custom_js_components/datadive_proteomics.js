function sortProteomicsTable(button) {

    const table = button.closest("table");
    const header = button.closest("th");
    const tbody = table.querySelector("tbody");
    const columnIndex = Number(button.dataset.col);

    // Determine sorting direction
    const ascending =
        header.getAttribute("aria-sort") !== "ascending";

    // Reset sorting indicators
    table.querySelectorAll("th").forEach(th => {
        th.setAttribute("aria-sort", "none");
    });

    // Update active sorting indicator
    header.setAttribute(
        "aria-sort",
        ascending ? "ascending" : "descending"
    );

    const rows = Array.from(tbody.rows);

    // Sort table rows
    rows.sort((a, b) => {

        const valueA = a.cells[columnIndex].dataset.sort;
        const valueB = b.cells[columnIndex].dataset.sort;

        // Place missing values at the bottom
        if (valueA === "" && valueB === "") return 0;
        if (valueA === "") return 1;
        if (valueB === "") return -1;

        let comparison;

        // Sort percentage columns numerically
        if (columnIndex >= 3) {

            comparison = Number(valueA) - Number(valueB);

        } else {

            // Sort protein metadata alphabetically
            comparison = valueA.localeCompare(
                valueB,
                undefined,
                {
                    numeric: true,
                    sensitivity: "base"
                }
            );
        }

        return ascending ? comparison : -comparison;

    });

    // Update table order
    rows.forEach(row => tbody.appendChild(row));
}

document.addEventListener("click", function (event) {

    const button = event.target.closest(
        ".proteomics-table .proteomics-sort-button"
    );

    if (button) {
        sortProteomicsTable(button);
    }

});

/* =========================================================
   Proteomics - Protein selection and distribution panel
   ========================================================= */

(function () {

    // Prevent duplicate event listeners
    if (window.proteomicsPanelInitialized) {
        return;
    }

    window.proteomicsPanelInitialized = true;


    // Resize the chart after a layout change
    function resizeProteomicsChart() {

        window.requestAnimationFrame(function () {

            const chart = document.querySelector(
                "#proteomics_distribution .js-plotly-plot, " +
                "#proteomics_distribution.js-plotly-plot"
            );

            if (chart && window.Plotly) {
                window.Plotly.Plots.resize(chart);
            }

            window.dispatchEvent(new Event("resize"));

        });

    }


    // Select a protein
    function selectProtein(row) {

        const grid = document.getElementById(
            "proteomics_content_grid"
        );

        if (!grid || !window.Shiny) {
            return;
        }

        const proteinId = row.dataset.proteinId;

        if (!proteinId) {
            return;
        }

        // Remove previous row selection
        grid.querySelectorAll(
            ".proteomics-selectable-row"
        ).forEach(function (item) {

            item.classList.remove("is-selected");

        });

        // Highlight selected row
        row.classList.add("is-selected");

        // Display the distribution panel
        grid.classList.add("has-selection");

        // Send selected protein to Shiny
        Shiny.setInputValue(
            "proteomics_selected_id",
            proteinId,
            {priority: "event"}
        );

        resizeProteomicsChart();

    }


    // Close distribution panel
    function closeProteinPanel() {

        const grid = document.getElementById(
            "proteomics_content_grid"
        );

        if (!grid) {
            return;
        }

        grid.classList.remove("has-selection");

        grid.querySelectorAll(
            ".proteomics-selectable-row"
        ).forEach(function (row) {

            row.classList.remove("is-selected");

        });

        if (window.Shiny) {

            Shiny.setInputValue(
                "proteomics_selected_id",
                null,
                {priority: "event"}
            );

        }

        resizeProteomicsChart();

    }


    // Handle mouse clicks
    document.addEventListener("click", function (event) {

        const closeButton = event.target.closest(
            "#proteomics_close_panel"
        );

        if (closeButton) {

            closeProteinPanel();
            return;

        }

        const row = event.target.closest(
            ".proteomics-selectable-row"
        );

        if (row) {

            selectProtein(row);

        }

    });


    // Handle keyboard interaction
    document.addEventListener("keydown", function (event) {

        if (event.key === "Escape") {

            const grid = document.getElementById(
                "proteomics_content_grid"
            );

            if (
                grid &&
                grid.classList.contains("has-selection")
            ) {
                closeProteinPanel();
            }

        }

        const row = event.target.closest(
            ".proteomics-selectable-row"
        );

        if (
            row &&
            event.target === row &&
            (
                event.key === "Enter" ||
                event.key === " "
            )
        ) {

            event.preventDefault();

            selectProtein(row);

        }

    });

})();