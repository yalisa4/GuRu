console.log("timeline.js loaded");

function initializeTimeline() {
    const plot = document.querySelector("#timeline .js-plotly-plot");
    const panel = document.getElementById("blob-panel");
    const title = document.getElementById("blob-title");
    const closeButton = document.getElementById("close-panel");
    const reporter = document.getElementById("blob-reporter");
    const dataGroupElement = document.getElementById("blob-data-group");

    let selectedBlob = null;

    // Wait until all elements are available
    if (!plot || typeof plot.on !== "function" ||
        !panel || !title || !closeButton ||
        !reporter || !dataGroupElement) {
        setTimeout(initializeTimeline, 200);
        return;
    }

    // Resize timeline
    function resizeTimeline() {
        requestAnimationFrame(() => {
            if (window.Plotly) {
                window.Plotly.Plots.resize(plot);
            } else {
                window.dispatchEvent(new Event("resize"));
            }
        });
    }

    // Remove previous selection
    function clearSelection() {
        if (selectedBlob === null) return;

        if (window.Plotly) {
            window.Plotly.restyle(plot, {
                "marker.line.width": 0
            }, [selectedBlob.curveNumber]);
        }

        selectedBlob = null;
    }

    // Highlight selected blob
    function highlightBlob(point) {
        clearSelection();

        if (!window.Plotly) return;

        const lineWidths = new Array(point.data.x.length).fill(0);

        lineWidths[point.pointNumber] = 2;

        window.Plotly.restyle(plot, {
            "marker.line.width": [lineWidths],
            "marker.line.color": "#1e3a8a"
        }, [point.curveNumber]);

        selectedBlob = point;
    }

    // Open panel when clicking a blob
    plot.on("plotly_click", function(data) {
        const point = data.points[0];

        if (!point || !point.customdata) return;

        // Highlight selected blob
        highlightBlob(point);

        // Retrieve wave information
        const [
            reporterName,
            reporterColor,
            dataGroup,
            dataType,
            minAge,
            maxAge
        ] = point.customdata;

        // Update panel content
        title.textContent = point.text;

        reporter.textContent = reporterName.replace(/\b\w/g, char => char.toUpperCase());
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

        // Show panel
        panel.classList.add("active");

        resizeTimeline();
    });

    // Close panel
    closeButton.addEventListener("click", function() {
        panel.classList.remove("active");

        clearSelection();

        resizeTimeline();
    });
}

initializeTimeline();