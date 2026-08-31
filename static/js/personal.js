// Personal Student Wellness Visualizations - Plotly.js

document.addEventListener('DOMContentLoaded', () => {
    loadPersonalCharts();
});

function loadPersonalCharts() {
    fetch('/api/personal/charts')
        .then(response => {
            if (!response.ok) throw new Error('Network response was not ok');
            return response.json();
        })
        .then(data => {
            if (!data.has_data) {
                console.log('No survey data available yet.');
                return;
            }

            renderLifestyleChart(data.lifestyle_chart);
            renderRadarChart(data.radar_chart);
            renderHistoryChart(data.history_chart, data.history_count);
        })
        .catch(error => {
            console.error('Error loading personal charts:', error);
            const containers = ['personal-lifestyle-chart', 'personal-radar-chart', 'personal-history-chart'];
            containers.forEach(id => {
                const el = document.getElementById(id);
                if (el) el.innerHTML = `<div class="alert alert-warning m-3 small">Failed to load chart data. Please refresh or retry.</div>`;
            });
        });
}

function renderLifestyleChart(chartData) {
    const traceStudent = {
        x: chartData.categories,
        y: chartData.student_values,
        name: 'My Habits',
        type: 'bar',
        marker: {
            color: '#4f46e5',
            opacity: 0.9,
            line: { color: '#3730a3', width: 1.5 }
        },
        text: chartData.student_values.map(v => `${v}`),
        textposition: 'auto',
        hoverinfo: 'x+y'
    };

    const traceBenchmark = {
        x: chartData.categories,
        y: chartData.recommended_values,
        name: 'Target Guideline',
        type: 'bar',
        marker: {
            color: '#94a3b8',
            opacity: 0.5,
            line: { color: '#64748b', width: 1 }
        },
        text: chartData.recommended_values.map(v => `${v}`),
        textposition: 'auto',
        hoverinfo: 'x+y'
    };

    const layout = {
        barmode: 'group',
        bargap: 0.25,
        bargroupgap: 0.1,
        font: { family: 'Plus Jakarta Sans, sans-serif' },
        margin: { l: 40, r: 20, t: 20, b: 40 },
        paper_bgcolor: 'transparent',
        plot_bgcolor: 'transparent',
        legend: { orientation: 'h', y: 1.15, x: 0.5, xanchor: 'center' },
        xaxis: {
            showgrid: false,
            zeroline: false
        },
        yaxis: {
            gridcolor: '#f1f5f9',
            zerolinecolor: '#e2e8f0'
        },
        responsive: true
    };

    const config = { responsive: true, displayModeBar: false };
    Plotly.newPlot('personal-lifestyle-chart', [traceStudent, traceBenchmark], layout, config);
}

function renderRadarChart(chartData) {
    // Close polygon
    const rValues = [...chartData.r, chartData.r[0]];
    const thetaLabels = [...chartData.theta, chartData.theta[0]];

    const trace = {
        type: 'scatterpolar',
        r: rValues,
        theta: thetaLabels,
        fill: 'toself',
        fillcolor: 'rgba(79, 70, 229, 0.2)',
        line: {
            color: '#4f46e5',
            width: 2.5
        },
        marker: {
            color: '#4338ca',
            size: 7
        },
        hoverinfo: 'r+theta'
    };

    const layout = {
        polar: {
            radialaxis: {
                visible: true,
                range: [0, 10],
                tickfont: { size: 9, color: '#94a3b8' },
                gridcolor: '#e2e8f0',
                linecolor: '#cbd5e1'
            },
            angularaxis: {
                tickfont: { size: 11, color: '#334155', weight: 600 },
                linecolor: '#cbd5e1',
                gridcolor: '#f1f5f9'
            },
            bgcolor: 'transparent'
        },
        font: { family: 'Plus Jakarta Sans, sans-serif' },
        margin: { l: 60, r: 60, t: 25, b: 25 },
        paper_bgcolor: 'transparent',
        showlegend: false,
        responsive: true
    };

    const config = { responsive: true, displayModeBar: false };
    Plotly.newPlot('personal-radar-chart', [trace], layout, config);
}

function renderHistoryChart(chartData, historyCount) {
    const traceStress = {
        x: chartData.dates,
        y: chartData.stress_levels,
        name: 'Stress Level (1-10)',
        type: 'scatter',
        mode: 'lines+markers',
        line: { color: '#ef4444', width: 2.5 },
        marker: { size: 8, symbol: 'circle' }
    };

    const traceSleep = {
        x: chartData.dates,
        y: chartData.sleep_hours,
        name: 'Sleep Hours',
        type: 'scatter',
        mode: 'lines+markers',
        line: { color: '#4f46e5', width: 2.5 },
        marker: { size: 8, symbol: 'square' }
    };

    const traceGPA = {
        x: chartData.dates,
        y: chartData.gpa_scores,
        name: 'GPA (0-10)',
        type: 'scatter',
        mode: 'lines+markers',
        line: { color: '#10b981', width: 2.5, dash: 'dot' },
        marker: { size: 8, symbol: 'diamond' }
    };

    const annotations = [];
    if (historyCount <= 1) {
        annotations.push({
            xref: 'paper',
            yref: 'paper',
            x: 0.5,
            y: 0.9,
            text: 'First survey recorded. Submit future periodic surveys to visualize multi-point longitudinal trends.',
            showarrow: false,
            font: { size: 12, color: '#64748b' },
            bgcolor: '#f8fafc',
            bordercolor: '#e2e8f0',
            borderwidth: 1,
            borderpad: 6
        });
    }

    const layout = {
        font: { family: 'Plus Jakarta Sans, sans-serif' },
        margin: { l: 40, r: 20, t: 30, b: 40 },
        paper_bgcolor: 'transparent',
        plot_bgcolor: 'transparent',
        legend: { orientation: 'h', y: 1.15, x: 0.5, xanchor: 'center' },
        xaxis: {
            gridcolor: '#f1f5f9',
            zeroline: false
        },
        yaxis: {
            range: [0, 11],
            gridcolor: '#f1f5f9',
            zerolinecolor: '#e2e8f0'
        },
        annotations: annotations,
        responsive: true
    };

    const config = { responsive: true, displayModeBar: false };
    Plotly.newPlot('personal-history-chart', [traceStress, traceSleep, traceGPA], layout, config);
}
