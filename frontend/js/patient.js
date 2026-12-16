
const imageInput = document.getElementById('woundImage');
const previewWrap = document.getElementById('previewWrap');
const imagePreview = document.getElementById('imagePreview');
const uploadMessage = document.getElementById('uploadMessage');

const uploadForm = document.getElementById('uploadForm');
const analyzeButton = document.getElementById('analyzeButton');

let selectedPreviewUrl = null;
let progressChart = null;


// Image validation and preview
imageInput?.addEventListener('change', () => {
    const file = imageInput.files?.[0];

    if (!file) return;

    const allowedTypes = [
        'image/jpeg',
        'image/png',
        'image/webp'
    ];

    if (!allowedTypes.includes(file.type)) {
        uploadMessage.textContent =
            'Please select a JPG, PNG, or WebP image.';

        imageInput.value = '';
        return;
    }

    if (file.size > 10 * 1024 * 1024) {
        uploadMessage.textContent =
            'Image size must not exceed 10 MB.';

        imageInput.value = '';
        return;
    }

    if (selectedPreviewUrl) {
        URL.revokeObjectURL(selectedPreviewUrl);
    }

    selectedPreviewUrl = URL.createObjectURL(file);

    imagePreview.src = selectedPreviewUrl;
    previewWrap.hidden = false;

    uploadMessage.textContent = '';
});


// Remove selected image
document.getElementById('removeImage')?.addEventListener('click', () => {
    imageInput.value = '';

    previewWrap.hidden = true;

    if (selectedPreviewUrl) {
        URL.revokeObjectURL(selectedPreviewUrl);
        selectedPreviewUrl = null;
    }
});


// Upload and analyze
uploadForm?.addEventListener('submit', async event => {
    event.preventDefault();

    const file = imageInput.files?.[0];

    if (!file) {
        uploadMessage.textContent =
            'Please select an image first.';
        return;
    }

    const calibrationMethod =
        document.getElementById('calibrationMethod').value;

    analyzeButton.disabled = true;
    analyzeButton.textContent = 'Uploading and analyzing...';

    uploadMessage.textContent =
        'Your image is being processed. Please wait.';

    const formData = new FormData();

    formData.append('image', file);
    formData.append('calibration_method', calibrationMethod);

    try {
        const result = await apiRequest('/visits/analyze', {
            method: 'POST',
            body: formData
        });

        renderAnalysis(result);

        uploadMessage.textContent =
            'Analysis completed successfully.';

        updatePatientStats(result);

        updateProgressChart(result);

    } catch (error) {
        uploadMessage.textContent =
            `Unable to analyze image: ${error.message}`;

    } finally {
        analyzeButton.disabled = false;

        analyzeButton.innerHTML =
            'Upload and analyze <i data-lucide="arrow-up-right"></i>';

        window.lucide?.createIcons();
    }
});


// Display analysis results
function renderAnalysis(data) {
    const section = document.getElementById('results');

    section.hidden = false;

    const imagesContainer =
        document.getElementById('resultImages');

    imagesContainer.replaceChildren();

    const images = [
        {
            label: 'Original image',
            url: data.original_image_url || data.original_image
        },
        {
            label: 'Wound mask',
            url: data.mask_url || data.mask_path || data.mask
        },
        {
            label: 'Overlay',
            url: data.overlay_url || data.overlay_path || data.overlay
        }
    ];

    images.forEach(item => {
        const card = document.createElement('div');
        card.className = 'result-image-card';

        if (item.url) {
            const img = document.createElement('img');

            img.src = item.url;
            img.alt = item.label;

            card.appendChild(img);
        } else {
            const placeholder = document.createElement('span');
            placeholder.textContent = 'Image unavailable';

            card.appendChild(placeholder);
        }

        const label = document.createElement('span');
        label.textContent = item.label;

        card.appendChild(label);

        imagesContainer.appendChild(card);
    });

    const colors = data.color_distribution || {};

    const metrics = [
        ['Pixel area', data.pixel_area ?? 'Not available'],

        [
            'Estimated wound area',
            data.area_cm2 == null
                ? 'Not available'
                : `${Number(data.area_cm2).toFixed(2)} cm²`
        ],

        ['Calibration method', data.calibration_method || '—'],

        ['Calibration status', data.calibration_status || '—'],

        ['Red / pink', formatPercentage(colors.red_pink)],

        ['Yellow', formatPercentage(colors.yellow)],

        ['Dark', formatPercentage(colors.dark)],

        ['Other', formatPercentage(colors.other)]
    ];

    const metricsContainer =
        document.getElementById('resultMetrics');

    metricsContainer.replaceChildren();

    metrics.forEach(([label, value]) => {
        const chip = document.createElement('div');
        chip.className = 'metric-chip';

        const title = document.createElement('span');
        title.textContent = label;

        const result = document.createElement('b');
        result.textContent = value;

        chip.append(title, result);

        metricsContainer.appendChild(chip);
    });

    section.scrollIntoView({
        behavior: 'smooth',
        block: 'start'
    });

    window.lucide?.createIcons();
}


// Format percentages
function formatPercentage(value) {
    if (value === null || value === undefined) {
        return 'Not available';
    }

    return `${Number(value).toFixed(1)}%`;
}


// Update patient dashboard statistics
function updatePatientStats(data) {
    const visitCount =
        document.getElementById('visitCount');

    const latestArea =
        document.getElementById('latestArea');

    const lastVisit =
        document.getElementById('lastVisit');

    if (visitCount) {
        visitCount.textContent = '1';
    }

    if (latestArea) {
        latestArea.textContent =
            data.area_cm2 == null
                ? 'Pixel area only'
                : `${Number(data.area_cm2).toFixed(2)} cm²`;
    }

    if (lastVisit) {
        lastVisit.textContent =
            new Date().toLocaleDateString();
    }
}


// Progress chart
function updateProgressChart(data) {
    const canvas =
        document.getElementById('patientProgressChart');

    if (!canvas || !window.Chart) return;

    // A physical area chart requires a valid cm² measurement.
    if (data.area_cm2 == null) {
        if (progressChart) {
            progressChart.destroy();
            progressChart = null;
        }

        return;
    }

    if (progressChart) {
        progressChart.destroy();
    }

    progressChart = new Chart(canvas, {
        type: 'line',

        data: {
            labels: [
                new Date().toLocaleDateString()
            ],

            datasets: [{
                label: 'Estimated wound area (cm²)',

                data: [
                    Number(data.area_cm2)
                ],

                borderColor: '#9b5f45',

                backgroundColor: 'rgba(155,95,69,0.12)',

                fill: true,

                tension: 0.35,

                pointRadius: 5
            }]
        },

        options: {
            responsive: true,

            maintainAspectRatio: false,

            plugins: {
                legend: {
                    display: false
                }
            },

            scales: {
                y: {
                    beginAtZero: false,

                    title: {
                        display: true,
                        text: 'Area (cm²)'
                    }
                }
            }
        }
    });
}


// Initialize icons
window.lucide?.createIcons();
