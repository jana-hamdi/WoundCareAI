
const imageInput = document.getElementById('woundImage');
const previewWrap = document.getElementById('previewWrap');
const imagePreview = document.getElementById('imagePreview');
const uploadMessage = document.getElementById('uploadMessage');

let selectedPreviewUrl = null;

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
            'Please choose a JPG, PNG, or WebP image.';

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

document.getElementById('removeImage')?.addEventListener('click', () => {
    imageInput.value = '';
    previewWrap.hidden = true;

    if (selectedPreviewUrl) {
        URL.revokeObjectURL(selectedPreviewUrl);
        selectedPreviewUrl = null;
    }
});

document.getElementById('uploadForm')?.addEventListener('submit', async event => {
    event.preventDefault();

    const file = imageInput.files?.[0];

    if (!file) {
        uploadMessage.textContent = 'Please select an image first.';
        return;
    }

    const calibrationMethod =
        document.getElementById('calibrationMethod')?.value || 'coin';

    const button = document.getElementById('analyzeButton');

    button.disabled = true;
    button.textContent = 'Uploading and analyzing...';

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
            'Your analysis has been completed successfully.';

    } catch (error) {
        uploadMessage.textContent =
            `Analysis failed: ${error.message}`;

    } finally {
        button.disabled = false;
        button.innerHTML =
            'Upload and analyze <i data-lucide="arrow-up-right"></i>';

        window.lucide?.createIcons();
    }
});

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

        const img = document.createElement('img');
        img.alt = item.label;

        if (item.url) {
            img.src = item.url;
        }

        const label = document.createElement('span');
        label.textContent = item.label;

        card.append(img, label);
        imagesContainer.appendChild(card);
    });

    const colors = data.color_distribution || {};

    const areaValue = data.area_cm2 == null
        ? 'Not available'
        : `${Number(data.area_cm2).toFixed(2)} cm²`;

    const metrics = [
        ['Pixel area', data.pixel_area ?? 'Not available'],
        ['Estimated wound area', areaValue],
        ['Calibration method', data.calibration_method || '—'],
        ['Calibration status', data.calibration_status || '—'],
        ['Red / pink', `${Number(colors.red_pink ?? 0).toFixed(1)}%`],
        ['Yellow', `${Number(colors.yellow ?? 0).toFixed(1)}%`],
        ['Dark', `${Number(colors.dark ?? 0).toFixed(1)}%`],
        ['Other', `${Number(colors.other ?? 0).toFixed(1)}%`]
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
}
