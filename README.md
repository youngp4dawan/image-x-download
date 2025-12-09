# X.com (Twitter) Media Downloader

Download images from any Twitter/X.com account in highest quality.

## Features
✅ Download images in highest resolution (orig quality)  
✅ Cookie-based authentication (no login required after first time)  
✅ Real-time download during scroll  
✅ Duplicate detection  
✅ Target-based download (specify how many images)

## Requirements
- Python 3.8+
- Chrome browser

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. Run the program:
```bash
python app.py
```

2. **First time only**: Login to X.com in the browser that opens, then press ENTER

3. Enter the username (without @):
```
Username (without @): elonmusk
```

4. Enter how many images to download:
```
How many images? (default: 100): 50
```

5. Wait for download to complete!

## Output

Images will be saved in:
```
twitter_downloads/
  └── @username/
      ├── images/
      │   ├── img_xxxxx.jpg
      │   └── img_xxxxx.png
      └── metadata.json
```

## How to Get Cookies Manually (Optional)

If you want to prepare cookies before running:

1. **Login to X.com** in Chrome browser
2. Press **F12** to open Developer Tools
3. Go to **Application** tab (or **Storage** tab)
4. In the left sidebar, expand **Cookies** → click `https://x.com`
5. Find and copy these 3 cookies:
   - `auth_token`
   - `ct0`
   - `kdt`
6. Create `twitter_cookies.json` with this format:
```json
[
  {
    "name": "auth_token",
    "value": "your_auth_token_value_here",
    "domain": ".x.com",
    "path": "/",
    "secure": true,
    "httpOnly": true
  },
  {
    "name": "ct0",
    "value": "your_ct0_value_here",
    "domain": ".x.com",
    "path": "/",
    "secure": true,
    "httpOnly": false
  },
  {
    "name": "kdt",
    "value": "your_kdt_value_here",
    "domain": ".x.com",
    "path": "/",
    "secure": true,
    "httpOnly": true
  }
]
```

## Notes
- First run will ask you to login (or use cookies above)
- Cookies are saved automatically for future use
- Downloads highest quality available (orig → 4096x4096 → large)
- Automatically skips profile pictures and duplicates
