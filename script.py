from flask import Flask, request, send_file, jsonify
import instaloader
import os
import tempfile
from flask_cors import CORS
app = Flask(__name__)
CORS(app)
@app.route('/download_reel', methods=['POST'])
def download_reel():
    data = request.json
    reel_url = data.get('url')
    if not reel_url:
        return jsonify({'error': 'No URL provided'}), 400

    # Create temporary directory for download
    temp_dir = tempfile.mkdtemp()
    L = instaloader.Instaloader(download_videos=True, download_comments=False, save_metadata=False, download_pictures=False)

    try:
        # Extract shortcode from URL
        shortcode = reel_url.rstrip('/').split('/')[-1]
        # Download reel by shortcode only video
        L.download_post(instaloader.Post.from_shortcode(L.context, shortcode), temp_dir)
    except Exception as e:
        return jsonify({'error': f'Failed to download reel: {str(e)}'}), 500

    # Find the downloaded mp4 file in temp_dir
    mp4_file = None
    for root, dirs, files in os.walk(temp_dir):
        for file in files:
            if file.endswith('.mp4'):
                mp4_file = os.path.join(root, file)
                break

    if not mp4_file:
        return jsonify({'error': 'Video file not found after download'}), 500

    # Send the mp4 file to client with attachment to trigger download dialog
    return send_file(mp4_file, as_attachment=True, download_name=f"{shortcode}.mp4")

if __name__ == "__main__":
    app.run(debug=True)
