console.log("timeline.js loaded");

function initializeTimeline() {
    const plot = document.querySelector("#timeline .js-plotly-plot");
    const panel = document.getElementById("blob-panel");
    const title = document.getElementById("blob-title");
    const closeButton = document.getElementById("close-panel");
    const reporter = document.getElementById("blob-reporter");
    const dataGroupElement = document.getElementById("blob-data-group");

    if (!plot || typeof plot.on !== "function" ||
        !panel || !title || !closeButton) {
        setTimeout(initializeTimeline, 200);
        return;
    }

    function resizeTimeline() {
        requestAnimationFrame(() => {
            if (window.Plotly) {
                window.Plotly.Plots.resize(plot);
            } else {
                window.dispatchEvent(new Event("resize"));
            }
        });
    }

    // Open panel
    plot.on("plotly_click", function(data) {
    const point = data.points[0];

    if (!point || !point.customdata) return;

    const [
        reporterName,
        reporterColor,
        dataGroup,
        dataType,
        minAge,
        maxAge
    ] = point.customdata;

    title.textContent = point.text;

    reporter.textContent = reporterName;
    reporter.style.backgroundColor = reporterColor;

    dataGroupElement.textContent = dataGroup;

    console.log({
        reporterName,
        reporterColor,
        dataGroup,
        dataType,
        minAge,
        maxAge
    });

    panel.classList.add("active");

    resizeTimeline();
    });

    // Close panel
    closeButton.addEventListener("click", function() {
        panel.classList.remove("active");

        resizeTimeline();
    });
}

initializeTimeline();