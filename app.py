from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import requests
import os
import json
import time

class TwitterDownloader:
    def __init__(self, headless=False):
        chrome_options = Options()
        if headless:
            chrome_options.add_argument('--headless')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_argument('--window-size=1920,1080')
        chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36')
        chrome_options.add_experimental_option('excludeSwitches', ['enable-logging', 'enable-automation'])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        print("Starting browser...")
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        self.wait = WebDriverWait(self.driver, 20)
        self.base_folder = "twitter_downloads"
        os.makedirs(self.base_folder, exist_ok=True)
    
    def save_cookies(self, filename="twitter_cookies.json"):
        try:
            cookies = self.driver.get_cookies()
            with open(filename, 'w') as f:
                json.dump(cookies, f, indent=2)
            print(f"✅ Cookies saved: {filename}")
            return True
        except Exception as e:
            print(f"❌ Error saving cookies: {str(e)}")
            return False
    
    def load_cookies(self, filename="twitter_cookies.json"):
        try:
            if not os.path.exists(filename):
                print(f"⚠️  Cookie file not found: {filename}")
                return False
            
            self.driver.get("https://x.com")
            time.sleep(2)
            
            with open(filename, 'r') as f:
                cookies = json.load(f)
            
            for cookie in cookies:
                if 'sameSite' in cookie and cookie['sameSite'] not in ['Strict', 'Lax', 'None']:
                    cookie['sameSite'] = 'None'
                if 'expiry' in cookie:
                    cookie['expiry'] = int(cookie['expiry'])
                try:
                    self.driver.add_cookie(cookie)
                except:
                    pass
            
            self.driver.refresh()
            time.sleep(3)
            
            if "home" in self.driver.current_url.lower() or self.driver.current_url == "https://x.com/":
                print("✅ Login successful!")
                return True
            else:
                print("⚠️  Cookies may be expired")
                return False
                
        except Exception as e:
            print(f"❌ Error loading cookies: {str(e)}")
            return False
    
    def manual_login(self):
        try:
            self.driver.get("https://x.com/i/flow/login")
            print("\n✋ Please login in the browser...")
            input("⏸️  Press ENTER after login...")
            
            if "home" in self.driver.current_url.lower() or "for_you" in self.driver.current_url.lower():
                print("✅ Login successful!")
                return True
            else:
                print("❌ Login failed")
                return False
                
        except Exception as e:
            print(f"❌ Login error: {str(e)}")
            return False
    
    def download_media(self, url, folder, filename):
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Referer': 'https://x.com/'
            }
            
            response = requests.get(url, stream=True, headers=headers, timeout=30)
            response.raise_for_status()
            
            content_length = response.headers.get('content-length')
            if content_length and int(content_length) < 5000:
                return False
            
            filepath = os.path.join(folder, filename)
            with open(filepath, 'wb') as file:
                for chunk in response.iter_content(chunk_size=8192):
                    file.write(chunk)
            
            file_size = os.path.getsize(filepath)
            if file_size < 5000:
                os.remove(filepath)
                return False
            
            size_str = f"{file_size/(1024*1024):.1f}MB" if file_size > 1024*1024 else f"{file_size/1024:.0f}KB"
            print(f"✓ Downloaded: {filename} ({size_str})")
            return True
            
        except Exception as e:
            filepath = os.path.join(folder, filename)
            if os.path.exists(filepath):
                try:
                    os.remove(filepath)
                except:
                    pass
            return False
    
    def download_user_media(self, username, target_images=100):
        try:
            url = f"https://x.com/{username}/media"
            print(f"\n📂 Opening: {url}")
            self.driver.get(url)
            time.sleep(5)
            
            user_folder = os.path.join(self.base_folder, f"@{username}")
            images_folder = os.path.join(user_folder, "images")
            os.makedirs(images_folder, exist_ok=True)
            
            downloaded_urls = set()
            total_images = 0
            media_data = []
            scroll_num = 0
            no_new_images_count = 0
            
            print(f"\n⏬ Starting download...")
            print(f"🎯 Target: {target_images} images\n")
            
            while total_images < target_images:
                scroll_num += 1
                print(f"\n📜 Scroll #{scroll_num} (Progress: {total_images}/{target_images})")
                
                all_images = []
                all_images.extend(self.driver.find_elements(By.CSS_SELECTOR, 'img[src*="pbs.twimg.com/media"]'))
                all_images.extend(self.driver.find_elements(By.CSS_SELECTOR, 'article img[src*="twimg.com"]'))
                all_images.extend(self.driver.find_elements(By.XPATH, '//img[contains(@src, "pbs.twimg.com")]'))
                
                print(f"🔍 Found {len(all_images)} image elements")
                
                skipped_duplicate = 0
                skipped_profile = 0
                skipped_other = 0
                new_downloads = 0
                
                for img in all_images:
                    if total_images >= target_images:
                        print(f"🎯 Target {target_images} reached!")
                        break
                    
                    try:
                        img_url = img.get_attribute('src')
                        if not img_url or 'pbs.twimg.com/media' not in img_url:
                            skipped_other += 1
                            continue
                        
                        base_url = img_url.split('?')[0]
                        if base_url in downloaded_urls:
                            skipped_duplicate += 1
                            continue
                        
                        if 'profile' in base_url.lower() or 'emoji' in base_url.lower():
                            skipped_profile += 1
                            continue
                        
                        img_id = base_url.split('/')[-1]
                        quality_urls = [
                            (base_url + '?format=jpg&name=orig', 'jpg'),
                            (base_url + '?format=png&name=orig', 'png'),
                            (base_url + '?format=jpg&name=4096x4096', 'jpg'),
                            (base_url + '?format=jpg&name=large', 'jpg'),
                        ]
                        
                        for img_url_quality, ext in quality_urls:
                            filename = f"img_{img_id}.{ext}"
                            if self.download_media(img_url_quality, images_folder, filename):
                                downloaded_urls.add(base_url)
                                total_images += 1
                                new_downloads += 1
                                media_data.append({
                                    'type': 'image',
                                    'filename': filename,
                                    'url': img_url_quality,
                                    'scroll': scroll_num
                                })
                                break
                        else:
                            skipped_other += 1
                    except:
                        skipped_other += 1
                
                print(f"   ✅ New: {new_downloads}")
                print(f"   ⏭️  Duplicates: {skipped_duplicate}")
                print(f"   🚫 Skipped: {skipped_profile + skipped_other}")
                
                if new_downloads == 0:
                    no_new_images_count += 1
                    print(f"   ⚠️  No new images ({no_new_images_count}/3)")
                    if no_new_images_count >= 3:
                        print(f"\n⛔ Stopped: No new images")
                        break
                else:
                    no_new_images_count = 0
                
                print(f"📊 Total: {total_images}/{target_images} images")
                
                if total_images >= target_images:
                    break
                
                last_height = self.driver.execute_script("return document.body.scrollHeight")
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(3)
                
                new_height = self.driver.execute_script("return document.body.scrollHeight")
                if new_height == last_height:
                    print(f"   ⚠️  End of page")
                    time.sleep(2)
                    if self.driver.execute_script("return document.body.scrollHeight") == new_height:
                        print(f"\n⛔ Stopped: No more content")
                        break
            
            with open(os.path.join(user_folder, "metadata.json"), 'w') as f:
                json.dump(media_data, f, indent=2)
            
            print(f"\n{'='*60}")
            print(f"✅ Complete!")
            print(f"🖼️  Images: {total_images}")
            print(f"📁 Folder: {user_folder}")
            print(f"{'='*60}")
            
        except Exception as e:
            print(f"❌ Error: {str(e)}")
        finally:
            print("\n🔒 Closing browser...")
            self.driver.quit()

def main():
    print("="*60)
    print("X.com (Twitter) Media Downloader")
    print("="*60)
    
    downloader = TwitterDownloader(headless=False)
    print("✅ Browser ready\n")
    
    print("🍪 Loading cookies...")
    if not downloader.load_cookies("twitter_cookies.json"):
        print("\n⚠️  Cookies failed/expired")
        if not downloader.manual_login():
            print("\n❌ Login failed")
            downloader.driver.quit()
            return
        downloader.save_cookies("twitter_cookies.json")
    
    print("\n" + "="*60)
    target_username = input("Username (without @): ").strip()
    if not target_username:
        print("❌ Username required!")
        downloader.driver.quit()
        return
    
    try:
        target_images = input("How many images? (default: 100): ").strip()
        target_images = int(target_images) if target_images else 100
    except:
        target_images = 100
    
    print(f"\n🚀 Starting download for @{target_username}...")
    downloader.download_user_media(target_username, target_images)
    print("\n✅ Done!")

if __name__ == "__main__":
    main()
