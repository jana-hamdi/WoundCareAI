
const historyList = document.getElementById('historyList');
const historyFilter = document.getElementById('historyFilter');

let allVisits = [];

async function loadVisitHistory() {
    historyList.textContent = 'Loading visit history...';

    try {
        const data = await apiRequest('/visits');

        allVisits = data.visits || [];

        renderVisitHistory();

    } catch (error) {
        historyList.textContent =
            `Unable to load visit history: ${error.message}`;
    }
}

function renderVisitHistory() {
    const filter = historyFilter.value;

    const filteredVisits = allVisits.filter(visit => {
        return filter === 'all' || getVisitKind(visit) === filter;
    });

    historyList.replaceChildren();

    if (!filteredVisits.length) {
        const empty = document.createElement('p');
        empty.className = 'muted';
        empty.textContent = 'No visits found.';
        historyList.appendChild(empty);
        return;
    }

    filteredVisits.forEach(visit => {
        const card = document.createElement('article');
        card.className = 'visit-card';
        card.dataset.kind = getVisitKind(visit);

        const image = document.createElement('img');
        image.className = 'visit-thumb';
        image.alt = 'Wound visit image';

        const imageUrl = getImageUrl(visit, 'original');

        if (imageUrl) {
            image.src = imageUrl;
        } else {
            image.hidden = true;
        }

        const details = document.createElement('div');

        const title = document.createElement('h3');
        title.textContent =
            getVisitKind(visit) === 'clinic'
                ? 'Clinic visit'
                : 'Home photo follow-up';

        const meta = document.createElement('div');
        meta.className = 'visit-meta';

        const date = document.createElement('span');
        date.textContent = formatDate(visit.created_at);

        const method = document.createElement('span');
        method.className = 'tag';
        method.textContent = visit.calibration_method || 'No calibration';

        meta.append(date, method);

        const note = document.createElement('p');
        note.textContent = visit.doctor_notes || 'No notes recorded.';

        details.append(title, meta, note);

        const area = document.createElement('div');
        area.className = 'visit-area';

        area.textContent =
            visit.area_cm2 == null
                ? `${visit.pixel_area ?? '—'} px²`
                : formatArea(visit.area_cm2);

        const areaCaption = document.createElement('small');
        areaCaption.textContent =
            visit.area_cm2 == null
                ? 'Pixel area'
                : 'Estimated area';

        area.appendChild(areaCaption);

        card.append(image, details, area);

        historyList.appendChild(card);
    });
}

historyFilter?.addEventListener('change', renderVisitHistory);

loadVisitHistory();
