
const API_BASE = 'http://127.0.0.1:5000/api';

async function apiRequest(path, options = {}) {
    const response = await fetch(`${API_BASE}${path}`, {
        credentials: 'include',
        ...options,
        headers: {
            ...(options.headers || {})
        }
    });

    const contentType = response.headers.get('content-type') || '';
    const data = contentType.includes('application/json')
        ? await response.json()
        : { message: await response.text() };

    if (!response.ok) {
        throw new Error(
            data.message || data.error || `Request failed (${response.status})`
        );
    }

    return data;
}

function formatArea(value) {
    if (value === null || value === undefined || value === '') {
        return 'Not available';
    }

    return `${Number(value).toFixed(2)} cm²`;
}

function formatDate(value) {
    if (!value) return '—';

    const date = new Date(value);

    if (Number.isNaN(date.getTime())) return String(value);

    return date.toLocaleDateString();
}

function getVisitKind(visit) {
    return visit.capture_method === 'doctor_camera' ||
           visit.calibration_method === 'doctor'
        ? 'clinic'
        : 'home';
}

function getImageUrl(visit, type) {
    const fields = {
        original: ['original_image_url', 'original_url'],
        mask: ['mask_url'],
        overlay: ['overlay_url']
    };

    for (const field of fields[type] || []) {
        if (visit[field]) return visit[field];
    }

    return null;
}
