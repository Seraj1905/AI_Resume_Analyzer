// Dashboard Charts Initialization (Chart.js)

document.addEventListener('DOMContentLoaded', () => {
    const resumeCtx = document.getElementById('resumeChart');
    const interviewCtx = document.getElementById('interviewChart');
    const radarCtx = document.getElementById('radarChart');

    if (!resumeCtx && !interviewCtx && !radarCtx) return; // not on dashboard page

    // Fetch metrics datasets from the server API
    fetch('/api/dashboard-charts')
        .then(response => response.json())
        .then(data => {
            // Theme configurations
            const isDark = document.documentElement.getAttribute('data-theme') !== 'light';
            const gridColor = isDark ? 'rgba(255, 255, 255, 0.05)' : 'rgba(0, 0, 0, 0.05)';
            const textColor = isDark ? '#94a3b8' : '#475569';

            // 1. Resume Score Trend Chart
            if (resumeCtx) {
                new Chart(resumeCtx, {
                    type: 'line',
                    data: {
                        labels: data.resume_trend.labels,
                        datasets: [{
                            label: 'ATS Compliance Score',
                            data: data.resume_trend.data,
                            borderColor: '#6366f1',
                            backgroundColor: 'rgba(99, 102, 241, 0.1)',
                            borderWidth: 3,
                            fill: true,
                            tension: 0.4,
                            pointBackgroundColor: '#a855f7',
                            pointBorderColor: '#fff',
                            pointHoverRadius: 6
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: { display: false }
                        },
                        scales: {
                            y: {
                                min: 0,
                                max: 100,
                                grid: { color: gridColor },
                                ticks: { color: textColor }
                            },
                            x: {
                                grid: { display: false },
                                ticks: { color: textColor }
                            }
                        }
                    }
                });
            }

            // 2. Interview Score Trend Chart
            if (interviewCtx) {
                new Chart(interviewCtx, {
                    type: 'line',
                    data: {
                        labels: data.interview_trend.labels,
                        datasets: [{
                            label: 'Interview Score %',
                            data: data.interview_trend.data,
                            borderColor: '#06b6d4',
                            backgroundColor: 'rgba(6, 182, 212, 0.1)',
                            borderWidth: 3,
                            fill: true,
                            tension: 0.3,
                            pointBackgroundColor: '#3b82f6',
                            pointBorderColor: '#fff',
                            pointHoverRadius: 6
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: { display: false }
                        },
                        scales: {
                            y: {
                                min: 0,
                                max: 100,
                                grid: { color: gridColor },
                                ticks: { color: textColor }
                            },
                            x: {
                                grid: { display: false },
                                ticks: { color: textColor }
                            }
                        }
                    }
                });
            }

            // 3. Radar Breakdown Chart (Latest Interview)
            if (radarCtx) {
                new Chart(radarCtx, {
                    type: 'radar',
                    data: {
                        labels: data.latest_interview_breakdown.labels,
                        datasets: [{
                            label: 'Latest Score breakdown',
                            data: data.latest_interview_breakdown.data,
                            backgroundColor: 'rgba(168, 85, 247, 0.2)',
                            borderColor: '#a855f7',
                            borderWidth: 2,
                            pointBackgroundColor: '#a855f7',
                            pointBorderColor: '#fff'
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: { display: false }
                        },
                        scales: {
                            r: {
                                min: 0,
                                max: 100,
                                grid: { color: gridColor },
                                angleLines: { color: gridColor },
                                pointLabels: { color: textColor, font: { family: 'Outfit', size: 11 } },
                                ticks: { display: false }
                            }
                        }
                    }
                });
            }
        })
        .catch(err => console.error("Error loading dashboard metrics charts: ", err));
});
