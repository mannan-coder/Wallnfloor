import os
import cv2

video_map = {
    'hero-poster.webp': 'assets/hero-video.mp4',
    'Hero-2-poster.webp': 'assets/Hero-2.mp4',
    'wf-wallpapers-poster.webp': 'assets/wf-wallpapers-video.mp4',
    'wf-wallpanels-poster.webp': 'assets/wf-wallpanels-video.mp4',
    'wf-blinds-poster.webp': 'assets/wf-blinds-video.mp4',
    'wf-ceiling-poster.webp': 'assets/wf-ceiling-video.mp4',
    'wf-moulding-poster.webp': 'assets/wf-moulding-video.mp4',
    'wf-flooring-poster.webp': 'assets/wf-flooring-video.mp4',
    'wf-curtains-poster.webp': 'assets/wf-curtains-video.mp4',
    'wf-turnkey-poster.webp': 'assets/wf-turnkey-video.mp4',
}

assets_dir = 'f:/Wallnfloor/project/assets'

for poster_name, video_rel in video_map.items():
    video_path = os.path.join('f:/Wallnfloor/project', video_rel)
    poster_path = os.path.join(assets_dir, poster_name)
    if os.path.exists(video_path):
        cap = cv2.VideoCapture(video_path)
        ret, frame = cap.read()
        if ret:
            # Resize frame to compressed WebP (max width 1280) for lightweight mobile loading
            h, w = frame.shape[:2]
            if w > 1280:
                new_h = int(h * (1280 / w))
                frame = cv2.resize(frame, (1280, new_h), interpolation=cv2.INTER_AREA)
            cv2.imwrite(poster_path, frame, [int(cv2.IMWRITE_WEBP_QUALITY), 82])
            print(f"Successfully extracted exact first frame: {poster_name} ({os.path.getsize(poster_path) // 1024} KB)")
        cap.release()
    else:
        print(f"Video file not found: {video_path}")
