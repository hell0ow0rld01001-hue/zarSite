from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta

from articles.models import Articles
from catalog.models import Product, Subsidiary
from events.models import Event


class Command(BaseCommand):
    help = "Seeds realistic Zar Industrial Group subsidiaries, products, articles, and events."

    def handle(self, *args, **options):
        subsidiaries_data = [
            {
                "slug": "zarmacaron",
                "name": "زرماکارون",
                "sector": "food",
                "founded_year": "۱۳۸۴",
                "short_summary": "بزرگ‌ترین تولیدکننده و صادرکننده انواع ماکارونی، لازانیا و پاستاهای فراسودمند در ایران",
                "description": "شرکت صنعتی زرماکارون با بهره‌گیری از آرد سمولینای صددرصد خالص و خطوط تولید تمام‌اتوماتیک، پیشگام توسعه فرهنگ مصرف غذای سالم در ایران و منطقه است.",
                "placeholder_key": "brand-zarmacaron",
                "display_order": 1,
            },
            {
                "slug": "zar-flour",
                "name": "آرد زر",
                "sector": "food",
                "founded_year": "۱۳۷۲",
                "short_summary": "پیشتاز تولید آرد سمولینا و انواع آردهای تخصصی نانوایی و صنفی",
                "description": "مجموعه آرد زر با فناوری روز آسیابانی، تأمین‌کننده آرد سمولینا برای صنعت پاستا و انواع آرد نول، ستاره، کامل و سبوس گندم است.",
                "placeholder_key": "brand-zarflour",
                "display_order": 2,
            },
            {
                "slug": "zarkam",
                "name": "زرکام",
                "sector": "food",
                "founded_year": "۱۴۰۱",
                "short_summary": "تولیدکننده میان‌وعده‌های سالم شامل کیک، بیسکویت، ویفر، کراکر و شکلات",
                "description": "زرکام در فصلی نو از صنایع غذایی گروه زر، محصولات کانفکشنری و شیرینی و شکلات را با تمرکز بر طعم اصیل و کیفیت پایدار عرضه می‌کند.",
                "placeholder_key": "brand-zarkam",
                "display_order": 3,
            },
            {
                "slug": "zar-fructose",
                "name": "زرفروکتوز",
                "sector": "refinery",
                "founded_year": "۱۳۹۴",
                "short_summary": "یکی از بزرگ‌ترین پالایشگاه‌های دانش‌بنیان غلات و تولیدکننده مشتقات قندی کشور",
                "description": "زرفروکتوز با فرآوری روزانه هزاران تن غلات، خوراک اولیه و مواد تخصصی ده‌ها واحد صنعتی در صنایع غذایی و دارویی را تأمین می‌کند.",
                "placeholder_key": "brand-zarfructose",
                "display_order": 4,
            },
            {
                "slug": "zar-oil",
                "name": "زر اویل",
                "sector": "food",
                "founded_year": "۱۳۹۴",
                "short_summary": "تولید روغن خالص جوانه ذرت از طریق جداسازی تخصصی غلات",
                "description": "زر اویل با اتکا به پالایشگاه غلات گروه زر و جداسازی تازه جوانه ذرت، روغن خوراکی سالم و باکیفیت را به سفره خانواده‌ها می‌رساند.",
                "placeholder_key": "brand-zaroil",
                "display_order": 5,
            },
            {
                "slug": "zarnegar",
                "name": "زرنگار پخش پایتخت",
                "sector": "logistics",
                "founded_year": "۱۳۹۵",
                "short_summary": "شبکه هوشمند توزیع سراسری و زنجیره تأمین صنایع غذایی",
                "description": "زرنگار پخش پایتخت با ناوگان اختصاصی و زیرساخت‌های فناورانه، توزیع سریع و دقیق محصولات گروه زر در سراسر کشور را بر عهده دارد.",
                "placeholder_key": "brand-zarnegar",
                "display_order": 6,
            },
        ]

        sub_map = {}
        for item in subsidiaries_data:
            obj, _ = Subsidiary.objects.update_or_create(slug=item["slug"], defaults=item)
            sub_map[item["slug"]] = obj

        products_data = [
            {
                "slug": "zar-corn-oil",
                "subsidiary": sub_map["zar-oil"],
                "name": "روغن جوانه ذرت زر اویل",
                "category": "روغن‌های خوراکی",
                "short_description": "روغن خالص جوانه ذرت، غنی از ویتامین E و مناسب پخت‌وپز سالم روزانه",
                "description": "استخراج‌شده از جوانه تازه ذرت در پالایشگاه غلات گروه زر بدون افزودنی‌های مصنوعی.",
                "placeholder_key": "prod-oil",
                "hero_slot": "cabinet_oil",
                "is_featured": True,
                "display_order": 1,
            },
            {
                "slug": "zarmacaron-spaghetti",
                "subsidiary": sub_map["zarmacaron"],
                "name": "پاستا و اسپاگتی سمولینا پلاس",
                "category": "پاستا و ماکارونی",
                "short_description": "تهیه‌شده از صددرصد آرد سمولینا با بافت طلایی و حفظ فرم پس از پخت",
                "description": "پاستای فرمی و رشته‌ای زرماکارون، غنی‌شده با ریزمغذی‌ها و دارای استاندارد صادراتی.",
                "placeholder_key": "prod-pasta",
                "hero_slot": "cabinet_pasta",
                "is_featured": True,
                "display_order": 2,
            },
            {
                "slug": "zar-white-flour",
                "subsidiary": sub_map["zar-flour"],
                "name": "آرد سفید و نول قنادی زر",
                "category": "آردهای تخصصی",
                "short_description": "آرد سفید فوق‌العاده نرم برای پخت انواع کیک، شیرینی و نان‌های فانتزی",
                "description": "تولیدشده با دقیق‌ترین الک‌های آسیابانی و کنترل کیفیت مداوم آزمایشگاهی.",
                "placeholder_key": "prod-flour",
                "hero_slot": "sack_flour",
                "is_featured": True,
                "display_order": 3,
            },
            {
                "slug": "zar-refined-grains",
                "subsidiary": sub_map["zar-fructose"],
                "name": "فرآورده‌ها و غلات پالایش‌شده",
                "category": "مواد اولیه صنعتی",
                "short_description": "تأمین شربت فروکتوز، گلوکز، نشاسته و مشتقات تخصصی غلات",
                "description": "خوراک اولیه استاندارد برای صنایع غذایی، نوشیدنی و قنادی سراسر کشور و بازارهای صادراتی.",
                "placeholder_key": "prod-grains",
                "hero_slot": "sack_grains",
                "is_featured": True,
                "display_order": 4,
            },
            {
                "slug": "zar-semolina-wheat",
                "subsidiary": sub_map["zar-flour"],
                "name": "گندم دوروم و آرد سمولینا",
                "category": "آردهای تخصصی",
                "short_description": "پایه طلایی صنعت پاستا با پروتئین بالا و رنگ طبیعی گندم",
                "description": "فرآوری‌شده از مرغوب‌ترین دانه‌های گندم دوروم با نظارت مرکز پژوهش گروه زر.",
                "placeholder_key": "prod-wheat",
                "hero_slot": "sack_wheat",
                "is_featured": True,
                "display_order": 5,
            },
            {
                "slug": "zarkam-biscuit",
                "subsidiary": sub_map["zarkam"],
                "name": "بیسکویت و ویفر زرکام",
                "category": "شیرینی و میان‌وعده",
                "short_description": "میان‌وعده‌های ترد و خوش‌طعم بر پایه غلات و شکلات مرغوب",
                "description": "تولیدشده در مجتمع کانفکشنری زرکام با تنوع طعمی برای تمام اعضای خانواده.",
                "placeholder_key": "prod-zarkam",
                "hero_slot": "",
                "is_featured": True,
                "display_order": 6,
            },
        ]

        for item in products_data:
            Product.objects.update_or_create(slug=item["slug"], defaults=item)

        if not Articles.objects.exists():
            Articles.objects.bulk_create([
                Articles(
                    title="حضور پرقدرت زرکام و زرفروکتوز در نمایشگاه بین‌المللی شیرینی و شکلات تهران",
                    summary="رونمایی از جدیدترین خطوط تولید محصولات کانفکشنری و فرآورده‌های پالایش غلات در سالن ۴۰.",
                    body="شرکت‌های زرکام و زرفروکتوز از زیرمجموعه‌های گروه صنعتی و پژوهشی زر، با ارائه جدیدترین دستاوردهای تولیدی و دانش‌بنیان در نمایشگاه بین‌المللی تهران میزبان متخصصان، بازرگانان و علاقه‌مندان صنعت غذا بودند.",
                    category="news",
                    author="روابط عمومی گروه زر",
                ),
                Articles(
                    title="نقش آرد سمولینا در کیفیت پاستا و تغذیه سالم خانواده",
                    summary="چرا پاستای تهیه‌شده از گندم دوروم شاخص گلایسمی پایین‌تر و ارزش غذایی بالاتری دارد؟",
                    body="آرد سمولینا که از آسیاب گندم سخت دوروم به دست می‌آید، سرشار از پروتئین و گلوتن باکیفیت است. این ویژگی باعث می‌شود پاستا هنگام پخت فرم خود را حفظ کند و احساس سیری طولانی‌تری ایجاد نماید.",
                    category="culinary",
                    author="مرکز رشد و نوآوری زر",
                ),
                Articles(
                    title="پویش مسئولیت اجتماعی پروانه زر و حمایت از تغذیه کودکان خاص",
                    summary="تولید محصولات فراسودمند و بدون گلوتن با هدف گسترش سبد غذایی سالم برای کودکان PKU.",
                    body="گروه صنعتی زر در راستای تعهد به مسئولیت اجتماعی و بهبود کیفیت زندگی، بخش ویژه‌ای از تحقیقات خود را به فرمولاسیون محصولات رژیمی و تغذیه تخصصی برای کودکان نیازمند رژیم‌های محدود اختصاص داده است.",
                    category="csr",
                    author="واحد مسئولیت اجتماعی",
                ),
            ])

        if not Event.objects.exists():
            Event.objects.create(
                title="همایش سالانه نوآوری در صنایع غذایی و پالایش غلات",
                description="گردهمایی متخصصان صنایع غذایی، پژوهشگران دانشگاهی و فعالان زنجیره تأمین با محوریت تولید پایدار و فناوری‌های نوین فرآوری غلات در مرکز رشد گروه زر.",
                event_date=timezone.now() + timedelta(days=21),
                location="تهران، ساختمان مرکزی گروه صنعتی زر - سالن همایش‌ها",
                is_active=True,
            )

        self.stdout.write(self.style.SUCCESS("Zar Industrial Group sample data seeded successfully."))