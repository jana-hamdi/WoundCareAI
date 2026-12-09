const areaCanvas = document.getElementById('areaTrendChart');
const colorCanvas = document.getElementById('colorTrendChart');
const visitLabels = ['28 Nov', '05 Dec', '12 Dec'];
const gridColor = '#eee9e1';

if (window.Chart && areaCanvas) {
  new Chart(areaCanvas, {
    type: 'line',
    data: { labels: visitLabels, datasets: [{
      label: 'Estimated area (cm²)', data: [9.1, 8.4, 7.8],
      borderColor: '#9b5f45', backgroundColor: 'rgba(155,95,69,.12)',
      fill: true, tension: .35, pointRadius: 5, pointHoverRadius: 7,
      pointBackgroundColor: '#9b5f45', borderWidth: 2.5
    }] },
    options: { responsive: true, maintainAspectRatio: false,
      plugins: { legend: { display: false }, tooltip: { callbacks: { label: c => `${c.parsed.y.toFixed(1)} cm² (illustrative)` } } },
      scales: { y: { beginAtZero: false, title: { display: true, text: 'Area (cm²)' }, grid: { color: gridColor } }, x: { grid: { display: false } } }
    }
  });
}
if (window.Chart && colorCanvas) {
  new Chart(colorCanvas, {
    type: 'line',
    data: { labels: visitLabels, datasets: [
      { label: 'Red / pink', data: [55,59,62], borderColor: '#9b5f45', backgroundColor: 'rgba(155,95,69,.08)', tension: .35, borderWidth: 2, pointRadius: 4 },
      { label: 'Yellow', data: [30,27,24], borderColor: '#c8a85d', backgroundColor: 'rgba(200,168,93,.08)', tension: .35, borderWidth: 2, pointRadius: 4 },
      { label: 'Dark', data: [10,9,8], borderColor: '#62594d', backgroundColor: 'rgba(98,89,77,.08)', tension: .35, borderWidth: 2, pointRadius: 4 },
      { label: 'Other', data: [5,5,6], borderColor: '#b9afa2', backgroundColor: 'rgba(185,175,162,.08)', tension: .35, borderWidth: 2, pointRadius: 4 }
    ] },
    options: { responsive: true, maintainAspectRatio: false,
      interaction: { mode: 'index', intersect: false },
      plugins: { legend: { display: false }, tooltip: { callbacks: { label: c => `${c.dataset.label}: ${c.parsed.y}% (illustrative)` } } },
      scales: { y: { min: 0, max: 100, title: { display: true, text: 'Share of wound pixels (%)' }, ticks: { callback: v => `${v}%` }, grid: { color: gridColor } }, x: { grid: { display: false } } }
    }
  });
}
