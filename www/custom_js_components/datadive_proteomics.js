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