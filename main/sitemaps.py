# main/sitemaps.py
from django.contrib.sitemaps import Sitemap
from django.urls import reverse
from .models import Application

class StaticViewSitemap(Sitemap):
    priority = 0.5
    changefreq = 'daily'
    
    def items(self):
        return ['index', 'login', 'register']
    
    def location(self, item):
        return reverse(item)

class ApplicationSitemap(Sitemap):
    changefreq = 'weekly'
    priority = 0.7
    
    def items(self):
        return Application.objects.all()
    
    def lastmod(self, obj):
        return obj.created_at