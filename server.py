#!/usr/bin/env python3
import os
import json
import base64
from http.server import HTTPServer, BaseHTTPRequestHandler
from datetime import datetime
from urllib.parse import urlparse

VIDEOS_DIR = "videos"
DATA_FILE = "videos.json"

if not os.path.exists(VIDEOS_DIR):
    os.makedirs(VIDEOS_DIR)

if not os.path.exists(DATA_FILE):
    with open(DATA_FILE, "w") as f:
        json.dump([], f)

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        
        if path == "/api/videos":
            with open(DATA_FILE, "r") as f:
                videos = json.load(f)
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(json.dumps(videos).encode())
            return
        
        if path.startswith("/videos/"):
            filename = path.split("/")[-1]
            filepath = os.path.join(VIDEOS_DIR, filename)
            if os.path.exists(filepath):
                self.send_response(200)
                self.send_header("Content-Type", "video/mp4")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                with open(filepath, "rb") as f:
                    self.wfile.write(f.read())
            else:
                self.send_response(404)
                self.end_headers()
            return
        
        files = {
            "/": "index.html",
            "/index.html": "index.html",
            "/upload.html": "upload.html",
            "/watch.html": "watch.html",
            "/style.css": "style.css",
            "/script.js": "script.js",
            "/upload.js": "upload.js"
        }
        
        if path in files:
            self.serve_file(files[path])
        else:
            self.send_response(404)
            self.end_headers()
    
    def serve_file(self, filename):
        try:
            with open(filename, "rb") as f:
                content = f.read()
            
            if filename.endswith(".css"):
                content_type = "text/css"
            elif filename.endswith(".js"):
                content_type = "application/javascript"
            else:
                content_type = "text/html"
            
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.end_headers()
            self.wfile.write(content)
        except FileNotFoundError:
            self.send_response(404)
            self.end_headers()
    
    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path
        
        if path == "/api/upload":
            try:
                content_length = int(self.headers["Content-Length"])
                body = self.rfile.read(content_length)
                data = json.loads(body.decode())
                
                title = data.get("title")
                data_url = data.get("dataUrl")
                
                if not title or not data_url:
                    raise ValueError("Missing title or dataUrl")
                
                header, encoded = data_url.split(",", 1)
                ext = "mp4" if "video/mp4" in header else "webm"
                
                video_data = base64.b64decode(encoded)
                filename = f"{int(datetime.now().timestamp() * 1000)}.{ext}"
                filepath = os.path.join(VIDEOS_DIR, filename)
                
                with open(filepath, "wb") as f:
                    f.write(video_data)
                
                with open(DATA_FILE, "r") as f:
                    videos = json.load(f)
                
                video_id = max([v["id"] for v in videos], default=0) + 1
                
                new_video = {
                    "id": video_id,
                    "title": title,
                    "filename": filename,
                    "views": 0,
                    "uploadedAt": datetime.now().isoformat()
                }
                videos.append(new_video)
                
                with open(DATA_FILE, "w") as f:
                    json.dump(videos, f, indent=2)
                
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"success": True, "id": video_id}).encode())
                
            except Exception as e:
                self.send_response(400)
                self.end_headers()
                self.wfile.write(json.dumps({"error": str(e)}).encode())
            return
        
        if path.startswith("/api/watch/"):
            try:
                video_id = int(path.split("/")[-1])
                with open(DATA_FILE, "r") as f:
                    videos = json.load(f)
                
                for video in videos:
                    if video["id"] == video_id:
                        video["views"] += 1
                        break
                
                with open(DATA_FILE, "w") as f:
                    json.dump(videos, f, indent=2)
                
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b'{"success": true}')
            except:
                self.send_response(400)
                self.end_headers()
            return
        
        self.send_response(404)
        self.end_headers()

if __name__ == "__main__":
    PORT = int(os.environ.get("PORT", 3000))
    print(f"Server running on http://0.0.0.0:{PORT}")
    HTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
