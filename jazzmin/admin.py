
from typing import Any
from django.contrib.admin import *
from django_api_admin.options import APIModelAdmin
from django_api_admin.sites import APIAdminSite
from django.template.response import TemplateResponse
import subprocess
from django.urls import path,reverse
from django.utils.html import format_html
from django.utils.dateparse import parse_date,parse_datetime
import json,os
from django.contrib.admin.utils import (
    display_for_field,
    flatten_fieldsets,
    help_text_for_field,
    label_for_field,
    lookup_field,
    quote,
)
from django.contrib.admin.helpers import AdminForm
from django.contrib.admin.templatetags.admin_list import result_list
from django.http.response import JsonResponse,HttpResponseRedirect,HttpResponse
from django.utils.timezone import datetime
#from . import models,options
from django.contrib.auth import models as auth_models
from django.contrib.auth import admin as auth_admin
from django.contrib.auth.base_user import AbstractBaseUser
from django.conf import settings
from .options import BaseReport
from django.shortcuts import render
from django.db.models import Sum,Count
from django.contrib.contenttypes import models as contenttypes_models
from django.contrib.admin import models as admin_models
from .options import fieldset,fieldset_row,fieldset_field,table,th,td,row,col,render_to_pdf,date_format,day_name,month_name,week_name
date_naw = datetime.now().date()
class ModelAdmin(BaseReport):
    
    def model_form(self,request,object_id=None):
        obj = None
        change = False
        if object_id != None:
            obj = self.get_object(request,object_id)
            change = True
        fieldsets = self.get_fieldsets(request, obj)
        ModelForm = self.get_form(
            request, obj, change, fields=flatten_fieldsets(fieldsets)
        )
        return ModelForm(request.POST, request.FILES, instance=obj)
    def admin_form(self,request,object_id=None):
        obj = None
        change = False
        if object_id:
            obj = self.get_object(request,object_id)
            change = True
        fieldsets = self.get_fieldsets(request, obj)
        if change and not self.has_change_permission(request, obj):
            readonly_fields = flatten_fieldsets(fieldsets)
        else:
            readonly_fields = self.get_readonly_fields(request, obj)
        form = self.model_form(request,object_id)
        admin_form = AdminForm(
            form,
            list(fieldsets),
            # Clear prepopulated fields on a view-only form to avoid a crash.
            self.get_prepopulated_fields(request, obj)
            if not change or self.has_change_permission(request, obj)
            else {},
            readonly_fields,
            model_admin=self,
        )
        return admin_form
    is_api_change_form = False

    def get_urls(self):
        my_urls = [
            path("viewer/",self.viewerlist_view,name=f"{self.opts.app_label}_{self.opts.model_name}_viewerlist"),
            path("<int:object_id>/viewer/",self.viewerform_view,name=f"{self.opts.app_label}_{self.opts.model_name}_viewer"),

        ]
        if self.is_api_change_form:
            my_urls += [path("api_change_form/",self.api_change_form,name=f"{self.opts.app_label}_{self.opts.model_name}_api_change_form")]
        return my_urls + super().get_urls()
    
    def api_change_form(self,request):
        data = dict(**json.loads(request.body))

        data = self.api_data_form(request,data)
        return JsonResponse(data=data)
    def api_data_form(self,request,data:dict):
        return data
    
    def changelist_view(self, request, extra_context=None):
        if not self.report_is_model_report:
            self.change_list_template = None or [
                f"{self.admin_site.name}/{self.opts.app_label}/{self.opts.model_name}/change_list.html",
                f"{self.admin_site.name}/{self.opts.app_label}/change_list.html",
                f"{self.admin_site.name}/change_list.html",
                f"change_list.html",
                f"admin/change_list.html",
            ]
        
        extra_context = extra_context or {}
        extra_context.update(
            is_viewer = self.is_viewer
        )
        return super().changelist_view(request, extra_context)
    def viewerlist_view(self, request, extra_context=None):
        self.viewer_list_template = None or [
            f"{self.admin_site.name}/{self.opts.app_label}/{self.opts.model_name}/viewer_list.html",
            f"{self.admin_site.name}/{self.opts.app_label}/viewer_list.html",
            f"{self.admin_site.name}/viewer_list.html",
            f"viewer_list.html",
            f"admin/viewer_list.html",
        ]
        context = self.report_get_context(request,None)
        return TemplateResponse(request,self.viewer_list_template,context)
    
    report_viewer_object_back_url = "../../"
    def viewerform_view(self, request, object_id, form_url = "", extra_context = None):
        
        pdf_viewer_url = render_to_pdf(
                    request, 
                    template_name=None or [
            f"{self.admin_site.name}/{self.opts.app_label}/{self.opts.model_name}/viewer_form.html",
            f"{self.admin_site.name}/{self.opts.app_label}/viewer_form.html",
            f"{self.admin_site.name}/viewer_form.html",
            "admin/viewer_form.html"
        ],
        context =self.report_get_context(request,int(object_id),extra_context),
                    styles = self.report_get_style_list(),
                    pdf_name=self.report_get_pdf_name(request,object_id),
                )
        extra_context = extra_context or {}
        extra_context.update(
            **self.admin_site.each_context(request),
        )
        extra_context.update(
            title = None,
            subtitle = None,
            back_url=self.report_viewer_object_back_url,
        )
        extra_context.update(
            pdf_viewer_url=pdf_viewer_url
        )

        return TemplateResponse(request,"admin/report_viewer_object.html",extra_context)
    report_is_model_report = False
   
    def changeform_view(self, request, object_id = None, form_url = "", extra_context = None):
        extra_context = extra_context or {}
        if self.is_viewer_object:
            extra_context.update(
                show_save_and_viewer = True
            )
     
                    
                

        self.change_form_template = None or [
            f"{self.admin_site.name}/{self.opts.app_label}/{self.opts.model_name}/change_form.html",
            f"{self.admin_site.name}/{self.opts.app_label}/change_form.html",
            f"{self.admin_site.name}/change_form.html",
            f"change_form.html",
            f"admin/change_form.html",

        ]
        if self.report_is_model_report:
            self.change_form_template = "admin/change_form_report.html"
        extra_context = extra_context or {}
        if self.is_api_change_form:
            extra_context.update(
                is_api_change_form = self.is_api_change_form,
                api_change_form_url = reverse(f"{self.admin_site.name}:{self.opts.app_label}_{self.opts.model_name}_api_change_form")
            )
        return super().changeform_view(request, object_id, form_url, extra_context)

    viewer_template = "repoer/viewer.html"
    

    
class ModelApi(APIModelAdmin):
    pass

class ModelView(ModelAdmin):
    pass

class ModelReport(ModelAdmin):
    actions = None
    list_display_links = None
    list_per_page = 1000
    report_is_model_report = True
    is_viewer = True

    def changelist_view(self, request, extra_context=None):
        if not request.method == "POST":
            return HttpResponseRedirect("add/")
        extra_context = extra_context or {}
        
        return self.viewerlist_view(request,extra_context)
    
    
    def changeform_view(self, request, object_id = None, form_url = "", extra_context = None):
        extra_context = extra_context or {}
        extra_context.update(
            title = f"حدد الخيارات المناسبة لإظهار {self.opts.verbose_name_plural}",
            suptitle = f"حدد الخيارات المناسبة لإظهار {self.opts.verbose_name_plural}",
            show_save = False,
            show_save_as_new = False,
            show_save_and_add_another = False,
            show_delete_link = False,
            show_close = False,
        )
        if request.method == "POST":
            if self.model_form(request).is_valid():
                self.data = dict(**self.model_form(request).data)
                extra_context.update(
                    title = None,
                    suptitle = None,
                )
                if "_pdf" in self.data:
                    pdf_viewer_url = render_to_pdf(
                        request, 
                        template_name=None or [
                            f"{self.admin_site.name}/{self.opts.app_label}/{self.opts.model_name}/viewer_list.html",
                            f"{self.admin_site.name}/{self.opts.app_label}/viewer_list.html",
                            f"{self.admin_site.name}/change_list.html",
                            "admin/viewer_list.html"
                        ],
                        context = self.report_get_context(request,None,None),
                        styles = self.report_get_style_list(),
                        pdf_name=self.report_get_pdf_name(request,None),
                    )
                    
                    extra_context.update(
                        **self.admin_site.each_context(request),
                        pdf_viewer_url=pdf_viewer_url,
                        back_url=request.path
                    )
                    return TemplateResponse(request,"admin/report_viewer.html",extra_context)
                elif "_viewer" in self.data:
                    return self.changelist_view(request,extra_context)
                
                elif "_xlsx":
                    return self.report_result_list_xlsx(request)
                
        
        return super().changeform_view(request, object_id, form_url, extra_context )



class AdminSite(AdminSite):
    site_header = "Almalik"
    site_title = "Almalik"
    index_title = "الرئيسية"
    def __init__(self,name):
        super().__init__(name)
        
    def index(self, request, extra_context = None):
        self.index_template = None or [
            f"{self.name}/index.html",
            f"admin/index.html",
        ]
        return super().index(request, extra_context)
    def app_index(self, request, app_label, extra_context = None):
        self.app_index_template = None or [
            f"{self.name}/{app_label}/index.html",
            f"{self.name}/app_index.html",
        ]
        return super().app_index(request, app_label, extra_context)
    
    def login(self, request, extra_context = None):
        
        return super().login(request, extra_context)
    def logout(self, request, extra_context = None):
        return super().logout(request, extra_context)
    def get_app_list(self, request):
        app_list = list(super().get_app_list(request))
        for app in app_list:
            for model in app["models"]:
                model["model_type"] = self.models_types[model["object_name"]]
        return app_list
    models_types = {}
    def register(self, model_or_iterable, admin_class = None, **options):
        model_type = "Admin"
       
        if type(model_or_iterable) == list:
            models_for = model_or_iterable
        else:
            models_for = [model_or_iterable]

        for model in models_for:
            if admin_class:
                if admin_class.__name__[-5:] == "Admin":
                    model_type = "Admin"
                elif admin_class.__name__[-6:] == "Report":
                    model_type = "Report"
                elif admin_class.__name__[-7:] == "Setting":
                    model_type = "Setting"
                elif admin_class.__name__[-4:] == "View":
                    model_type = "View"
            self.models_types[model._meta.object_name] = model_type
        return super().register(model_or_iterable, admin_class, **options)
    def menu_list(self,request):

        return [
            {
                "name":'القائمة الرئيسية',
                "url":reverse(f"view_site:index"),
            },
            {
                "model":"licensing",
            },
            {
                "model":"butcheryopera",
            },
            {
                "model":"initiative",

            },
            {
                "model":"facility",
            },

            {
                "name":"نتائج التقارير",
                "children":[
                    {
                        "model":"dayr",
                    },
                    {
                        "model":"monthr",
                    },
                    {
                        "model":"yearr",
                    },
                    {
                        "model":"licensingr",
                    },
                    
                    {
                        "model":"butcheryoperar",
                    },

                ]
            },

            {
                "name":"المصادقة والإعداد",
                "children":[
                    {
                        "model":"user",
                    },
                    {
                        "model":"group",
                    },
                    {
                        "model":"activity",
                    },
                    {
                        "model":"activitytype",
                    },
                    {
                        "model":"tradename",
                    },
                    {
                        "model":"tradenumber",
                    },
                    {
                        "model":"village",
                    },
                    {
                        "model":"address",
                    },
                    
                ]

            }
        ]
    
    def get_menu_list(self,request):
        menu_list = []
        for menu in self.menu_list(request):
            _menu = {}
            if "children" in menu:
                _menu_children = []
                for child in menu["children"]:
                    _child = {}
                    if "model" in child:
                        model = contenttypes_models.ContentType.objects.get_by_natural_key("rustaq_municipality",child["model"]).model_class()
                        if not "name" in child:
                            _child["name"] = model._meta.verbose_name_plural
                        else:
                            _child["name"] = child["name"]
                        _child["url"] = reverse(f"{self.name}:rustaq_municipality_{model._meta.object_name.lower()}_changelist")

                    else:
                        _child["name"] = child["name"]
                        _child["url"] = child["url"]
                    
                    if "icon" in child:
                        _child["icon"] = child["icon"]
                    else:
                        _child["icon"] = "fas fa-circle"
                    _menu_children += [
                        _child
                    ]
                _menu["children"] = _menu_children
                _menu["name"] = menu["name"]
                if "icon" in menu:
                    _menu["icon"] = menu["icon"]
                else:
                    _menu["icon"] = "fas fa-chevron-circle-right"

            elif "model" in menu:
                model = contenttypes_models.ContentType.objects.get_by_natural_key("rustaq_municipality",menu["model"]).model_class()
                if not "name" in menu:
                    _menu["name"] = model._meta.verbose_name_plural
                else:
                    _menu["name"] = menu["name"]
                _menu["url"] = reverse(f"{self.name}:rustaq_municipality_{model._meta.object_name.lower()}_changelist")

            else:
                _menu["name"] = menu["name"]
                _menu["url"] = menu["url"]
            
            if "icon" in menu:
                _menu["icon"] = menu["icon"]
            else:
                _menu["icon"] = "fas fa-circle"
            menu_list+=[_menu]
        return menu_list
            


            
                
    def each_context(self, request):
        app_list = self.get_app_list(request)
        context = {}

        context.update(
            menu_list=self.get_menu_list(request),
            **super().each_context(request)
        )
        return context
admin_site = AdminSite(name="admin_site")



class ViewSite(AdminSite):


    def index(self, request, extra_context=None):
        extra_context = extra_context or {}

        extra_context.update(
            project_name = "elham_soft"
        )
        return super().index(request, extra_context)
    def each_context(self, request):
        return {
            #"notice_change_list_api_url":reverse(f"api:almalik_noticeuser_changelist"),
            **super().each_context(request)
        }
 
view_site = ViewSite(name="view_site")


class NoneAdmin(ModelAdmin):
    def has_module_permission(self, request):
        return False