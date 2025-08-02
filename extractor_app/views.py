# extractor_app/views.py

from django.shortcuts import render, redirect
from django.http import JsonResponse
import cloudscraper
from bs4 import BeautifulSoup
import traceback
import base64

# نفس الدالة من كود Flask
def get_direct_link(mediafire_url):
    print(f"Starting get_direct_link for URL: {mediafire_url}")
    try:
        scraper = cloudscraper.create_scraper()
        response = scraper.get(mediafire_url)
        print(f"Response Status Code: {response.status_code}")

        if response.status_code != 200:
            print("[-] فشل الوصول إلى الصفحة.")
            return None

        soup = BeautifulSoup(response.text, 'html.parser')
        button = soup.find("a", {"id": "downloadButton"})

        if not button or not button.has_attr("data-scrambled-url"):
            print("[-] لم يتم العثور على الرابط المشفر.")
            if button and button.has_attr('href'):
                 direct_link = button['href']
                 if direct_link and direct_link.startswith('http'):
                     print(f"[✓] تم العثور على الرابط بالطريقة الاحتياطية (href): {direct_link}")
                     return direct_link
            print("[-] فشل العثور على الرابط بأي طريقة.")
            return None

        scrambled_url = button["data-scrambled-url"]
        decoded_url = base64.b64decode(scrambled_url).decode('utf-8')
        print(f"[✓] تم استخراج الرابط: {decoded_url}")
        return decoded_url

    except Exception as e:
        print(f"❌ حدث استثناء أثناء استخراج الرابط: {e}")
        print(traceback.format_exc())
        return None

# دالة لعرض الصفحة الرئيسية
def index(request):
    return render(request, 'extractor_app/index.html')

# دالة لمعالجة طلبات GET
def extract_link_get(request):
    mediafire_url = request.GET.get('mediafire_url')
    if not mediafire_url:
        return JsonResponse({'error': 'الرجاء إرسال رابط MediaFire كمعامل "mediafire_url" في عنوان URL'}, status=400)

    direct_link = get_direct_link(mediafire_url)
    if direct_link:
        return redirect(direct_link)
    else:
        return JsonResponse({'error': 'فشل في استخراج الرابط المباشر'}, status=404)
        
# دالة لمعالجة طلبات POST
def extract_link_post(request):
    if request.method == 'POST':
        mediafire_url = request.POST.get('mediafire_url')
        if not mediafire_url:
            return JsonResponse({'error': 'الرجاء إرسال رابط MediaFire في نموذج الطلب'}, status=400)

        direct_link = get_direct_link(mediafire_url)
        if direct_link:
            return redirect(direct_link)
        else:
            return JsonResponse({'error': 'فشل في استخراج الرابط المباشر'}, status=404)
    return JsonResponse({'error': 'Request method not supported'}, status=405)