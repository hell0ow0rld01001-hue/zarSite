from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Q
from django.urls import reverse, reverse_lazy
from django.views.generic import DetailView, FormView, ListView, View
from django.views.generic.detail import SingleObjectMixin
from django.views.generic.edit import CreateView, DeleteView, UpdateView

from .forms import ArticleForm, ArticleUpdateForm, CommentForm
from .models import Articles


class StaffRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_staff


class ArticleListView(ListView):
    model = Articles
    template_name = "article_list.html"
    context_object_name = "articles_list"
    paginate_by = 9

    def get_queryset(self):
        qs = super().get_queryset()
        category = self.request.GET.get("category", "").strip()
        query = self.request.GET.get("q", "").strip()
        if category:
            qs = qs.filter(category=category)
        if query:
            qs = qs.filter(
                Q(title__icontains=query)
                | Q(summary__icontains=query)
                | Q(body__icontains=query)
            )
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["categories"] = Articles.CATEGORY_CHOICES
        context["active_category"] = self.request.GET.get("category", "").strip()
        context["search_query"] = self.request.GET.get("q", "").strip()
        return context


class CommentGet(DetailView):
    model = Articles
    template_name = "article_detail.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["form"] = CommentForm()
        context["related_articles"] = Articles.objects.exclude(pk=self.object.pk)[:3]
        return context


class CommentPost(SingleObjectMixin, FormView):
    model = Articles
    context_object_name = "object"
    form_class = CommentForm
    template_name = "article_detail.html"

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        return super().post(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["related_articles"] = Articles.objects.exclude(pk=self.object.pk)[:3]
        return context

    def form_valid(self, form):
        comment = form.save(commit=False)
        comment.article = self.object
        comment.save()
        messages.success(self.request, "دیدگاه شما با موفقیت ثبت شد.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("article_detail", kwargs={"pk": self.object.pk})


class ArticleDetailView(View):
    def get(self, request, *args, **kwargs):
        return CommentGet.as_view()(request, *args, **kwargs)

    def post(self, request, *args, **kwargs):
        return CommentPost.as_view()(request, *args, **kwargs)


class ArticleCreateView(StaffRequiredMixin, CreateView):
    model = Articles
    form_class = ArticleForm
    template_name = "article_create.html"
    success_url = reverse_lazy("article_list")

    def form_valid(self, form):
        messages.success(self.request, "مطلب جدید با موفقیت منتشر شد.")
        return super().form_valid(form)


class ArticleUpdateView(StaffRequiredMixin, UpdateView):
    model = Articles
    form_class = ArticleUpdateForm
    template_name = "article_edit.html"

    def form_valid(self, form):
        messages.success(self.request, "تغییرات مطلب با موفقیت ذخیره شد.")
        return super().form_valid(form)


class ArticleDeleteView(StaffRequiredMixin, DeleteView):
    model = Articles
    context_object_name = "article"  # Matches {{ article.title }} in template
    template_name = "article_delete.html"
    success_url = reverse_lazy("article_list")

    def form_valid(self, form):
        messages.success(self.request, "مطلب مورد نظر حذف شد.")
        return super().form_valid(form)