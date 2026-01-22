import os
import time
import datetime
import json
import re
from playwright.sync_api import sync_playwright
import google.generativeai as genai

# ================= إعدادات المستخدم =================
GOOGLE_API_KEY = "GOOGLE_API_KEY" #  I Deleted My key

CURRENT_DIR = os.getcwd()
USER_DATA_DIR = os.path.join(CURRENT_DIR, 'chrome_data')

genai.configure(api_key=GOOGLE_API_KEY)
latest_audio_path = None
processed_files = set()

# === القائمة ===
KEY_MAPPING = {
    "Noteworthy": "Noteworthy",
    "Gender": "Gender",
    "Age": "Age",
    "Accent": "Accent",
    "Pitch": "Pitch",
    "Projection": "Projection",
    "Texture": "Texture",
    "Pace": "Pace",
    "Persona": "Persona",
    "Style": "Style",
    "Emotion": "Emotion",
    "Tone": "Tone",
    "Intent": "Intent",
    "Acoustic Quality": "Acoustic Quality"
}

def clean_json_text(text):
    text = re.sub(r'```json\s*', '', text)
    text = re.sub(r'```', '', text)
    start = text.find('{')
    end = text.rfind('}') + 1
    if start != -1 and end != -1:
        return text[start:end]
    return text

def analyze_audio_with_gemini(audio_file_path):
    print(f"🤖 (Gemini) جاري تحليل الملف...")
    model = genai.GenerativeModel('gemini-flash-latest')
    
    max_retries = 3
    for attempt in range(max_retries):
        try:
            myfile = genai.upload_file(audio_file_path)
            time.sleep(2)
            
            prompt = """
            أنت خبير مصري في تحليل الأصوات. استمع للملف واستخرج البيانات JSON.
            
            Strict Rules:
            1. Values MUST be in Egyptian Arabic ONLY (عامية مصرية).
            2. Forbidden: DO NOT use English characters in values.
            3. Gender: "ذكر" or "أنثى".
            4. Age: "العشرينات" or "الثلاثينات" or "الأربعينات".
            5. Accent: "عامية مصرية".
            6. Noteworthy: اكتب الملاحظات بالعامية.
            
            Keys:
            Gender, Age, Accent, Pitch, Projection, Texture, Pace, Persona, Style, Emotion, Tone, Intent, Acoustic Quality, Noteworthy.
            """
            response = model.generate_content([prompt, myfile])
            json_str = clean_json_text(response.text)
            return json.loads(json_str)
            
        except Exception as e:
            print(f"⚠️ خطأ في المحاولة {attempt + 1}: {e}")
            if attempt < max_retries - 1:
                time.sleep(5)
            else:
                return None

def countdown_timer(seconds):
    print(f"☕ تم الملء. انتظار {seconds} ثانية (5 دقائق)...")
    for remaining in range(seconds, 0, -1):
        print(f"\r⏳ {remaining}s...", end="")
        time.sleep(1)
    print("\n✅ انتهى الوقت! جاري التسليم.")

def run_bot():
    global latest_audio_path
    
    print("🧹 تنظيف المتصفحات...")
    try: os.system("taskkill /f /im chrome.exe >nul 2>&1")
    except: pass
    time.sleep(2)

    with sync_playwright() as p:
        print("🚀 تشغيل المتصفح...")
        try:
            context = p.chromium.launch_persistent_context(
                user_data_dir=USER_DATA_DIR,
                headless=False,
                channel="chrome",
                accept_downloads=True,
                args=["--disable-http-cache", "--disable-blink-features=AutomationControlled"]
            )
        except Exception as e:
            print(f"❌ خطأ: {e}")
            return

        page = context.pages[0]

        # === 1. دالة تشغيل الصوت (Deep Search) ===
        def force_play_audio_deep(page):
            return page.evaluate("""
                () => {
                    function getAllElements(root) {
                        let elements = [];
                        const walker = document.createTreeWalker(root, NodeFilter.SHOW_ELEMENT, null, false);
                        while(walker.nextNode()) {
                            elements.push(walker.currentNode);
                            if (walker.currentNode.shadowRoot) {
                                elements = elements.concat(getAllElements(walker.currentNode.shadowRoot));
                            }
                        }
                        return elements;
                    }

                    const allEls = getAllElements(document.body);
                    
                    for (let el of allEls) {
                        if (el.tagName === 'MD-ICON-BUTTON' || el.tagName === 'BUTTON') {
                            const dataLabel = (el.getAttribute('data-aria-label') || "").toLowerCase();
                            const ariaLabel = (el.getAttribute('aria-label') || "").toLowerCase();
                            const title = (el.getAttribute('title') || "").toLowerCase();
                            const text = (el.textContent || "").toLowerCase();

                            const isPlay = 
                                dataLabel === 'play' || 
                                ariaLabel === 'play' || 
                                title === 'play' ||
                                text.includes('play_arrow') ||
                                (ariaLabel.includes('play') && !ariaLabel.includes('pause'));

                            if (isPlay) {
                                if (!dataLabel.includes('pause') && !ariaLabel.includes('pause')) {
                                    el.scrollIntoView();
                                    el.click();
                                    el.dispatchEvent(new MouseEvent('click', {bubbles: true, cancelable: true, view: window}));
                                    return true;
                                }
                            }
                        }
                    }
                    return false;
                }
            """)

        # === 2. دالة الكتابة ===
        def fill_next_box(page, text_to_find, value_to_write):
            return page.evaluate("""
                ({ text, value }) => {
                    function getAllElements(root) {
                        let elements = [];
                        const walker = document.createTreeWalker(root, NodeFilter.SHOW_ELEMENT, null, false);
                        while(walker.nextNode()) {
                            elements.push(walker.currentNode);
                            if (walker.currentNode.shadowRoot) {
                                elements = elements.concat(getAllElements(walker.currentNode.shadowRoot));
                            }
                        }
                        return elements;
                    }
                    const allEls = getAllElements(document.body);
                    let targetFound = false;
                    for (let el of allEls) {
                        if (!targetFound && el.textContent && el.textContent.trim() === text && el.children.length === 0) {
                            if (el.offsetParent !== null) { targetFound = true; continue; }
                        }
                        if (targetFound) {
                            if (el.tagName === 'TEXTAREA' || (el.tagName === 'INPUT' && el.type === 'text')) {
                                if (el.offsetParent === null) continue;
                                el.focus(); el.click(); el.value = value;
                                el.dispatchEvent(new Event('input', { bubbles: true, composed: true }));
                                el.dispatchEvent(new Event('change', { bubbles: true, composed: true }));
                                el.dispatchEvent(new KeyboardEvent('keydown', { key: 'Space', bubbles: true }));
                                el.dispatchEvent(new Event('blur', { bubbles: true, composed: true }));
                                return true;
                            }
                        }
                    }
                    return false;
                }
            """, {"text": text_to_find, "value": str(value_to_write)})

        # === 3. دالة التسليم ===
        def force_click_submit(page):
            return page.evaluate("""
                () => {
                    function getAllElements(root) {
                        let elements = [];
                        const walker = document.createTreeWalker(root, NodeFilter.SHOW_ELEMENT, null, false);
                        while(walker.nextNode()) {
                            elements.push(walker.currentNode);
                            if (walker.currentNode.shadowRoot) {
                                elements = elements.concat(getAllElements(walker.currentNode.shadowRoot));
                            }
                        }
                        return elements;
                    }

                    const allEls = getAllElements(document.body);
                    
                    for (let el of allEls) {
                        if (el.tagName === 'MD-FILLED-BUTTON' || el.tagName === 'BUTTON') {
                            const txt = (el.textContent || "").trim().toUpperCase();
                            const aria = (el.getAttribute('aria-label') || "").toUpperCase();
                            
                            if (txt === "SUBMIT" || txt === "تسليم" || aria === "SUBMIT") {
                                if (el.offsetParent !== null || (el.style && el.style.display !== 'none')) {
                                    el.scrollIntoView();
                                    el.click();
                                    el.dispatchEvent(new MouseEvent('click', {bubbles: true, cancelable: true, view: window}));
                                    return "CLICKED: " + txt;
                                }
                            }
                        }
                    }
                    return "NOT_FOUND";
                }
            """)

        # المصيدة
        def handle_response(response):
            global latest_audio_path
            try:
                is_media = (response.request.resource_type == "media") or \
                           ("audio" in response.headers.get("content-type", "")) or \
                           response.url.endswith((".wav", ".mp3", ".webm"))
                if is_media:
                    if int(response.headers.get("content-length", 9999)) < 1000: return
                    print(f"\n🎤 تم رصد ملف صوتي!")
                    timestamp = datetime.datetime.now().strftime('%H%M%S')
                    filename = f"task_audio_{timestamp}.wav"
                    with open(filename, "wb") as f:
                        f.write(response.body())
                    latest_audio_path = filename
                    print(f"✅ تم التحميل: {filename}")
            except: pass

        page.on("response", handle_response)
        page.goto("https://datacompute.google.com/w/speech_annot8_lambda")
        print("\n👀 الروبوت جاهز..")

        task_counter = 1
        processed_files = set()
        
        while True:
            # الشغل
            if latest_audio_path and latest_audio_path not in processed_files:
                print("⏳ استقرار الصفحة (3 ثواني)...")
                time.sleep(3) 

                print(f"\n⚡ --- مهمة رقم {task_counter} ---")
                current_file = latest_audio_path
                processed_files.add(current_file)
                
                # تشغيل الصوت
                print("▶️ تشغيل الصوت (إجباري)...")
                played = False
                for _ in range(3):
                    for frame in [page.main_frame] + page.frames:
                        if force_play_audio_deep(frame):
                            print("   ✅ تم ضغط Play.")
                            played = True
                            break
                    if played: break
                    time.sleep(1)
                
                time.sleep(5) 
                
                data = analyze_audio_with_gemini(current_file)
                
                if data:
                    print("✍️ جاري الكتابة...")
                    for key, value in data.items():
                        search_key = KEY_MAPPING.get(key, key)
                        try:
                            for frame in [page.main_frame] + page.frames:
                                if fill_next_box(frame, search_key, value):
                                    print(f"   ✅ {search_key}")
                                    break
                        except: pass

                    # الانتظار
                    countdown_timer(300) 

                    print("🚀 جاري البحث عن زرار SUBMIT...")
                    submit_success = False
                    start_submit_time = time.time()
                    
                    while time.time() - start_submit_time < 60:
                        clicked_result = None
                        for frame in [page.main_frame] + page.frames:
                            try:
                                result = force_click_submit(frame)
                                if result != "NOT_FOUND":
                                    clicked_result = result
                                    print(f"   ⚡ تم العثور والضغط على: {result}")
                                    break
                            except: pass
                        
                        if clicked_result:
                            time.sleep(3) 
                            submit_success = True
                            break
                        
                        time.sleep(2)

                    if submit_success:
                        print("🎉 تم إنهاء المهمة بنجاح.")
                        task_counter += 1
                        latest_audio_path = None
                        
                        # ===============================================
                        # 🔥 التعديل الحاسم: تحديث الصفحة (Refresh) 🔥
                        # ===============================================
                        print("🔄 جاري عمل Refresh للصفحة لبدء مهمة جديدة نظيفة...")
                        try:
                            page.reload() # ريفريش للصفحة
                            page.wait_for_load_state('domcontentloaded') # انتظار التحميل
                        except: pass
                        
                        time.sleep(5) # راحة بعد الريفريش
                        print("👀 مستعد لاستقبال الصوت الجديد...")
                    else:
                        print("❌ لم أجد زر SUBMIT!")
                    
                    continue

            # في حالة الانتظار (لو مفيش ملف حالياً)
            if not latest_audio_path:
                 try:
                    for frame in [page.main_frame] + page.frames:
                        if force_play_audio_deep(frame):
                             time.sleep(1)
                 except: pass

            time.sleep(1)

if __name__ == "__main__":
    run_bot()