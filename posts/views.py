from django.shortcuts import render, HttpResponse, redirect, get_object_or_404
from random import randint
from django.db.models import Q
from django.core.exceptions import PermissionDenied 
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView
from django.views.generic.edit import CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from .models import Post
from .forms import PostForm2, SearchForm 

def home_view(request):
    if request.method == "GET":
        return render(request, "base.html")

def test_view(request):
    return HttpResponse(f"Рвндомное число: {randint(1,1000)}")

def html_view(request):
    if request.method == "GET":
        return render(request, "base.html")
class PostListView(LoginRequiredMixin, ListView):
    model = Post
    template_name = 'posts/posts_list.html'
    context_object_name = 'posts'
    paginate_by = 3

    def get_queryset(self):
        queryset = super().get_queryset()
        query_params = self.request.GET
        self.form = SearchForm(query_params)
        search = query_params.get("search")
        category_id = query_params.get("category_id")
        tags_ids = query_params.getlist("tags_ids")
        ordering = query_params.get("ordering")
        
        if search:
            queryset = queryset.filter(Q(Q(title__icontains=search) | Q(content__icontains=search)))
        if category_id:
            queryset = queryset.filter(category_id=category_id)
        if tags_ids:
            queryset = queryset.filter(tags__id__in=tags_ids).distinct()
        if ordering:
            queryset = queryset.order_by(ordering)
            
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form'] = self.form
        if 'paginator' in context:
            paginator = context['paginator']
            context['max_pages'] = paginator.page_range
        return context
class PostDetailView(LoginRequiredMixin, DetailView):
    model = Post
    template_name = 'posts/post_detail.html'
    context_object_name = 'post'
    pk_url_kwarg = 'post_id'

class PostCreateView(LoginRequiredMixin, CreateView):
    model = Post
    form_class = PostForm2
    template_name = 'posts/post_create.html'
    success_url = reverse_lazy("post_list")

    def form_valid(self, form):
        form.instance.author = self.request.user 
        return super().form_valid(form)

class PostUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Post
    form_class = PostForm2
    template_name = 'posts/post_update.html'
    pk_url_kwarg = 'post_id'
    
    def get_success_url(self):
        return reverse_lazy('post_detail', kwargs={'post_id': self.object.pk})

    def test_func(self):
        post = self.get_object()
        return post.author == self.request.user

class PostDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Post
    template_name = 'posts/post_delete.html'
    success_url = reverse_lazy("post_list")
    pk_url_kwarg = 'post_id'
    
    def test_func(self):
        post = self.get_object()
        return post.author == self.request.user