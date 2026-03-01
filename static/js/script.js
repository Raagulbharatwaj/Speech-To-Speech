document.getElementById('uploadForm').addEventListener('submit', async (e) => {
    e.preventDefault();

    const fileInput = document.getElementById('audioFile');
    const sourceLang = document.getElementById('sourceLang').value;
    const targetLang = document.getElementById('targetLang').value;
    const submitBtn = document.getElementById('submitBtn');
    const statusSection = document.getElementById('statusSection');
    const statusText = document.getElementById('statusText');
    const progressBarFill = document.getElementById('progressBarFill');
    const errorText = document.getElementById('errorText');
    const resultSection = document.getElementById('resultSection');
    const audioPlayer = document.getElementById('audioPlayer');
    const downloadLink = document.getElementById('downloadLink');

    if (!fileInput.files[0]) return;

    const formData = new FormData();
    formData.append('file', fileInput.files[0]);
    formData.append('source_lang', sourceLang);
    formData.append('target_lang', targetLang);

    // Reset UI
    submitBtn.disabled = true;
    statusSection.classList.remove('hidden');
    resultSection.classList.add('hidden');
    errorText.textContent = '';
    statusText.textContent = 'Uploading...';
    progressBarFill.style.width = '0%';

    try {
        const response = await fetch('/convert', {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Upload failed');
        }

        const { task_id } = await response.json();
        pollStatus(task_id);

    } catch (err) {
        showError(err.message);
    }
});

async function pollStatus(taskId) {
    const statusText = document.getElementById('statusText');
    const progressBarFill = document.getElementById('progressBarFill');
    const submitBtn = document.getElementById('submitBtn');

    const interval = setInterval(async () => {
        try {
            const response = await fetch(`/status/${taskId}`);
            const data = await response.json();

            statusText.textContent = data.status.charAt(0).toUpperCase() + data.status.slice(1);
            progressBarFill.style.width = `${data.progress}%`;

            if (data.status === 'completed') {
                clearInterval(interval);
                showResult(taskId);
                submitBtn.disabled = false;
            } else if (data.status === 'failed') {
                clearInterval(interval);
                showError(data.error || 'Processing failed');
                submitBtn.disabled = false;
            }
        } catch (err) {
            clearInterval(interval);
            showError('Error checking status');
            submitBtn.disabled = false;
        }
    }, 1000);
}

function showResult(taskId) {
    const resultSection = document.getElementById('resultSection');
    const audioPlayer = document.getElementById('audioPlayer');
    const downloadLink = document.getElementById('downloadLink');

    const downloadUrl = `/download/${taskId}`;
    audioPlayer.src = downloadUrl;
    downloadLink.href = downloadUrl;
    resultSection.classList.remove('hidden');
}

function showError(message) {
    const errorText = document.getElementById('errorText');
    const statusText = document.getElementById('statusText');
    errorText.textContent = message;
    statusText.textContent = 'Error';
}
