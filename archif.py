#المبرمج م/ اسامة فاضل
#@lky_112l
import requests
import json
import time
import os
from datetime import datetime
import random
import string

# إعدادات تيليجرام
TELEGRAM_BOT_TOKEN = 'توكن بوت تلي'
TELEGRAM_CHAT_ID = 'ايدي حسابك تلي'

def format_timestamp(timestamp):
    """تحويل الطابع الزمني إلى تاريخ ووقت مقروء"""
    try:
        dt = datetime.fromtimestamp(timestamp)
        formatted_date = dt.strftime("%Y-%m-%d %I:%M:%S %p")
        return formatted_date
    except:
        return "غير معروف"

def send_video_to_telegram(video_url, caption=""):
    """إرسال فيديو إلى تيليجرام باستخدام API مباشر"""
    temp_filename = None
    try:
        video_response = requests.get(video_url, stream=True)
        if video_response.status_code == 200:
            temp_filename = "temp_video.mp4"
            with open(temp_filename, 'wb') as f:
                for chunk in video_response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendVideo"
            
            with open(temp_filename, 'rb') as video_file:
                files = {'video': video_file}
                data = {'chat_id': TELEGRAM_CHAT_ID, 'caption': caption}
                response = requests.post(url, files=files, data=data)
            
            if response.status_code == 200:
                print(f"✅ تم إرسال الفيديو بنجاح")
                return True
            else:
                print(f"❌ فشل في إرسال الفيديو: {response.text}")
                return False
        else:
            print(f"❌ فشل في تحميل الفيديو: {video_url}")
            return False
    except Exception as e:
        print(f"❌ خطأ في إرسال الفيديو: {e}")
        return False
    finally:
        if temp_filename and os.path.exists(temp_filename):
            try:
                os.remove(temp_filename)
            except Exception as e:
                print(f"⚠️ خطأ في حذف الملف المؤقت: {e}")

def send_photo_to_telegram(photo_url, caption=""):
    """إرسال صورة إلى تيليجرام باستخدام API مباشر"""
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendPhoto"
        data = {'chat_id': TELEGRAM_CHAT_ID, 'caption': caption, 'photo': photo_url}
        
        response = requests.post(url, data=data)
        
        if response.status_code == 200:
            print(f"✅ تم إرسال الصورة بنجاح")
            return True
        else:
            print(f"❌ فشل في إرسال الصورة: {response.text}")
            return False
    except Exception as e:
        print(f"❌ خطأ في إرسال الصورة: {e}")
        return False

def extract_user_id_from_session(sessionid):
    """استخراج user_id من sessionid"""
    try:
        parts = sessionid.split('%')
        if parts:
            user_id = parts[0]
            if user_id.isdigit():
                return user_id
    except:
        pass
    return None

def get_csrf_token():
    """إنشاء csrf token عشوائي"""
    chars = string.ascii_letters + string.digits
    return ''.join(random.choice(chars) for _ in range(32))

def get_cookies_from_session(sessionid):
    """إنشاء cookies كاملة من sessionid فقط"""
    user_id = extract_user_id_from_session(sessionid)
    
    cookies = {
        'sessionid': sessionid,
        'ds_user_id': user_id if user_id else '',
        'ig_did': '931BF8CD-9F65-4FEA-9842-82EDAF3F2A78',
        'csrftoken': get_csrf_token(),
        'rur': '"RDC\\05478304316197\\0541794259024:01f7a5a26790e4518cafd197f848db798b3c02a04c4b5af90ba8217e33d2b8966bf2d3a"',
        'mid': 'Y' + ''.join([str(random.randint(0, 9)) for _ in range(20)]),
        'datr': 'f' + ''.join([chr(random.randint(65, 90)) for _ in range(10)]),
        'ig_nrcb': '1',
    }
    return cookies

def get_user_info(sessionid):
    """الحصول على معلومات المستخدم الحالي"""
    cookies = get_cookies_from_session(sessionid)

    headers = {
        'accept': '*/*',
        'accept-language': 'en-US,en;q=0.9',
        'priority': 'u=1, i',
        'sec-ch-ua': '"Chromium";v="142", "Brave";v="142", "Not_A Brand";v="99"',
        'sec-ch-ua-full-version-list': '"Chromium";v="142.0.0.0", "Brave";v="142.0.0.0", "Not_A Brand";v="99.0.0.0"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-model': '""',
        'sec-ch-ua-platform': '"Windows"',
        'sec-ch-ua-platform-version': '"15.0.0"',
        'sec-fetch-dest': 'empty',
        'sec-fetch-mode': 'cors',
        'sec-fetch-site': 'same-origin',
        'sec-gpc': '1',
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36',
        'x-ig-app-id': '936619743392459',
        'x-requested-with': 'XMLHttpRequest',
        'x-csrftoken': cookies['csrftoken'],
    }

    try:
        response = requests.get(
            'https://www.instagram.com/api/v1/accounts/edit/web_form_data/', 
            cookies=cookies, 
            headers=headers,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            if 'form_data' in data:
                user_data = data['form_data']
                user_info = {
                    'username': user_data.get('username', ''),
                    'full_name': (user_data.get('first_name', '') + ' ' + user_data.get('last_name', '')).strip(),
                    'user_id': extract_user_id_from_session(sessionid) or '',
                    'profile_pic': user_data.get('profile_pic_url', ''),
                    'email': user_data.get('email', ''),
                    'phone_number': user_data.get('phone_number', '')
                }
                print(f"✅ تم جلب معلومات المستخدم: {user_info['username']}")
                return user_info
        print("❌ لم يتم العثور على معلومات المستخدم في الاستجابة")
        return None
    except Exception as e:
        print(f"❌ خطأ في جلب معلومات الحساب: {e}")
        return None

def get_archive_days(sessionid):
    """جلب قائمة أيام الأرشيف المتاحة"""
    cookies = get_cookies_from_session(sessionid)

    headers = {
        'accept': '*/*',
        'accept-language': 'en-US,en;q=0.9',
        'priority': 'u=1, i',
        'referer': 'https://www.instagram.com/archive/stories/',
        'sec-ch-ua': '"Chromium";v="142", "Brave";v="142", "Not_A Brand";v="99"',
        'sec-ch-ua-full-version-list': '"Chromium";v="142.0.0.0", "Brave";v="142.0.0.0", "Not_A Brand";v="99.0.0.0"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-model': '""',
        'sec-ch-ua-platform': '"Windows"',
        'sec-ch-ua-platform-version': '"15.0.0"',
        'sec-fetch-dest': 'empty',
        'sec-fetch-mode': 'cors',
        'sec-fetch-site': 'same-origin',
        'sec-gpc': '1',
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36',
        'x-asbd-id': '359341',
        'x-ig-app-id': '936619743392459',
        'x-requested-with': 'XMLHttpRequest',
        'x-csrftoken': cookies['csrftoken'],
    }

    try:
        # جلب الأرشيف عبر API
        response = requests.get(
            'https://www.instagram.com/api/v1/archive/reel/day_shells/',
            cookies=cookies,
            headers=headers,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            days = []
            
            # استخراج المعرفات من البيانات
            for item in data.get('items', []):
                if 'id' in item:
                    day_id = item['id']
                    # إزالة "archiveDay:" إذا كانت موجودة
                    if day_id.startswith('archiveDay:'):
                        day_id = day_id.replace('archiveDay:', '')
                    days.append(day_id)
            
            print(f"📅 تم العثور على {len(days)} يوم في الأرشيف")
            return days
        else:
            print(f"❌ فشل في جلب أيام الأرشيف: {response.status_code}")
            return []
            
    except Exception as e:
        print(f"❌ خطأ في جلب أيام الأرشيف: {e}")
        return []

def get_stories_for_day(sessionid, day_id):
    """جلب القصص ليوم محدد"""
    cookies = get_cookies_from_session(sessionid)

    headers = {
        'accept': '*/*',
        'accept-language': 'en-US,en;q=0.9',
        'priority': 'u=1, i',
        'referer': 'https://www.instagram.com/archive/stories/',
        'sec-ch-ua': '"Chromium";v="142", "Brave";v="142", "Not_A Brand";v="99"',
        'sec-ch-ua-full-version-list': '"Chromium";v="142.0.0.0", "Brave";v="142.0.0.0", "Not_A Brand";v="99.0.0.0"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-model': '""',
        'sec-ch-ua-platform': '"Windows"',
        'sec-ch-ua-platform-version': '"15.0.0"',
        'sec-fetch-dest': 'empty',
        'sec-fetch-mode': 'cors',
        'sec-fetch-site': 'same-origin',
        'sec-gpc': '1',
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36',
        'x-asbd-id': '359341',
        'x-ig-app-id': '936619743392459',
        'x-requested-with': 'XMLHttpRequest',
        'x-csrftoken': cookies['csrftoken'],
    }

    params = {
        'reel_ids': f'archiveDay:{day_id}',
    }

    try:
        response = requests.get(
            'https://www.instagram.com/api/v1/feed/reels_media/', 
            params=params, 
            cookies=cookies, 
            headers=headers,
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            
            # التحقق إذا كان هناك قصص فعلية
            if data.get('reels') and len(data['reels']) > 0:
                reel_count = len(data['reels'])
                total_stories = sum(len(reel.get('items', [])) for reel in data['reels'].values())
                print(f"✅ تم جلب {total_stories} قصة من اليوم {day_id}")
                return data
            else:
                print(f"⚠️ لا توجد قصص لليوم {day_id}")
                return None
        else:
            print(f"❌ فشل في جلب قصص اليوم {day_id}: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ خطأ في جلب قصص اليوم {day_id}: {e}")
        return None

def get_all_stories_sorted(sessionid):
    """جمع كل القصص من جميع الأيام وترتيبها من الأقدم إلى الأحدث"""
    all_stories = []
    
    print("📥 جاري جلب قائمة أيام الأرشيف...")
    archive_days = get_archive_days(sessionid)
    
    if not archive_days:
        print("❌ لم يتم العثور على أي أيام في الأرشيف")
        return all_stories
    
    print(f"📊 جاري جلب القصص من {len(archive_days)} يوم...")
    
    for i, day_id in enumerate(archive_days, 1):
        print(f"\n📖 جاري معالجة اليوم {i} من {len(archive_days)} (ID: {day_id})...")
        
        stories_data = get_stories_for_day(sessionid, day_id)
        
        if stories_data:
            # معالجة الـ reels
            for reel_id, reel in stories_data.get('reels', {}).items():
                user = reel.get('user', {})
                username = user.get('username', 'Unknown')
                full_name = user.get('full_name', 'Unknown')
                
                # جمع كل القصص
                for item in reel.get('items', []):
                    story_data = {
                        'username': username,
                        'full_name': full_name,
                        'taken_at': item.get('taken_at', 0),
                        'formatted_date': format_timestamp(item.get('taken_at', 0)),
                        'day_id': day_id,
                        'reel_id': reel_id,
                        'item': item
                    }
                    all_stories.append(story_data)
            
            print(f"✅ تمت إضافة {len(reel.get('items', []))} قصة من اليوم {day_id}")
        else:
            print(f"⚠️ تخطي اليوم {day_id} - لا توجد بيانات")
        
        # انتظار بين الطلبات لتجنب الحظر
        if i < len(archive_days):
            print("⏳ انتظار 2 ثانية قبل اليوم التالي...")
            time.sleep(2)
    
    # ترتيب القصص من الأقدم إلى الأحدث
    all_stories.sort(key=lambda x: x['taken_at'])
    
    print(f"\n📊 تم جمع {len(all_stories)} قصة من {len(archive_days)} يوم")
    return all_stories

def test_telegram_connection():
    """اختبار الاتصال بتيليجرام"""
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/getMe"
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ البوت يعمل: @{data['result']['username']}")
            return True
        else:
            print(f"❌ فشل في الاتصال بالبوت: {response.text}")
            return False
    except Exception as e:
        print(f"❌ خطأ في الاتصال: {e}")
        return False

def validate_session(sessionid):
    """التحقق من صحة sessionid"""
    if not sessionid:
        return False
    
    # التحقق من الشكل الأساسي لـ sessionid
    if '%' not in sessionid:
        print("❌ sessionid غير صالح - يجب أن يحتوي على %")
        return False
    
    user_id = extract_user_id_from_session(sessionid)
    if not user_id:
        print("❌ لم يتم استخراج user_id من sessionid")
        return False
    
    print(f"✅ sessionid صالح - user_id: {user_id}")
    return True

def main():
    """الدالة الرئيسية"""
    
    # اختبار الاتصال أولاً
    if not test_telegram_connection():
        print("❌ يرجى التحقق من التوكن ورقم الدردشة")
        return
    
    print("\n" + "="*50)
    print("📱 بوت استخراج أرشيف قصص Instagram")
    print("="*50)
    
    # الحصول على sessionid من المستخدم
    print("\n🔐 أدخل بيانات الدخول:")
    sessionid = input("أدخل sessionid: ").strip()
    
    if not sessionid:
        print("❌ يجب إدخال sessionid")
        return
    
    # التحقق من صحة sessionid
    if not validate_session(sessionid):
        print("❌ sessionid غير صالح")
        return
    
    print("\n🔄 جاري استخراج معلومات الحساب...")
    
    # استخراج معلومات المستخدم
    user_info = get_user_info(sessionid)
    
    if not user_info:
        print("❌ فشل في استخراج معلومات الحساب")
        print("💡 الأسباب المحتملة:")
        print("   - sessionid منتهي الصلاحية")
        print("   - الحساب محظور أو غير نشط")
        print("   - مشكلة في الاتصال بالإنترنت")
        return
    
    print(f"\n✅ تم التعرف على الحساب بنجاح:")
    print(f"   👤 الاسم: {user_info['full_name']}")
    print(f"   📛 المعرف: @{user_info['username']}")
    print(f"   🆔 الرقم: {user_info['user_id']}")
    
    if user_info.get('email'):
        print(f"   📧 البريد: {user_info['email']}")
    
    print("\n🚀 بدء جلب الأرشيف الكامل...")
    
    # جلب كل القصص من الأرشيف
    all_stories = get_all_stories_sorted(sessionid)
    
    if not all_stories:
        print("❌ لم يتم العثور على أي قصص في الأرشيف")
        print("💡 الأسباب المحتملة:")
        print("   - لا يوجد أرشيف قصص لهذا الحساب")
        print("   - الحساب لم ينشر أي قصص من قبل")
        print("   - الأرشيف محذوف أو غير متاح")
        return
    
    print(f"\n📊 تم العثور على {len(all_stories)} قصة في الأرشيف")
    print("🕒 ترتيب القصص من الأقدم إلى الأحدث...")
    
    # إرسال صورة البروفايل أولاً مع معلومات الحساب
    profile_caption = f"""📁 بدء إرسال الأرشيف
👤 المستخدم: {user_info['full_name']}
📛 المعرف: @{user_info['username']}
🆔 الرقم: {user_info['user_id']}
📊 عدد القصص: {len(all_stories)}
⏰ وقت البدء: {datetime.now().strftime("%Y-%m-%d %I:%M:%S %p")}"""
    
    if user_info.get('profile_pic'):
        print("\n🖼️ جاري إرسال صورة البروفايل...")
        send_photo_to_telegram(user_info['profile_pic'], profile_caption)
        time.sleep(2)
    else:
        print("⚠️ لا توجد صورة بروفايل متاحة")
    
    sent_count = 0
    failed_count = 0
    
    # إرسال القصص مرتبة من الأقدم إلى الأحدث
    for index, story in enumerate(all_stories, 1):
        try:
            username = story['username']
            full_name = story['full_name']
            formatted_date = story['formatted_date']
            day_id = story['day_id']
            item = story['item']
            
            caption = f"""📖 قصة من الأرشيف
👤 المستخدم: {full_name}
📛 المعرف: @{username}
📅 التاريخ: {formatted_date}
🔢 الترتيب: {index} من {len(all_stories)}
🏷️ اليوم: {day_id}"""
            
            print(f"\n📦 جاري إرسال القصة {index} من {len(all_stories)}...")
            print(f"   👤 {full_name} (@{username})")
            print(f"   🕒 {formatted_date}")
            
            # التحقق من نوع المحتوى وإرساله
            if item.get('video_versions'):
                video_url = item['video_versions'][0]['url']
                print(f"   🎥 نوع المحتوى: فيديو")
                if send_video_to_telegram(video_url, caption):
                    sent_count += 1
                else:
                    failed_count += 1
                
            elif item.get('image_versions2'):
                image_url = item['image_versions2']['candidates'][0]['url']
                print(f"   🖼️ نوع المحتوى: صورة")
                if send_photo_to_telegram(image_url, caption):
                    sent_count += 1
                else:
                    failed_count += 1
            
            else:
                print(f"   ⚠️ نوع محتوى غير معروف")
                failed_count += 1
            
            # انتظار بين الإرسالات لتجنب الحظر
            if index < len(all_stories):
                wait_time = 3
                print(f"   ⏳ انتظار {wait_time} ثواني قبل القصة التالية...")
                time.sleep(wait_time)
            else:
                print("   ✅ انتهى إرسال جميع القصص")
                
        except Exception as e:
            print(f"   ❌ خطأ في معالجة القصة {index}: {e}")
            failed_count += 1
            continue
    
    # إرسال ملخص النهاية
    summary_caption = f"""✅ تم الانتهاء من إرسال الأرشيف
👤 المستخدم: {user_info['full_name']}
📛 المعرف: @{user_info['username']}
📊 الإحصائيات:
   ✅ تم إرسال: {sent_count}
   ❌ فشل في الإرسال: {failed_count}
   📁 الإجمالي: {len(all_stories)}
⏰ وقت الانتهاء: {datetime.now().strftime("%Y-%m-%d %I:%M:%S %p")}
🎉 نسبة النجاح: {((sent_count/len(all_stories))*100):.1f}%"""
    
    print(f"\n📊 جاري إرسال الملخص النهائي...")
    if user_info.get('profile_pic'):
        send_photo_to_telegram(user_info['profile_pic'], summary_caption)
    else:
        # إذا لم توجد صورة، نرسل رسالة نصية
        send_photo_to_telegram("https://via.placeholder.com/150/008000/FFFFFF?text=✅", summary_caption)
    
    print(f"\n🎉 تم الانتهاء من العملية!")
    print(f"📊 ملخص الإرسال النهائي:")
    print(f"   ✅ تم إرسال: {sent_count} قصة")
    print(f"   ❌ فشل في الإرسال: {failed_count} قصة")
    print(f"   📁 الإجمالي: {len(all_stories)} قصة")
    print(f"   🎉 نسبة النجاح: {((sent_count/len(all_stories))*100):.1f}%")

if __name__ == "__main__":
    main()