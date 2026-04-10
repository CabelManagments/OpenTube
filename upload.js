const form = document.getElementById('upload-form');
const titleInput = document.getElementById('video-title');
const fileInput = document.getElementById('video-file');
const statusDiv = document.getElementById('upload-status');

if (form) {
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const title = titleInput.value.trim();
        const file = fileInput.files[0];
        
        if (!title) {
            showStatus('Please enter a title', 'red');
            return;
        }
        
        if (!file) {
            showStatus('Please select a video file', 'red');
            return;
        }
        
        if (file.size > 100 * 1024 * 1024) {
            showStatus('Video is too large (max 100 MB)', 'red');
            return;
        }
        
        showStatus('Processing video...', 'orange');
        
        try {
            const dataUrl = await readFileAsDataURL(file);
            
            showStatus('Uploading to server...', 'orange');
            
            const response = await fetch('/api/upload', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    title: title,
                    dataUrl: dataUrl
                })
            });
            
            const result = await response.json();
            
            if (result.success) {
                showStatus('Video uploaded successfully! <a href="index.html">Go to homepage</a>', 'green');
                titleInput.value = '';
                fileInput.value = '';
            } else {
                throw new Error(result.error || 'Unknown error');
            }
        } catch(err) {
            console.error('Upload error:', err);
            showStatus(`Upload failed: ${err.message}`, 'red');
        }
    });
}

function readFileAsDataURL(file) {
    return new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = () => resolve(reader.result);
        reader.onerror = () => reject(new Error('Failed to read file'));
        reader.readAsDataURL(file);
    });
}

function showStatus(message, color) {
    statusDiv.innerHTML = message;
    statusDiv.style.color = color;
}
