# -*- coding: utf-8 -*-
import logging
import time
import traceback
import uuid
import requests
import random
import string
from fake_useragent import UserAgent
from typing import Dict, Optional, List
from concurrent.futures import ThreadPoolExecutor, as_completed
import os
import re
import json
from datetime import datetime

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
)
logger = logging.getLogger(__name__)

CONFIG = {
    "MIN_DELAY_AFTER_CREATE": 30,
    "MAX_DELAY_AFTER_CREATE": 60,
    "MIN_DELAY_BETWEEN_WARMUP": 3,
    "MAX_DELAY_BETWEEN_WARMUP": 5,
    "EMAIL_API_URL": "https://hunght1890.com/",
    "EMAIL_PREFIX": "regig.",
}

RANDOM_DOMAINS = ["hunght1890.com", "chiasekhoahoc.vn"]
PROXY = None

def get_iphone_user_agent() -> str:
    ios_versions = [
        '15.0', '15.1', '15.2', '15.3', '15.4', '15.5', '15.6', '15.7',
        '16.0', '16.1', '16.2', '16.3', '16.4', '16.5', '16.6',
        '17.0', '17.1', '17.2', '17.3', '17.4'
    ]
    iphone_models = [
        'iPhone14,1',
        'iPhone14,2',
        'iPhone14,3',
        'iPhone14,4',
        'iPhone14,5',
        'iPhone14,6',
        'iPhone15,2',
        'iPhone15,3',
        'iPhone15,4',
        'iPhone15,5',
        'iPhone16,1',
        'iPhone16,2',
    ]
    
    ios_version = random.choice(ios_versions)
    model = random.choice(iphone_models)
    safari_version = f'605.1.15' if ios_version.startswith('15') else f'606.1.36'
    
    return (f'Mozilla/5.0 ({model}; CPU iPhone OS {ios_version.replace(".", "_")} like Mac OS X) '
            f'AppleWebKit/605.1.15 (KHTML, like Gecko) Version/{ios_version.split(".")[0]}.0 '
            f'Mobile/15E148 Safari/{safari_version}')

# --- CÁC HÀM TIỆN ÍCH ---
def get_random_domain() -> str:
    return random.choice(RANDOM_DOMAINS)

def generate_random_email() -> str:
    random_part = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10))
    random_domain = get_random_domain()
    return f"{CONFIG['EMAIL_PREFIX']}{random_part}@{random_domain}"

def format_proxy(p_str: str) -> dict | None:
    if not p_str or p_str.lower() == "none":
        return None
    
    try:
        parts = p_str.split(":")
        if len(parts) != 4:
            print("⚠️ Proxy định dạng ip:port:user:pass")
            return None
        
        ip, port, user, pw = parts
        return {
            "http": f"http://{user}:{pw}@{ip}:{port}",
            "https": f"http://{user}:{pw}@{ip}:{port}"
        }
    except:
        print("⚠️ Thử proxy khác xem!")
        return None

def check_proxy(proxy: str) -> bool:
    """Kiểm tra proxy với Instagram"""
    try:
        proxies = format_proxy(proxy)
        if not proxies:
            return False
            
        headers = {'user-agent': get_iphone_user_agent()}
        response = requests.get(
            "https://www.instagram.com", 
            proxies=proxies, 
            timeout=10, 
            headers=headers
        )
        return response.status_code == 200
    except:
        return False

def generate_password() -> str:
    chars = string.ascii_letters + string.digits + "@!_-"
    return ''.join(random.choice(chars) for _ in range(12))

def random_string(length: int = 32) -> str:
    chars = string.ascii_letters + string.digits
    return ''.join(random.choice(chars) for _ in range(length))

def generate_device_cookies() -> dict:
    return {
        "csrftoken": random_string(32),
        "ig_did": str(uuid.uuid4()).upper(),
        "mid": random_string(28).upper(),
        "ig_nrcb": "1",
        "wd": f"{random.randint(1280, 1920)}x{random.randint(720, 1080)}"
    }

# Tên tiếng Việt
ho_list = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Huỳnh", "Phan", "Vũ", "Võ", "Đặng", "Bùi", "Đỗ", "Hồ", "Ngô"]
ten_dem_list = ["Văn", "Hữu", "Đức", "Thị", "Ngọc", "Thuỳ", "Minh", "Quốc", "Gia", "Bảo", "Hoàng", "Thanh", "Xuân"]
ten_list = ["Anh", "Linh", "Trang", "Nam", "Long", "Sơn", "Dũng", "Phong", "Hà", "Vy", "Nhi", "Phúc", "Huy", "Khang"]

def random_vietnamese_name() -> str:
    ho = random.choice(ho_list)
    ten_dem = random.choice(ten_dem_list)
    ten = random.choice(ten_list)
    return f"{ho} {ten_dem} {ten}"

# Bio ngẫu nhiên
def generate_random_bio() -> str:
    hobbies = ["Reg IG Requests"]
    phrases = ["Reg IG Requests"]
    return f"{random.choice(hobbies)}. {random.choice(phrases)}"

# --- CÁC HÀM TƯƠNG TÁC VỚI INSTAGRAM ---
def get_ai_avatar_in_memory() -> bytes | None:
    try:
        headers = {'User-Agent': get_iphone_user_agent()}
        proxies = format_proxy(PROXY) if PROXY else None
        resp = requests.get(
            "https://thispersondoesnotexist.com/", 
            headers=headers, 
            timeout=30,
            proxies=proxies
        )
        if resp.status_code == 200:
            return resp.content
        return None
    except:
        return None

def upload_avatar(session: requests.Session, image_bytes_data: bytes) -> bool:
    try:
        csrf_token = session.cookies.get_dict().get('csrftoken', '')
        if not csrf_token:
            session.get("https://www.instagram.com/", timeout=30)
            csrf_token = session.cookies.get_dict().get('csrftoken', '')
        
        if not csrf_token:
            return False
        
        headers = {
            'accept': '*/*',
            'accept-language': 'en-US,en;q=0.9',
            'origin': 'https://www.instagram.com',
            'referer': 'https://www.instagram.com/accounts/edit/',
            'user-agent': session.headers.get('user-agent', get_iphone_user_agent()),
            'x-csrftoken': csrf_token,
            'x-ig-app-id': '936619743392459',
            'x-instagram-ajax': '1007616494',
            'x-requested-with': 'XMLHttpRequest'
        }
        
        files = {'profile_pic': ('avatar.jpg', image_bytes_data, 'image/jpeg')}
        upload_url = "https://www.instagram.com/api/v1/web/accounts/web_change_profile_picture/"
        
        response = session.post(upload_url, headers=headers, files=files, timeout=45)
        
        if response.status_code == 200:
            try:
                result = response.json()
                return result.get("changed_profile") is True
            except:
                return True
        
        return False
    except:
        return False

def edit_profile(session: requests.Session, username: str, first_name: str, new_bio: str) -> bool:
    try:
        csrf_token = session.cookies.get_dict().get('csrftoken', '')
        if not csrf_token:
            session.get("https://www.instagram.com/", timeout=30)
            csrf_token = session.cookies.get_dict().get('csrftoken', '')
        
        if not csrf_token:
            return False
        
        headers = {
            'accept': '*/*',
            'accept-language': 'en-US,en;q=0.9',
            'content-type': 'application/x-www-form-urlencoded',
            'origin': 'https://www.instagram.com',
            'referer': 'https://www.instagram.com/accounts/edit/',
            'user-agent': session.headers.get('user-agent', get_iphone_user_agent()),
            'x-csrftoken': csrf_token,
            'x-ig-app-id': '936619743392459',
            'x-instagram-ajax': '1007616494',
            'x-requested-with': 'XMLHttpRequest'
        }
        
        data = {
            'first_name': first_name,
            'username': username,
            'biography': new_bio,
            'email': '',
            'phone_number': '',
            'external_url': '',
            'chaining_enabled': 'on'
        }
        
        edit_url = "https://www.instagram.com/api/v1/web/accounts/edit/"
        response = session.post(edit_url, headers=headers, data=data, timeout=30)
        
        if response.status_code == 200:
            try:
                result = response.json()
                return result.get("status") == "ok"
            except:
                return True
        
        return False
    except:
        return False

def _get_reg_headers(cookies, ua_str):
    return {
        "accept": "*/*",
        "accept-language": "en-US,en;q=0.9,vi;q=0.8",
        "content-type": "application/x-www-form-urlencoded",
        "origin": "https://www.instagram.com",
        "referer": "https://www.instagram.com/accounts/emailsignup/",
        "user-agent": ua_str,
        "x-csrftoken": cookies.get("csrftoken", ""),
        "x-ig-app-id": "936619743392459"
    }

def sendcode(mail, cookies, proxy, ua_str):
    try:
        data = {"device_id": cookies.get("mid"), "email": mail}
        proxies = format_proxy(proxy) if proxy else None
        resp = requests.post(
            "https://www.instagram.com/api/v1/accounts/send_verify_email/",
            headers=_get_reg_headers(cookies, ua_str),
            cookies=cookies,
            data=data,
            proxies=proxies,
            timeout=25
        )
        return resp.json() if resp.status_code == 200 else None
    except:
        return None

def verycode(code, mail, cookies, proxy, ua_str):
    try:
        data = {"code": code, "device_id": cookies.get("mid"), "email": mail}
        proxies = format_proxy(proxy) if proxy else None
        resp = requests.post(
            "https://www.instagram.com/api/v1/accounts/check_confirmation_code/",
            headers=_get_reg_headers(cookies, ua_str),
            cookies=cookies,
            data=data,
            proxies=proxies,
            timeout=25
        )
        return resp.json()
    except:
        return None

def get_username(mail, cookies, proxy, ua_str):
    try:
        data = {"email": mail}
        proxies = format_proxy(proxy) if proxy else None
        resp = requests.post(
            "https://www.instagram.com/api/v1/web/accounts/web_create_ajax/attempt/",
            headers=_get_reg_headers(cookies, ua_str),
            cookies=cookies,
            data=data,
            proxies=proxies,
            timeout=30
        )
        if resp.status_code == 200:
            data = resp.json()
            suggestions = data.get("username_suggestions", [])
            if suggestions:
                return suggestions[0]
        base = mail.split('@')[0].replace('.', '_')[:15]
        return f"{base}_{random.randint(100, 9999)}"
    except:
        base = mail.split('@')[0].replace('.', '_')[:15]
        return f"{base}_{random.randint(100, 9999)}"

def create(mail, uname, code, pwd, cookies, proxy, ua_str, f_name):
    try:
        data = {
            "enc_password": f"#PWD_INSTAGRAM_BROWSER:0:{int(time.time())}:{pwd}",
            "day": str(random.randint(1, 28)),
            "email": mail,
            "first_name": f_name,
            "month": str(random.randint(1, 12)),
            "username": uname,
            "year": str(random.randint(1995, 2003)),
            "client_id": cookies.get("mid"),
            "force_sign_up_code": code
        }
        proxies = format_proxy(proxy) if proxy else None
        resp = requests.post(
            "https://www.instagram.com/api/v1/web/accounts/web_create_ajax/",
            headers=_get_reg_headers(cookies, ua_str),
            cookies=cookies,
            data=data,
            proxies=proxies,
            timeout=30
        )
        return resp.json(), resp.cookies
    except:
        return {"error": "Exception"}, None

def check_account_status(username, c_jar, proxy, ua_str):
    try:
        session = requests.Session()
        if proxy:
            session.proxies = format_proxy(proxy)
        session.cookies.update(c_jar)
        session.headers.update({"user-agent": ua_str})
        
        res = session.get("https://www.instagram.com/api/v1/accounts/current_user/?edit=true", timeout=25)
        if res.status_code == 200:
            try:
                data = res.json()
                if 'user' in data:
                    return "🟢 LIVE"
            except:
                pass
        return f"🟡 UNKNOWN (Code: {res.status_code})"
    except:
        return "❌ LỖI KIỂM TRA"

# --- CÁC HÀM CHO HUNGHT1890.COM ---
def fetch_email_code_safe(email: str, attempt: int = 0) -> Optional[str]:
    try:
        if attempt > 0:
            time.sleep(random.uniform(1, 3))
        
        headers = {
            'User-Agent': get_iphone_user_agent(),
            'Accept': 'application/json',
            'Accept-Language': 'en-US,en;q=0.9',
            'Cache-Control': 'no-cache',
            'Pragma': 'no-cache'
        }
        
        url = CONFIG["EMAIL_API_URL"]
        if not url.endswith('/'):
            url += '/'
        url += email
        
        proxies = format_proxy(PROXY) if PROXY else None
        response = requests.get(
            url,
            timeout=30,
            headers=headers,
            proxies=proxies
        )
        
        if response.status_code == 200:
            try:
                data = response.json()
                
                if isinstance(data, dict):
                    subject = data.get('subject', '')
                    body = data.get('body', '')
                elif isinstance(data, list) and len(data) > 0:
                    subject = data[0].get('subject', '')
                    body = data[0].get('body', '')
                else:
                    return None
                
                text_to_search = f"{subject} {body}"
                match = re.search(r'\b(\d{6})\b', text_to_search)
                if match:
                    return match.group(1)
                else:
                    match = re.search(r'\b(\d{5,8})\b', text_to_search)
                    if match:
                        return match.group(1)
                    return None
                    
            except json.JSONDecodeError:
                text = response.text
                match = re.search(r'\b(\d{6})\b', text)
                if match:
                    return match.group(1)
                return None
            except:
                return None
        return None
    except:
        return None

def wait_for_email_code(email: str, max_attempts: int = 30, delay: int = 6) -> Optional[str]:
    for attempt in range(1, max_attempts + 1):
        for retry in range(2):
            code = fetch_email_code_safe(email, retry)
            if code:
                return code
        
        if attempt < max_attempts:
            sleep_time = delay + random.uniform(0, 2)
            time.sleep(sleep_time)
    
    return None

def perform_resilient_warmup_silent(session: requests.Session, username: str, first_name: str) -> bool:
    try:
        # Bước 1: Làm ấm session
        try:
            session.get("https://www.instagram.com/", timeout=30)
            time.sleep(random.uniform(2, 4))
        except:
            pass
        
        # Bước 2: Xem Explore
        try:
            session.get("https://www.instagram.com/explore/", timeout=30)
            time.sleep(random.uniform(CONFIG["MIN_DELAY_BETWEEN_WARMUP"], CONFIG["MAX_DELAY_BETWEEN_WARMUP"]))
        except:
            pass
        
        try:
            bio = generate_random_bio()
            edit_profile(session, username, first_name, bio)
            time.sleep(random.uniform(CONFIG["MIN_DELAY_BETWEEN_WARMUP"], CONFIG["MAX_DELAY_BETWEEN_WARMUP"]))
        except:
            pass
        
        # Bước 4: Upload Avatar
        try:
            avatar_bytes = get_ai_avatar_in_memory()
            if avatar_bytes:
                upload_avatar(session, avatar_bytes)
        except:
            pass
        
        return True
    except:
        return False

def create_single_account_with_warmup(email: str, index: int, total: int, max_workers: int) -> Dict:
    try:
        print(f"\n[{index}/{total}] 📧 {email}")
        
        ua_str = get_iphone_user_agent()
        cookies = generate_device_cookies()
        pwd = generate_password()
        f_name = random_vietnamese_name()
        
        print(f"[{index}/{total}] 📤 Đang gửi mã...")
        send_result = sendcode(email, cookies, PROXY, ua_str)
        
        if not send_result:
            print(f"[{index}/{total}] ❌ Không phản hồi")
            return {"success": False, "email": email, "error": "No response"}
        
        if not send_result.get("email_sent"):
            error_msg = send_result.get("message", "Lỗi không xác định")
            print(f"[{index}/{total}] ❌ {error_msg}")
            return {"success": False, "email": email, "error": error_msg}
        
        time.sleep(random.uniform(18, 28))
        print(f"[{index}/{total}] ⌛ Đang chờ mã email...")
        
        code = wait_for_email_code(email)
        
        if not code:
            print(f"[{index}/{total}] ❌ Không nhận được mã")
            return {"success": False, "email": email, "error": "No code"}
        
        print(f"[{index}/{total}] 🔐 Mã: {code}")
        
        print(f"[{index}/{total}] 🔍 Xác thực...")
        very_resp = verycode(code, email, cookies, PROXY, ua_str)
        
        if not very_resp or very_resp.get("status") != "ok":
            error_msg = very_resp.get("message", "Lỗi xác thực") if very_resp else "No response"
            print(f"[{index}/{total}] ❌ {error_msg}")
            return {"success": False, "email": email, "error": error_msg}
        
        signup_code = very_resp.get("signup_code")
        if not signup_code:
            print(f"[{index}/{total}] ❌ Không có signup code")
            return {"success": False, "email": email, "error": "No signup code"}
        
        uname = get_username(email, cookies, PROXY, ua_str)
        print(f"[{index}/{total}] 👤 {uname}")
        
        print(f"[{index}/{total}] 🛠️ Đang tạo acc...")
        reg_json, new_c_jar = create(email, uname, signup_code, pwd, cookies, PROXY, ua_str, f_name)
        
        if not reg_json or not reg_json.get("account_created"):
            error_msg = reg_json.get("feedback_message", "Lỗi không xác định") if reg_json else "No response"
            print(f"[{index}/{total}] ❌ {error_msg}")
            return {"success": False, "email": email, "error": error_msg}
        
        print(f"[{index}/{total}] ✅ Đã tạo acc")
        
        session = requests.Session()
        if PROXY:
            session.proxies = format_proxy(PROXY)
        
        all_cookies = {**cookies}
        if new_c_jar:
            all_cookies.update({c.name: c.value for c in new_c_jar})
        
        session.cookies.update(all_cookies)
        session.headers.update({
            "user-agent": ua_str,
            "x-ig-app-id": "936619743392459",
            "x-instagram-ajax": "1007616494",
            "origin": "https://www.instagram.com",
            "accept-language": "en-US,en;q=0.9",
            "accept": "*/*"
        })
        
        print(f"[{index}/{total}] 🔥 Đang Sục Sắp Ra Rồi...")
        warmup_result = False
        try:
            warmup_result = perform_resilient_warmup_silent(session, uname, f_name)
        except:
            pass
        
        status = "🟡 UNKNOWN"
        try:
            status = check_account_status(uname, new_c_jar if new_c_jar else {}, PROXY, ua_str)
        except:
            pass
        
        ck_str = ""
        try:
            cookie_dict = session.cookies.get_dict()
            ck_str = "; ".join([f"{n}={v}" for n, v in cookie_dict.items()])
        except:
            pass
        
        print(f"[{index}/{total}] 🎉 Thành công: @{uname}")
        
        return {
            "success": True,
            "email": email,
            "username": uname,
            "password": pwd,
            "full_name": f_name,
            "status": status,
            "cookie": ck_str,
            "warmup": warmup_result,
            "index": index
        }
        
    except Exception as e:
        print(f"[{index}/{total}] ❌ Exception: {str(e)}")
        return {"success": False, "email": email, "error": str(e)}

def save_accounts_to_txt(successful_accounts: List[Dict]):
    if not successful_accounts:
        print("❌ Không có account để lưu!")
        return
    
    filename = "All_Acc_IG.txt"
    
    # Tạo nội dung
    lines_to_add = []
    for acc in successful_accounts:
        username = acc.get("username", "NO_USERNAME")
        password = acc.get("password", "NO_PASSWORD")
        cookie = acc.get("cookie", "NO_COOKIE")
        lines_to_add.append(f"{username} | {password} | {cookie}")
    
    # Ghi file - APPEND mode
    try:
        # Kiểm tra file đã tồn tại chưa
        file_exists = os.path.exists(filename)
        
        with open(filename, 'a', encoding='utf-8') as f:
            # Nếu file mới tạo, không cần thêm dòng trống đầu
            if file_exists and os.path.getsize(filename) > 0:
                f.write('\n')  # Thêm dòng trống phân cách
            f.write('\n'.join(lines_to_add))
        
        # Đếm tổng số account
        total_in_file = 0
        if os.path.exists(filename):
            with open(filename, 'r', encoding='utf-8') as f:
                for line in f:
                    if line.strip() and '|' in line:  # Đếm dòng có dữ liệu
                        total_in_file += 1
        
        print(f"📁 File: {filename}")
        print(f"📊 Tổng trong file: {total_in_file} account")
        
        return filename
    except Exception as e:
        print(f"❌ Lỗi lưu file: {e}")
        return None

# --- MENU ĐƠN GIẢN ---
def display_menu():
    os.system('cls' if os.name=='nt' else 'clear')
    print("\n" + "─"*50)
    print("─"*50)
    print("1. 📧 Mail Của Bạn")
    print("2. 📧 Mail Ảo (Auto)")
    print("3. 🚪 Out")
    print("─"*50)

def handle_own_email():
    global PROXY
    
    print("\n" + "─"*50)
    print("📧 MAIL CỦA BẠN")
    print("─"*50)
    
    proxy_input = input("Proxy (Enter để bỏ qua): ").strip()
    if proxy_input:
        if not check_proxy(proxy_input):
            print("❌ Proxy lỗi!")
            return
        PROXY = proxy_input
        print("✅ Proxy OK")
    else:
        PROXY = None
        print("🌐 Dùng IP Real")
    
    email = input("Nhập Mail Của Bạn: ").strip().lower()
    if "@" not in email or "." not in email:
        print("❌ Email sai!")
        return
    
    print(f"\n📧 {email}")
    
    ua_str = get_iphone_user_agent()
    cookies = generate_device_cookies()
    pwd = generate_password()
    
    print("📤 Đang gửi mã...")
    send_result = sendcode(email, cookies, PROXY, ua_str)
    
    if not send_result or not send_result.get("email_sent"):
        error_msg = send_result.get("message", "Lỗi") if send_result else "No response"
        print(f"❌ {error_msg}")
        return
    
    print("✅ Đã gửi mã!")
    code = input("Nhập Mã Từ Mail: ").strip()
    
    if not re.match(r'^\d{6,8}$', code):
        print("❌ Mã sai!")
        return
    
    print("🔍 Đang xác thực...")
    very_resp = verycode(code, email, cookies, PROXY, ua_str)
    
    if not very_resp or very_resp.get("status") != "ok":
        print("❌ Mã lỗi!")
        return
    
    signup_code = very_resp.get("signup_code")
    if not signup_code:
        print("❌ Không có signup code!")
        return
    
    print("✅ Mã OK!")
    
    uname = get_username(email, cookies, PROXY, ua_str)
    f_name = random_vietnamese_name()
    
    print(f"👤 {uname}")
    print("🛠️ Đang tạo acc...")
    
    reg_json, new_c_jar = create(email, uname, signup_code, pwd, cookies, PROXY, ua_str, f_name)
    
    if not reg_json or not reg_json.get("account_created"):
        print("❌ Tạo acc thất bại!")
        return
    
    print("✅ Acc đã tạo!")
    
    # Delay
    delay = random.uniform(CONFIG["MIN_DELAY_AFTER_CREATE"], CONFIG["MAX_DELAY_AFTER_CREATE"])
    print(f"⏳ Chờ {int(delay)}s...")
    time.sleep(delay)
    
    # Warmup đơn giản
    print("🔥 Đang Sục Sắp Ra Rồi...")
    
    session = requests.Session()
    if PROXY:
        session.proxies = format_proxy(PROXY)
    
    all_cookies = {**cookies}
    if new_c_jar:
        all_cookies.update({c.name: c.value for c in new_c_jar})
    
    session.cookies.update(all_cookies)
    session.headers.update({"user-agent": ua_str})
    
    # Warmup nhanh
    try:
        session.get("https://www.instagram.com/", timeout=30)
        time.sleep(2)
        
        bio = generate_random_bio()
        edit_profile(session, uname, f_name, bio)
        time.sleep(2)
        
        avatar_bytes = get_ai_avatar_in_memory()
        if avatar_bytes:
            upload_avatar(session, avatar_bytes)
    except:
        pass
    
    print("✅ Đã Xong!")
    
    # Lấy cookie
    cookie_dict = session.cookies.get_dict()
    ck_str = "; ".join([f"{n}={v}" for n, v in cookie_dict.items()])
    
    # Hiển thị kết quả
    print("\n" + "─"*50)
    print("🎉 THÀNH CÔNG")
    print("─"*50)
    print(f"👤 {uname}")
    print(f"🔑 {pwd}")
    print(f"📧 {email}")
    print(f"🍪 {ck_str[:1000]}" if len(ck_str) > 50 else f"🍪 {ck_str}")
    print("─"*50)
    
    # Lưu vào file
    accounts = [{
        "email": email,
        "password": pwd,
        "cookie": ck_str,
        "username": uname,
        "full_name": f_name
    }]
    save_accounts_to_txt(accounts)

def handle_fake_email():
    global PROXY
    
    print("\n" + "─"*50)
    print("📧 MAIL ẢO")
    print("─"*50)
    
    proxy_input = input("Proxy (Enter để bỏ qua): ").strip()
    if proxy_input:
        if not check_proxy(proxy_input):
            print("❌ Proxy lỗi!")
            return
        PROXY = proxy_input
        print("✅ Proxy OK")
    else:
        PROXY = None
        print("🌐 Dùng IP Real")
    
    try:
        count = int(input("Số lượng muốn reg (1 - 100): ").strip())
        if count < 1 or count > 100:
            print("❌ 1 - 100 thôi!")
            return
    except:
        print("❌ Số sai!")
        return
    
    try:
        max_workers = int(input("Số luồng (1 - 100): ").strip())
        if max_workers < 1 or max_workers > 100:
            print("❌ 1 - 100 thôi!")
            return
    except:
        print("❌ Số sai!")
        return
    
    print(f"🚀 {count} acc, {max_workers} luồng")
    
    confirm = input("Bắt đầu (y/n): ").strip().lower()
    if confirm != 'y':
        print("❌ Đã hủy!")
        return
    
    # Tạo emails
    emails = [(generate_random_email(), i+1) for i in range(count)]
    
    results = []
    success = 0
    fail = 0
    
    print(f"\n📊 Đang tạo {count} acc...")
    start = time.time()
    
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = []
        for email, index in emails:
            future = executor.submit(create_single_account_with_warmup, email, index, count, max_workers)
            futures.append(future)
            time.sleep(0.2)
        
        for i, future in enumerate(as_completed(futures)):
            try:
                result = future.result(timeout=300)
                results.append(result)
                
                if result["success"]:
                    success += 1
                else:
                    fail += 1
                
                # Progress
                percent = ((i+1) / count) * 100
                bar = "█" * int(percent/2) + "░" * (50 - int(percent/2))
                print(f"\r[{bar}] {i+1}/{count} ({percent:.1f}%) ✅{success} ❌{fail}", end="", flush=True)
            except:
                fail += 1
    
    end = time.time()
    total_time = end - start
    
    print(f"\n\n⏱️ {total_time:.1f}s")
    print(f"✅ {success} ❌ {fail}")
    
    if success > 0:
        successful_accounts = [r for r in results if r["success"]]
        print(f"\n🎉 {success} acc thành công!")
        
        for acc in successful_accounts[:5]:
            print(f"  @{acc['username']} - {acc['email']}")
        
        if success > 5:
            print(f"  ... và {success-5} acc khác")
        
        # Lưu file
        save_accounts_to_txt(successful_accounts)
    else:
        print("❌ 0 acc nào thành công 🤣🤣")

def main():
    while True:
        display_menu()
        
        choice = input("\n👉 Chọn: ").strip()
        
        if choice == "1":
            handle_own_email()
            input("\n👆 Enter để tiếp tục...")
        
        elif choice == "2":
            handle_fake_email()
            input("\n👆 Enter để tiếp tục...")
        
        elif choice == "3":
            print("\n👋 chim kút!")
            break
        
        else:
            print("❌ Sai lựa chọn!")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Đã dừng!")
    except Exception as e:
        print(f"\n❌ Lỗi: {e}")