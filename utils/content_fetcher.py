"""
وحدة جلب الأخبار والمحتوى من الإنترنت
"""

import requests
from bs4 import BeautifulSoup
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ============ مصادر الأخبار العربية ============
NEWS_SOURCES = {
    "aljazeera": "https://www.aljazeera.net/news",
    "bbc_arabic": "https://www.bbc.com/arabic",
    "sury": "https://www.suryapp.com/news",
}

# ============ جلب أخبار الجزيرة ============
def fetch_aljazeera_news():
    """جلب آخر أخبار الجزيرة"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(NEWS_SOURCES["aljazeera"], headers=headers, timeout=10)
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'lxml')
            headlines = []

            # محاولة استخراج العناوين
            articles = soup.find_all('article')[:5]
            for article in articles:
                title_elem = article.find('h2') or article.find('h3') or article.find('a')
                if title_elem:
                    title = title_elem.get_text(strip=True)
                    if title and len(title) > 10:
                        headlines.append(title)

            return headlines if headlines else None
    except Exception as e:
        logger.error(f"خطأ في جلب أخبار الجزيرة: {e}")
        return None

# ============ جلب ترندات مصر والسعودية ============
def fetch_trends():
    """جلب الترندات والمواضيع الرائجة"""
    # محتوى محدث يومياً (يمكن ربطه بـ API خارجي)
    sample_trends = [
        "🇪🇬 *ترندات مصر*\n• الاقتصاد الرقمي في مصر\n• مشروعات العاصمة الإدارية\n• مهرجان القاهرة السينمائي",

        "🇸🇦 *ترندات السعودية*\n• رؤية 2030 تحقق أهدافها\n• الفعاليات الترفيهية الجديدة\n• السياحة في المناطق",

        "🌍 *ترندات عربية*\n• التحول الرقمي في الخليج\n• ريادات الأعمال النسائية\n• التكنولوجيا والتعليم",
    ]
    return sample_trends

# ============ جلب أخبار الذكاء الاصطناعي ============
def fetch_ai_news():
    """جلب آخر أخبار الذكاء الاصطناعي"""
    sample_ai_news = [
        "🤖 *أخبار الذكاء الاصطناعي*\n\n• OpenAI تطلق GPT-5 بنموذج متقدم\n• Google توسع استخدام Gemini\n• Anthropic تطلق Claude 4\n•Meta تطلق Llama 4 مفتوح المصدر",

        "🧠 *أدوات AI جديدة*\n\n• Suno 4.0 لإبداع الموسيقى\n• Sora لإنشاء الفيديو\n• GPT-4o للأدوات المتعددة\n• Gemini 2.0 للتفكير العميق",

        "💡 *تقنيات اليوم*\n\n• الوكلاء الذكيون (AI Agents) يصبحون حقيقة\n• RAG تقنية检索 المتقدمة\n• Edge AI على الأجهزة المختلفة",
    ]
    return sample_ai_news

# ============ محتوى أخبار يومي ============
def get_daily_news():
    """الحصول على ملخص الأخبار اليومي"""
    news_data = {
        "local": [
            "🏠 *أخبار محلية*\n\n• تستمر الجهود الحكومية في تطوير البنية التحتية\n• إطلاق مبادرات جديدة لدعم ريادة الأعمال\n• تحسن مؤشرات الاقتصاد الكلي",
        ],
        "arab": [
            "🌍 *أخبار عربية*\n\n• القمة العربية تركز على التكامل الاقتصادي\n• مشاريع تنموية جديدة في الوطن العربي\n• التعاون الثقافي بين الدول العربية",
        ],
        "world": [
            "🌐 *أخبار عالمية*\n\n• الأسواق العالمية تشهد استقراراً\n• التطورات التقنية تؤثر على الاقتصاد\n• التحولات الجيوسياسية تواصل تأثيرها",
        ],
    }
    return news_data

# ============ محتوى تقني ============
def get_tech_content():
    """محتوى تقني وأدوات"""
    return [
        "💻 *أدوات تقنية مفيدة*\n\n• Notion - إدارة المشاريع\n• Obsidian - تدوين الملاحظات\n• GitHub - إدارة الأكواد\n• Figma - التصميم التعاوني",

        "🔧 *نصائح تقنية*\n\n• تعلم أساسيات Linux\n• أتقن سطر الأوامر\n• استخدم Git لإدارة الإصدارات\n• راجع أمان تطبيقاتك",

        "🌐 *مستقبل الويب*\n\n• Web3 والتشفير يتجهان للتبني\n• Progressive Web Apps هي المستقبل\n• AI في تطوير الويب\n• بدون كود/low-code solutions",
    ]

# ============ محتوى ريادي ============
def get_entrepreneurial_content():
    """محتوى ريادي ودراسات حالة"""
    return [
        "🚀 *ريادة الأعمال*\n\n• حدد المشكلة التي تحلها بوضوح\n• اعمل MVP بسرعة واختبر\n• استمع لملاحظات العملاء\n• توسع تدريجياً",

        "💰 *نصائح مالية*\n\n• ادخر 20% من دخلك\n• استثمر في نفسك أولاً\n• تعلم الفرق بين الأصول والخصوم\n• 构建 emergency fund",

        "📊 *تحليل السوق*\n\n• افهم جمهورك المستهدف\n• حلل المنافسين\n• ابحث عن الفجوات في السوق\n• اختبر فرضياتك قبل الاستثمار",
    ]
