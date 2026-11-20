from django import forms
from .models import Articles, Comment


class ArticleForm(forms.ModelForm):
    class Meta:
        model = Articles
        fields = ("title", "category", "summary", "body", "author", "cover_image")
        labels = {
            "title": "عنوان خبر یا مقاله",
            "category": "دسته‌بندی",
            "summary": "چکیده (نمایش در لیست)",
            "body": "متن کامل",
            "author": "نام نویسنده یا واحد منتشرکننده",
            "cover_image": "تصویر شاخص (اختیاری)",
        }
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "عنوان مطلب را وارد کنید..."}),
            "summary": forms.TextInput(attrs={"placeholder": "یک تا دو جمله کوتاه درباره این مطلب..."}),
            "body": forms.Textarea(attrs={"rows": 10, "placeholder": "متن کامل خبر یا مقاله..."}),
            "author": forms.TextInput(attrs={"placeholder": "مثلاً: روابط عمومی گروه زر"}),
        }


class ArticleUpdateForm(forms.ModelForm):
    class Meta:
        model = Articles
        fields = ("title", "category", "summary", "body", "cover_image")
        labels = {
            "title": "عنوان خبر یا مقاله",
            "category": "دسته‌بندی",
            "summary": "چکیده",
            "body": "متن کامل",
            "cover_image": "تصویر شاخص",
        }
        widgets = {
            "body": forms.Textarea(attrs={"rows": 10}),
        }


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ("author", "comment")
        labels = {
            "author": "نام و نام خانوادگی",
            "comment": "دیدگاه شما",
        }
        widgets = {
            "author": forms.TextInput(attrs={"placeholder": "نام خود را وارد کنید"}),
            "comment": forms.Textarea(attrs={"rows": 3, "placeholder": "دیدگاه خود را بنویسید..."}),
        }