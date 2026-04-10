let videos = [];

async function loadVideos() {
    try {
        const res = await fetch('/api/videos');
        if (!res.ok) throw new Error('Server error');
        videos = await res.json();
        renderVideoGrid();
    } catch(err) {
        console.error(err);
        const grid = document.getElementById('video-grid');
        if (grid) {
            grid.innerHTML = '<div class="empty-state">Unable to load videos. Make sure the server is running.</div>';
        }
    }
}

function renderVideoGrid() {
    const grid = document.getElementById('video-grid');
    if (!grid) return;
    
    if (videos.length === 0) {
        grid.innerHTML = '<div class="empty-state">No videos yet. Be the first to upload!</div>';
        return;
    }
    
    grid.innerHTML = '';
    videos.forEach(video => {
        const card = document.createElement('div');
        card.className = 'video-card';
        card.onclick = () => window.location.href = `watch.html?id=${video.id}`;
        card.innerHTML = `
            <div class="video-thumb">🎬</div>
            <div class="video-info">
                <div class="video-title">${escapeHtml(video.title)}</div>
                <div class="video-meta">👁️ ${video.views || 0} views</div>
            </div>
        `;
        grid.appendChild(card);
    });
}

function escapeHtml(str) {
    const div = document.createElement('div');
    div.textContent = str;
    return div.innerHTML;
}

async function initWatchPage() {
    const params = new URLSearchParams(window.location.search);
    const id = params.get('id');
    if (!id) {
        document.getElementById('video-title-display').innerText = 'Invalid video ID';
        return;
    }
    
    try {
        await fetch(`/api/watch/${id}`, { method: 'POST' });
        
        const res = await fetch('/api/videos');
        const allVideos = await res.json();
        const video = allVideos.find(v => v.id == id);
        
        if (video) {
            document.getElementById('video-title-display').innerText = video.title;
            const player = document.getElementById('player');
            player.src = `/videos/${video.filename}`;
            player.load();
        } else {
            document.getElementById('video-title-display').innerText = 'Video not found';
        }
    } catch(err) {
        console.error(err);
        document.getElementById('video-title-display').innerText = 'Error loading video';
    }
}

if (window.location.pathname.includes('watch.html')) {
    initWatchPage();
} else {
    loadVideos();
}
