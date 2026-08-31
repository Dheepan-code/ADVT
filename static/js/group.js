// Group Cohort Analytics Visualizations & AJAX Slicing - Plotly.js

document.addEventListener('DOMContentLoaded', () => {
    applyGroupFilters();
});

function resetFilters() {
    document.getElementById('filter-gender').value = 'All';
    document.getElementById('filter-year').value = 'All';
    applyGroupFilters();
}

function applyGroupFilters() {
    const gender = document.getElementById('filter-gender').value;
    const academicYear = document.getElementById('filter-year').value;

    const url = `/api/group/analytics?gender=${encodeURIComponent(gender)}&academic_year=${encodeURIComponent(academicYear)}`;

    fetch(url)
        .then(response => {
            if (!response.ok) throw new Error('Network response was not ok');
            return response.json();
        })
        .then(data => {
            if (!data.success) {
                console.error(data.message);
                return;
            }

            // 1. Update KPI Cards & Counts
            updateGroupKPIs(data.kpis, data.filtered_count, data.total_count);

            // 2. Render 4 Group Charts
            renderSleepHistogram(data.charts.sleep_distribution);
            renderStressBarChart(data.charts.stress_by_year);
            renderStudyGpaScatter(data.charts.study_vs_gpa);
            renderCorrelationHeatmap(data.charts.correlation_heatmap);
        })
        .catch(error => {
            console.error('Error fetching group analytics:', error);
        });
}

function updateGroupKPIs(kpis, filteredCount, totalCount) {
    document.getElementById('stat-filtered-count').innerText = filteredCount;
    document.getElementById('filter-status-badge').innerHTML = `<span class="fw-bold">${filteredCount}</span> / ${totalCount} Students`;

    document.getElementById('kpi-total').innerText = kpis.total_students;
    document.getElementById('kpi-sleep').innerHTML = `${kpis.avg_sleep}<span class="fs-6 fw-normal text-muted">h</span>`;
    document.getElementById('kpi-stress').innerHTML = `${kpis.avg_stress}<span class="fs-6 fw-normal text-muted">/10</span>`;
    document.getElementById('kpi-study').innerHTML = `${kpis.avg_study}<span class="fs-6 fw-normal text-muted">h</span>`;
    document.getElementById('kpi-screen').innerHTML = `${kpis.avg_screen_time}<span class="fs-6 fw-normal text-muted">h</span>`;
    document.getElementById('kpi-gpa').innerText = kpis.avg_gpa;
    document.getElementById('kpi-attd').innerText = kpis.avg_attendance;
}

// Chart 1: Sleep Hours Distribution Histogram
function renderSleepHistogram(chartData) {
    const trace = {
        x: chartData.values,
        type: 'histogram',
        nbinsx: 12,
        marker: {
            color: '#4f46e5',
            opacity: 0.85,
            line: { color: '#3730a3', width: 1.2 }
        },
        hoverinfo: 'x+y'
    };

    const shapes = [];
    if (chartData.mean > 0) {
        shapes.push({
            type: 'line',
            x0: chartData.mean,
            x1: chartData.mean,
            y0: 0,
            y1: 1,
            yref: 'paper',
            line: {
                color: '#ef4444',
                width: 2.5,
                dash: 'dash'
            }
        });
    }

    const layout = {
        font: { family: 'Plus Jakarta Sans, sans-serif' },
        margin: { l: 45, r: 20, t: 25, b: 40 },
        paper_bgcolor: 'transparent',
        plot_bgcolor: 'transparent',
        xaxis: {
            title: { text: 'Sleep Hours / Day', font: { size: 12, color: '#64748b' } },
            gridcolor: '#f1f5f9',
            zeroline: false
        },
        yaxis: {
            title: { text: 'Student Frequency', font: { size: 12, color: '#64748b' } },
            gridcolor: '#f1f5f9',
            zerolinecolor: '#e2e8f0'
        },
        shapes: shapes,
        annotations: chartData.mean > 0 ? [{
            x: chartData.mean,
            y: 0.95,
            yref: 'paper',
            text: `Mean: ${chartData.mean}h`,
            showarrow: false,
            font: { size: 11, color: '#ef4444', weight: 600 },
            bgcolor: 'rgba(254, 242, 242, 0.9)',
            bordercolor: '#fecaca',
            borderwidth: 1
        }] : [],
        responsive: true
    };

    const config = { responsive: true, displayModeBar: false };
    Plotly.newPlot('group-sleep-histogram', [trace], layout, config);
}

// Chart 2: Average Stress by Academic Year Bar Chart
function renderStressBarChart(chartData) {
    const trace = {
        x: chartData.categories,
        y: chartData.values,
        type: 'bar',
        marker: {
            color: ['#06b6d4', '#3b82f6', '#8b5cf6', '#ec4899', '#f97316'],
            opacity: 0.9,
            line: { color: '#ffffff', width: 1.5 }
        },
        text: chartData.values.map(v => `${v}`),
        textposition: 'outside',
        hoverinfo: 'x+y'
    };

    const layout = {
        font: { family: 'Plus Jakarta Sans, sans-serif' },
        margin: { l: 45, r: 20, t: 25, b: 40 },
        paper_bgcolor: 'transparent',
        plot_bgcolor: 'transparent',
        xaxis: {
            title: { text: chartData.group_name || 'Cohort Category', font: { size: 12, color: '#64748b' } },
            gridcolor: '#f1f5f9',
            zeroline: false
        },
        yaxis: {
            title: { text: 'Avg Stress Level (1-10)', font: { size: 12, color: '#64748b' } },
            range: [0, 10.5],
            gridcolor: '#f1f5f9',
            zerolinecolor: '#e2e8f0'
        },
        responsive: true
    };

    const config = { responsive: true, displayModeBar: false };
    Plotly.newPlot('group-stress-bar', [trace], layout, config);
}

// Chart 3: Study Hours vs GPA Scatter Plot
function renderStudyGpaScatter(chartData) {
    // Update badge in header with Pearson r
    const badgeEl = document.getElementById('scatter-r-badge');
    if (badgeEl && chartData.r_value !== undefined) {
        badgeEl.innerHTML = `r = <strong>${chartData.r_value}</strong>`;
        badgeEl.className = chartData.r_value > 0 ? 'badge bg-success-subtle text-success border' : 'badge bg-light text-dark border';
    }

    const traceScatter = {
        x: chartData.x,
        y: chartData.y,
        mode: 'markers',
        type: 'scatter',
        name: 'Students',
        text: chartData.years.map((y, i) => `${y} | ${chartData.genders[i]}`),
        hovertemplate: '<b>Study:</b> %{x} hrs/day<br><b>GPA:</b> %{y}<br><b>Cohort:</b> %{text}<extra></extra>',
        marker: {
            color: '#8b5cf6',
            size: 8,
            opacity: 0.75,
            line: { color: '#6d28d9', width: 1 }
        }
    };

    const data = [traceScatter];

    if (chartData.trend_x && chartData.trend_x.length > 0) {
        const traceTrend = {
            x: chartData.trend_x,
            y: chartData.trend_y,
            mode: 'lines',
            type: 'scatter',
            name: `Linear Trend (r=${chartData.r_value})`,
            line: {
                color: '#ef4444',
                width: 2.5,
                dash: 'dot'
            },
            hoverinfo: 'name'
        };
        data.push(traceTrend);
    }

    const layout = {
        font: { family: 'Plus Jakarta Sans, sans-serif' },
        margin: { l: 45, r: 20, t: 25, b: 40 },
        paper_bgcolor: 'transparent',
        plot_bgcolor: 'transparent',
        legend: { orientation: 'h', y: 1.15, x: 0.5, xanchor: 'center' },
        xaxis: {
            title: { text: 'Study Hours / Day', font: { size: 12, color: '#64748b' } },
            gridcolor: '#f1f5f9',
            zeroline: false
        },
        yaxis: {
            title: { text: 'Cumulative GPA (0-10)', font: { size: 12, color: '#64748b' } },
            gridcolor: '#f1f5f9',
            zerolinecolor: '#e2e8f0'
        },
        responsive: true
    };

    const config = { responsive: true, displayModeBar: false };
    Plotly.newPlot('group-study-gpa-scatter', data, layout, config);
}

// Chart 4: Lifestyle & Academic Correlation Heatmap
function renderCorrelationHeatmap(chartData) {
    if (!chartData.labels || chartData.labels.length === 0) {
        document.getElementById('group-correlation-heatmap').innerHTML = '<div class="alert alert-light m-3">Insufficient data for correlation matrix.</div>';
        return;
    }

    const trace = {
        z: chartData.z,
        x: chartData.labels,
        y: chartData.labels,
        type: 'heatmap',
        colorscale: [
            [0.0, '#3b82f6'],
            [0.5, '#f8fafc'],
            [1.0, '#ef4444']
        ],
        zmin: -1,
        zmax: 1,
        hoverongaps: false,
        hovertemplate: '%{y} vs %{x}<br><b>Corr:</b> %{z}<extra></extra>'
    };

    // Text annotations on matrix cells
    const annotations = [];
    for (let i = 0; i < chartData.labels.length; i++) {
        for (let j = 0; j < chartData.labels.length; j++) {
            const val = chartData.z[i][j];
            annotations.push({
                x: chartData.labels[j],
                y: chartData.labels[i],
                text: val.toFixed(2),
                font: {
                    family: 'Plus Jakarta Sans',
                    size: 10,
                    color: Math.abs(val) > 0.6 ? '#ffffff' : '#1e293b'
                },
                showarrow: false
            });
        }
    }

    const layout = {
        font: { family: 'Plus Jakarta Sans, sans-serif' },
        margin: { l: 120, r: 20, t: 25, b: 120 },
        paper_bgcolor: 'transparent',
        plot_bgcolor: 'transparent',
        annotations: annotations,
        xaxis: {
            tickangle: -40,
            tickfont: { size: 10 }
        },
        yaxis: {
            tickfont: { size: 10 }
        },
        responsive: true
    };

    const config = { responsive: true, displayModeBar: false };
    Plotly.newPlot('group-correlation-heatmap', [trace], layout, config);
}
