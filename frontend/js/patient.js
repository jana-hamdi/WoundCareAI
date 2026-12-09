const imageInput = document.getElementById('woundImage');
const previewWrap = document.getElementById('previewWrap');
const imagePreview = document.getElementById('imagePreview');
const uploadMessage = document.getElementById('uploadMessage');
let selectedPreviewUrl = null;
imageInput?.addEventListener('change', () => {
  const file = imageInput.files?.[0];
  if (!file) return;
  if (!['image/jpeg','image/png','image/webp'].includes(file.type)) { uploadMessage.textContent = 'Please choose a JPG, PNG, or WebP image.'; imageInput.value=''; return; }
  if (file.size > 10 * 1024 * 1024) { uploadMessage.textContent = 'The selected image is larger than 10 MB.'; imageInput.value=''; return; }
  if (selectedPreviewUrl) URL.revokeObjectURL(selectedPreviewUrl);
  selectedPreviewUrl = URL.createObjectURL(file);
  imagePreview.src = selectedPreviewUrl;
  previewWrap.hidden = false;
  uploadMessage.textContent = '';
});
document.getElementById('removeImage')?.addEventListener('click', () => {
  imageInput.value = ''; previewWrap.hidden = true;
  if (selectedPreviewUrl) URL.revokeObjectURL(selectedPreviewUrl);
});

document.getElementById('uploadForm')?.addEventListener('submit', async event => {
  event.preventDefault();
  const file = imageInput.files?.[0];
  if (!file) return;
  const button = document.getElementById('analyzeButton');
  button.disabled = true; button.textContent = 'Uploading and analyzing…';
  uploadMessage.textContent = 'Your image is being processed. Please wait.';
  const formData = new FormData(); formData.append('image', file); formData.append('calibration_method','coin');
  try {
    const result = await apiRequest('/visits/analyze', { method:'POST', body:formData });
    renderAnalysis(result);
    uploadMessage.textContent = 'Analysis received.';
  } catch (error) {
    uploadMessage.textContent = `${error.message}. Confirm the upload endpoint with Member 2.`;
  } finally {
    button.disabled = false; button.innerHTML = 'Upload and analyze <i data-lucide="arrow-up-right"></i>'; window.lucide?.createIcons();
  }
});
function renderAnalysis(data) {
  const section = document.getElementById('results'); section.hidden = false;
  const images = [ ['Original image',data.original_image_url || data.original_image], ['Wound mask',data.mask_url || data.mask_path || data.mask], ['Overlay',data.overlay_url || data.overlay_path || data.overlay] ];
  document.getElementById('resultImages').innerHTML = images.map(([label,url]) => `<div class="result-image-card"><img src="${url || ''}" alt="${label}" onerror="this.style.opacity='.15'"><span>${label}</span></div>`).join('');
  const colors = data.color_distribution || {};
  const metrics = [ ['Wound area',formatArea(data.area_cm2)], ['Pixel area',data.pixel_area ?? '—'], ['Calibration',data.calibration_method || '—'], ['Calibration status',data.calibration_status || '—'], ['Red / pink',`${Number(colors.red_pink || 0).toFixed(1)}%`], ['Yellow',`${Number(colors.yellow || 0).toFixed(1)}%`], ['Dark',`${Number(colors.dark || 0).toFixed(1)}%`] ];
  document.getElementById('resultMetrics').innerHTML = metrics.map(([label,value]) => `<div class="metric-chip"><span>${label}</span><b>${value}</b></div>`).join('');
  section.scrollIntoView({behavior:'smooth',block:'start'});
}

if (window.Chart && document.getElementById('patientProgressChart')) {
  new Chart(document.getElementById('patientProgressChart'), {type:'line',data:{labels:['28 Nov','05 Dec','12 Dec'],datasets:[{label:'Estimated area (cm²)',data:[9.1,8.4,7.8],borderColor:'#9b5f45',backgroundColor:'#9b5f4520',fill:true,tension:.35,pointRadius:4}]},options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{display:false}},scales:{y:{beginAtZero:false,title:{display:true,text:'Area (cm²)'},grid:{color:'#eee9e1'}},x:{grid:{display:false}}}}});
}
