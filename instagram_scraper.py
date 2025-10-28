import asyncio
from playwright.async_api import async_playwright
import random
import json
import os
from pathlib import Path

class InstagramScraper:
    def __init__(self, profile_dir="./browser_profile"):
        self.browser = None
        self.context = None
        self.page = None
        self.profile_dir = profile_dir
        self.logged_in = False
    
    async def init_browser(self, headless=False):
        """Initialize browser with maximum stealth and persistence"""
        playwright = await async_playwright().start()
        
        # Create profile directory if doesn't exist
        Path(self.profile_dir).mkdir(exist_ok=True)
        
        print("🌐 Launching browser with persistent profile...")
        
        # Launch with persistent context (saves cookies, cache, etc.)
        self.context = await playwright.chromium.launch_persistent_context(
            self.profile_dir,
            headless=headless,
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
            locale='en-US',
            timezone_id='America/New_York',
            permissions=['geolocation'],
            geolocation={'latitude': 40.7128, 'longitude': -74.0060},  # New York
            args=[
                '--disable-blink-features=AutomationControlled',
                '--disable-dev-shm-usage',
                '--no-sandbox',
                '--disable-setuid-sandbox',
                '--disable-web-security',
                '--disable-features=IsolateOrigins,site-per-process',
            ],
            ignore_https_errors=True,
        )
        
        # Maximum stealth injection
        await self.context.add_init_script("""
            // Remove webdriver property
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            });
            
            // Mock plugins
            Object.defineProperty(navigator, 'plugins', {
                get: () => [1, 2, 3, 4, 5]
            });
            
            // Mock languages
            Object.defineProperty(navigator, 'languages', {
                get: () => ['en-US', 'en']
            });
            
            // Mock chrome
            window.chrome = {
                runtime: {}
            };
            
            // Mock permissions
            const originalQuery = window.navigator.permissions.query;
            window.navigator.permissions.query = (parameters) => (
                parameters.name === 'notifications' ?
                    Promise.resolve({ state: Notification.permission }) :
                    originalQuery(parameters)
            );
        """)
        
        self.page = self.context.pages[0] if self.context.pages else await self.context.new_page()
    
    async def human_delay(self, min_seconds=3, max_seconds=7):
        """Longer, more realistic delays"""
        delay = random.uniform(min_seconds, max_seconds)
        await asyncio.sleep(delay)
    
    async def micro_delay(self):
        """Very short delay between small actions"""
        await asyncio.sleep(random.uniform(0.1, 0.3))
    
    async def type_like_human(self, selector, text):
        """Type text with human-like delays between characters"""
        element = self.page.locator(selector)
        await element.click()
        await self.human_delay(0.5, 1)
        
        for char in text:
            await element.press_sequentially(char, delay=random.uniform(100, 300))
        
        await self.human_delay(0.5, 1.5)
    
    async def smooth_scroll(self, distance=500):
        """Scroll smoothly with variable speed"""
        steps = random.randint(15, 25)
        step_size = distance // steps
        
        for i in range(steps):
            # Variable scroll speed (faster in middle, slower at ends)
            if i < 5 or i > steps - 5:
                delay = random.uniform(0.08, 0.15)
            else:
                delay = random.uniform(0.03, 0.08)
            
            await self.page.evaluate(f'window.scrollBy(0, {step_size})')
            await asyncio.sleep(delay)
    
    async def random_mouse_movement(self):
        """Move mouse naturally across the page"""
        if random.random() < 0.5:
            # Start position
            x = random.randint(200, 1700)
            y = random.randint(200, 800)
            
            # Move in small steps to target
            steps = random.randint(10, 20)
            for _ in range(steps):
                x += random.randint(-50, 50)
                y += random.randint(-50, 50)
                x = max(100, min(x, 1800))
                y = max(100, min(y, 900))
                await self.page.mouse.move(x, y)
                await asyncio.sleep(random.uniform(0.01, 0.03))
    
    async def hover_random_element(self):
        """Hover over random visible elements"""
        if random.random() < 0.3:
            try:
                links = await self.page.locator('a, button, img').all()
                if links and len(links) > 0:
                    element = random.choice(links)
                    box = await element.bounding_box()
                    if box:
                        x = box['x'] + box['width'] / 2
                        y = box['y'] + box['height'] / 2
                        await self.page.mouse.move(x, y)
                        await self.human_delay(0.3, 0.8)
            except:
                pass
    
    async def dismiss_popups(self):
        """Handle all Instagram popups"""
        await self.human_delay(1, 2)
        
        # Cookie consent
        try:
            cookie_btn = self.page.locator('button:has-text("Allow all cookies"), button:has-text("Accept"), button:has-text("Allow essential and optional cookies")')
            if await cookie_btn.count() > 0:
                await cookie_btn.first.click()
                await self.human_delay(1, 2)
        except:
            pass
        
        # Notification popup
        try:
            not_now_btn = self.page.locator('button:has-text("Not now"), button:has-text("Not Now")')
            if await not_now_btn.count() > 0:
                await not_now_btn.first.click()
                await self.human_delay(1, 2)
        except:
            pass
        
        # Close button
        try:
            close_btn = self.page.locator('button[aria-label="Close"]')
            if await close_btn.count() > 0:
                await close_btn.first.click()
                await self.human_delay(1, 2)
        except:
            pass
    
    async def login(self, username, password):
        """Login to Instagram like a human"""
        print("\n🔐 Logging into Instagram...")
        
        # Go to homepage first (natural behavior)
        print("   → Visiting homepage...")
        await self.page.goto('https://www.instagram.com/', wait_until='networkidle')
        await self.human_delay(3, 5)
        
        await self.dismiss_popups()
        
        # Check if already logged in
        content = await self.page.content()
        if username.lower() in content.lower() or 'Log out' in content:
            print("   ✓ Already logged in!")
            self.logged_in = True
            return True
        
        # Click login link/button
        print("   → Clicking login...")
        try:
            login_link = self.page.locator('a[href="/accounts/login/"], button:has-text("Log in"), a:has-text("Log in")')
            if await login_link.count() > 0:
                await login_link.first.click()
                await self.human_delay(2, 4)
        except:
            pass
        
        # Type username
        print(f"   → Typing username...")
        await self.type_like_human('input[name="username"]', username)
        await self.random_mouse_movement()
        
        # Type password
        print(f"   → Typing password...")
        await self.type_like_human('input[name="password"]', password)
        await self.random_mouse_movement()
        await self.human_delay(1, 2)
        
        # Click login button
        print("   → Clicking login button...")
        login_btn = self.page.locator('button[type="submit"]')
        await login_btn.first.click()
        
        # Wait for login to complete
        print("   → Waiting for login...")
        await self.human_delay(5, 8)
        
        # Handle "Save Your Login Info?" popup
        try:
            save_info_btn = self.page.locator('button:has-text("Not now"), button:has-text("Not Now")')
            if await save_info_btn.count() > 0:
                await save_info_btn.first.click()
                await self.human_delay(1, 2)
        except:
            pass
        
        # Check if login successful
        content = await self.page.content()
        if 'Sorry, your password was incorrect' in content or 'incorrect' in content.lower():
            print("   ❌ Login failed - incorrect credentials")
            return False
        
        self.logged_in = True
        print("   ✓ Login successful!")
        return True
    
    async def navigate_to_profile(self, username):
        """Navigate to profile naturally (search or direct)"""
        print(f"\n🎯 Navigating to @{username}...")
        
        # Natural navigation: use search
        if random.random() < 0.7:  # 70% of time use search
            print("   → Using search...")
            
            # Click search icon
            try:
                search_icon = self.page.locator('a[href="#"], span:has-text("Search")')
                if await search_icon.count() > 0:
                    await search_icon.first.click()
                    await self.human_delay(1, 2)
                    
                    # Type in search box
                    search_input = self.page.locator('input[placeholder*="Search"], input[aria-label*="Search"]')
                    await self.type_like_human('input[placeholder*="Search"], input[aria-label*="Search"]', username)
                    await self.human_delay(2, 4)
                    
                    # Click on the profile result
                    profile_result = self.page.locator(f'a[href="/{username}/"]').first
                    await profile_result.click()
                    await self.human_delay(3, 5)
            except:
                # Fallback to direct navigation
                await self.page.goto(f'https://www.instagram.com/{username}/', wait_until='networkidle')
                await self.human_delay(3, 5)
        else:
            # Direct navigation
            print("   → Direct navigation...")
            await self.page.goto(f'https://www.instagram.com/{username}/', wait_until='networkidle')
            await self.human_delay(3, 5)
        
        await self.dismiss_popups()
    
    async def get_post_urls(self, username, max_posts=None):
        """
        Scrape post URLs from an Instagram profile with maximum human-like behavior
        """
        # Navigate naturally
        await self.navigate_to_profile(username)
        
        # Check if profile exists
        content = await self.page.content()
        if "Sorry, this page isn't available" in content or "couldn't find" in content.lower():
            print(f"   ❌ Profile not found or is private")
            return []
        
        print("   ✓ Profile loaded")
        print("\n📜 Scrolling and collecting posts...")
        
        # Pause to "read" the profile (human behavior)
        await self.human_delay(3, 6)
        await self.random_mouse_movement()
        
        post_urls = set()
        last_count = 0
        no_new_posts_count = 0
        scroll_count = 0
        max_scrolls = 150 if max_posts is None else (max_posts // 12) + 15
        
        while scroll_count < max_scrolls:
            # Collect posts
            links = await self.page.locator('a[href*="/p/"]').all()
            
            for link in links:
                try:
                    href = await link.get_attribute('href')
                    if href and '/p/' in href:
                        if not href.startswith('http'):
                            href = f"https://www.instagram.com{href}"
                        post_urls.add(href)
                        
                        if max_posts and len(post_urls) >= max_posts:
                            print(f"\n✓ Reached target of {max_posts} posts")
                            return sorted(list(post_urls))
                except:
                    continue
            
            print(f"\r   📊 Posts collected: {len(post_urls)}", end='', flush=True)
            
            # Check for new posts
            if len(post_urls) == last_count:
                no_new_posts_count += 1
                if no_new_posts_count >= 5:
                    print("\n   ✓ No more posts available")
                    break
            else:
                no_new_posts_count = 0
            
            last_count = len(post_urls)
            
            # Human-like scrolling behavior
            await self.smooth_scroll(random.randint(400, 800))
            
            # Occasionally hover over posts (looking at them)
            await self.hover_random_element()
            
            # Random mouse movements
            await self.random_mouse_movement()
            
            # Longer delays between scrolls (humans read content)
            await self.human_delay(4, 8)
            
            # Sometimes scroll up (changed mind, or looking back)
            if random.random() < 0.2:
                await self.page.evaluate(f'window.scrollBy(0, -{random.randint(200, 500)})')
                await self.human_delay(2, 4)
            
            # Occasionally pause for longer (distracted)
            if random.random() < 0.1:
                await self.human_delay(8, 15)
            
            scroll_count += 1
        
        print(f"\n\n✅ Total posts collected: {len(post_urls)}")
        return sorted(list(post_urls))
    
    async def close(self):
        """Close browser"""
        if self.context:
            await self.context.close()


async def main():
    print("=" * 75)
    print(" " * 22 + "Instagram Post Scraper")
    print(" " * 18 + "(Human-Like Behavior Mode)")
    print("=" * 75)
    
    # Get credentials
    print("\n🔑 Login Configuration")
    print("   Note: Login provides better access and looks more natural")
    use_login = input("   Login to Instagram? (y/n, default=y): ").strip().lower()
    
    if use_login != 'n':
        login_username = input("   Instagram username: ").strip()
        login_password = input("   Instagram password: ").strip()
    else:
        login_username = None
        login_password = None
    
    # Get target profile
    print("\n🎯 Target Profile")
    target_username = input("   Username to scrape: ").strip()
    
    # Get scraping limits
    print("\n⚙️  Scraping Options")
    max_posts_input = input("   Max posts to collect (Enter for all): ").strip()
    max_posts = int(max_posts_input) if max_posts_input else None
    
    headless_input = input("   Run headless? (y/n, default=n): ").strip().lower()
    headless = headless_input == 'y'
    
    print("\n" + "=" * 75)
    
    scraper = InstagramScraper()
    
    try:
        await scraper.init_browser(headless=headless)
        
        # Login if credentials provided
        if login_username and login_password:
            success = await scraper.login(login_username, login_password)
            if not success:
                print("\n❌ Cannot proceed without login")
                return
        
        # Scrape posts
        post_urls = await scraper.get_post_urls(target_username, max_posts)
        
        if post_urls:
            print("\n" + "=" * 75)
            print(f"✅ Successfully scraped {len(post_urls)} posts from @{target_username}")
            print("=" * 75 + "\n")
            
            # Display URLs
            for i, url in enumerate(post_urls, 1):
                print(f"   {i:3d}. {url}")
            
            # Save files
            txt_file = f"{target_username}_posts.txt"
            json_file = f"{target_username}_posts.json"
            
            with open(txt_file, 'w') as f:
                f.write('\n'.join(post_urls))
            
            data = {
                'username': target_username,
                'total_posts': len(post_urls),
                'scraped_with_login': scraper.logged_in,
                'posts': post_urls
            }
            with open(json_file, 'w') as f:
                json.dump(data, f, indent=2)
            
            print(f"\n💾 Saved to:")
            print(f"   • {txt_file}")
            print(f"   • {json_file}")
        else:
            print("\n❌ No posts found")
    
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        print("\n🔒 Closing browser...")
        await scraper.close()
        print("✨ Done!\n")


if __name__ == "__main__":
    asyncio.run(main())