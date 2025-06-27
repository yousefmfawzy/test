from jazzmin.admin import *
from . import models

class ModelAdmin(ModelAdmin):
    report_address_list = [
        "محافظة جنوب الباطنة",
        "بلدية جنوب الباطنة",
        "دائرة البلدية بالرستاق",
        "قسم الرقابة والتراخيص الغذائية"
    ]
    #report_logo = "/static/logo_rustaq2.jpg"
    report_logo = os.path.join(settings.STATIC_URL,"logo_rustaq3.png")

class ModelReport(ModelReport,ModelAdmin):
    pass
def limi_models():
    li = []
    for model,label in models.Licensing.LIMITATION_TYPES:
        li += [getattr(models,model)]
    return li
def pro_colors():
    colors = [
        "aquamarine",
        "rgb(148, 16, 16)",
        "rgb(13, 83, 28)",
        "#e6c820",
        "rgb(24, 28, 231)",
        "hsl(108, 80%, 51%)",
        "hsl(249, 81%, 58%)",
        "rgb(153, 179, 38)"
    ]
    return colors
class ViewSite(ViewSite):
    def index(self, request, extra_context=None):
        extra_context = extra_context or {}

        extra_context.update(
            licensing = {
                "count":models.Licensing.objects.count(),
                "url":reverse(f"{self.name}:rustaq_municipality_licensing_changelist"),
                "name":models.Licensing._meta.verbose_name,
            },
            initiative = {
                "count":models.Initiative.objects.count(),
                "url":reverse(f"{self.name}:rustaq_municipality_initiative_changelist"),
                "name":models.Initiative._meta.verbose_name,
            },
            facility = {
                "count":models.Facility.objects.count(),
                "url":reverse(f"{self.name}:rustaq_municipality_facility_changelist"),
                "name":models.Facility._meta.verbose_name,
            },
            tradename = {
                "count":models.TradeName.objects.count(),
                "url":reverse(f"{self.name}:rustaq_municipality_tradename_changelist"),
                "name":models.TradeName._meta.verbose_name
            },
            tradenumber = {
                "count":models.TradeNumber.objects.count(),
                "url":reverse(f"{self.name}:rustaq_municipality_tradenumber_changelist"),
                "name":models.TradeNumber._meta.verbose_name
            },
            users = {
                "count":models.User.objects.count(),
                "url":reverse(f"{self.name}:rustaq_municipality_user_changelist"),
                "name":models.User._meta.verbose_name,
            },
            activitytype = {
                "count":models.ActivityType.objects.count(),
                "url":reverse(f"{self.name}:rustaq_municipality_activitytype_changelist"),
                "name":models.ActivityType._meta.verbose_name
            },
            violation = {
                "count":models.Violation.objects.count(),
                "url":reverse(f"{self.name}:rustaq_municipality_licensing_changelist") + f"?limitation_type=Violation",
                "name":models.Violation._meta.verbose_name,

            },
            complaint = {
                "count":models.Complaint.objects.count(),
                "url":reverse(f"{self.name}:rustaq_municipality_licensing_changelist") + f"?limitation_type=Complaint",
                "name":models.Complaint._meta.verbose_name,

            },
            visit = {
                "count":models.Visit.objects.count(),
                "url":reverse(f"{self.name}:rustaq_municipality_licensing_changelist") + f"?limitation_type=Visit",
                "name":models.Visit._meta.verbose_name,

            },
            damage = {
                "count":models.Damage.objects.count(),
                "url":reverse(f"{self.name}:rustaq_municipality_licensing_changelist") + f"?limitation_type=Damage",
                "name":models.Damage._meta.verbose_name,

            },

            title = "بلدية الرستاق" + " - قسم الرقابة والتراخيص الغذائية",


            charts = {
                "labels":[
                    model._meta.verbose_name_plural for model in limi_models()
                ],
                "datasets":{
                    "data":[
                        model.objects.count() for model in limi_models()
                    ]
                },

                "areaChart":{
                    "labels":[
                        month_name(datetime(date_naw.year,month,1).date()) for month in range(1,13)
                    ],
                    "datasets":[

                        {
                            "label":models.Licensing.PROCEDURES[index_pro][1],
                            "backgroundColor":pro_colors()[index_pro],
                            "data":[
                                models.Licensing.objects.filter( date__year=date_naw.year).filter(
                                    procedure=models.Licensing.PROCEDURES[index_pro][0],
                                    date__month=month,


                                ).count() for month in range(1,13)
                            ]
                        } for index_pro in range(len(models.Licensing.PROCEDURES))
                    ]



                }
            }
        )

        ###################################################
        LogEntry = admin_models.LogEntry.objects.order_by("-action_time")
        if request.user.is_superuser:
            LogEntry = LogEntry.all()
        else:
            LogEntry = LogEntry.filter(user=request.user)
        
        LogEntry = LogEntry[:100]
        extra_context.update(
            LogEntry=LogEntry
        )


        return super().index(request, extra_context)
view_site = ViewSite(name="view_site")


class UserAdmin(ModelAdmin,auth_admin.UserAdmin):

    """fieldsets = [
        (None, {
            "fields": (
                ("first_name","last_name",),
                ("username","password",),
            ),
        }),
        (None, {
            "fields": (
                "groups","user_permissions",
            ),
        }),
    ]"""
    
    list_display = ["username","first_name","last_name","_groups","is_staff",]
    list_editable = ["is_staff"]
    filter_vertical = []
    filter_horizontal = []
    search_fields = ["first_name","last_name","username"]
    list_filter = ["is_staff","groups"]
view_site.register(models.User,UserAdmin)


class GroupAdmin(ModelAdmin):
    def has_delete_permission(self, request, obj = None):
        if not request.user.is_superuser:
            return False
        return super().has_delete_permission(request, obj)
    def has_change_permission(self, request, obj = None):
        if not request.user.is_superuser:
            return False
        return super().has_change_permission(request, obj)
    def has_add_permission(self, request):
        if not request.user.is_superuser:
            return False
        return super().has_add_permission(request)

    list_display = ["name","_permissions"]

    def _permissions(self,obj):
        content = ""
        for per in obj.permissions.all():
            content += row(per.name)
        return format_html(content)
    filter_horizontal = []
    filter_vertical =[]
view_site.register(models.Group,GroupAdmin)

class VillageAdmin(ModelAdmin):
    list_display = ["name"]
    search_fields = ["name"]
view_site.register(models.Village,VillageAdmin)

class AddressAdmin(ModelAdmin):
    list_display = ["name"]
    search_fields = ["name"]
view_site.register(models.Address,AddressAdmin)

class ActivityAdmin(ModelAdmin):
    list_display = ["name","code"]
    search_fields = ["name","code"]
view_site.register(models.Activity,ActivityAdmin)

class ActivityTypeAdmin(ModelAdmin):
    list_display = ["name","number"]
    search_fields = ["name","number"]

view_site.register(models.ActivityType,ActivityTypeAdmin)

class TradeNameAdmin(ModelAdmin):
    list_display = ["name"]
    search_fields = ["name"]

view_site.register(models.TradeName,TradeNameAdmin)

class TradeNumberAdmin(ModelAdmin):
    list_display = ["number",]
    search_fields = ["number"]
view_site.register(models.TradeNumber,TradeNumberAdmin)

class FacilityAdmin(ModelAdmin):
    autocomplete_fields = ["tradename","tradenumber","activitytypes","address","village"]
    list_display = ["tradename","tradenumber","_activitytypes","facilitycategore","village","address","_location","notice","date_last_visit"]
    search_fields = ["tradename__name","tradenumber__number"]
    list_filter = ["facilitycategore",]
    report_fieldsets = [
        fieldset(fieldset_rows=[
            fieldset_row(fields=[
                fieldset_field("_facilitys_count")
            ])
        ])
    ]
    fieldsets = (
        ("بيانات المنشأة التجارية", {
            "fields": (
                ("tradename",),("tradenumber",),("activitytypes",),
                ("facilitycategore",),("address","village"),("location",),"notice",
            ),
        }),
    )

    @display(description="إجمالي: ")
    def _facilitys_count(self,request):
        return self.get_queryset(request).count()
view_site.register(models.Facility,FacilityAdmin)



class LicensingAdmin(ModelAdmin):
    is_viewer = True
    is_viewer_object = True
    list_display = [
        "_id","date","orderstatu","_limitation_type","user","_facility_tradename",
        "_facility_tradenumber","_facility_activitytypes","procedure",
    ]
    list_filter = [
        "procedure","orderstatu",
        "date","id", "facility__tradename__name", "facility__tradenumber__number","limitation_type"
        ]
    search_fields = [
        "procedure","orderstatu",
        "date","id", "facility__tradename__name", "facility__tradenumber__number","limitation_type"
    ]
    def has_add_permission(self, request):
        return False
    def has_change_permission(self, request, obj = None):
        return False

    def changeform_view(self, request, object_id=None, form_url="", extra_context=None):
        obj = models.Licensing.objects.get(id=object_id)
        return HttpResponseRedirect(reverse(f"{self.admin_site.name}:{self.opts.app_label}_{obj.limitation_type.lower()}_change",kwargs={"object_id":obj.id}))
    def viewerform_view(self, request, object_id=None, form_url="", extra_context=None):
        obj = models.Licensing.objects.get(id=object_id)
        return HttpResponseRedirect(reverse(f"{self.admin_site.name}:{self.opts.app_label}_{obj.limitation_type.lower()}_viewer",kwargs={"object_id":obj.id}))


    report_fieldsets = [
        fieldset(fieldset_rows=[
            fieldset_row(fields=[
                fieldset_field("_total")
            ])
        ])
    ]
    @display(description="إجمالي: ")
    def _total(self,request):
        return self.get_queryset(request).count()
    report_is_horizontal = False
    


view_site.register(models.Licensing,LicensingAdmin)

class LicensingParts(ModelAdmin):
    autocomplete_fields = ["facility"]
    is_viewer_object = True
    is_api_change_form = True
    
    def has_module_permission(self, request):
        return False
    def api_data_form(self, request, data):
        data["day_name"]["disabled"] = True
        data["facility_activitytypes"]["disabled"] = True
        data["facility_facilitycategore"]["disabled"] = True
        data["facility_address"]["disabled"] = True

        if data["date"]["value"]:
            date = parse_date(str(data["date"]["value"]))
            data["day_name"]["value"] = day_name(date)
        if data["facility"]["value"]:
            facility = models.Facility.objects.get(id=int(data["facility"]["value"]))
            data["facility_activitytypes"]["value"] = facility._activitytypes
            data["facility_facilitycategore"]["value"] = facility.facilitycategore
            data["facility_address"]["value"] = facility.address.name
        else:
            data["facility_activitytypes"]["value"] = None
            data["facility_facilitycategore"]["value"] = None
            data["facility_address"]["value"] = None
        return super().api_data_form(request, data)

    def changelist_view(self, request, extra_context=None):
        
        return HttpResponseRedirect(reverse(f"{self.admin_site.name}:{self.opts.app_label}_licensing_changelist"))


class VisitView(LicensingParts):

    fieldsets = (
        ("تفاصيل الزيارة", {
            "fields": (
                ("date","day_name",),("facility",),
                ("facility_activitytypes",),("facility_facilitycategore","facility_address",),
                ("procedure","orderstatu",),("detail","notice",),
                ("file",),
            ),
        }),
    )


    report_fieldsets = [
        (None,[
            fieldset_row(fields=[
                fieldset_field("date",width="40%",width_label="10%"),
                fieldset_field("_id",width="40%",width_label="10%")
            ]),
            fieldset_row(fields=[
                fieldset_field("user"),
                fieldset_field(),

            ])
        ]),
        (None,[
            fieldset_row(fields=[
                fieldset_field("_facility_tradename",width="20%",width_label="13%"),
                fieldset_field("_facility_tradenumber",width="20%",width_label="13%"),
                fieldset_field("_facility_activitytypes",width="20%",width_label="14%")
            ]),
            fieldset_row(fields=[
                fieldset_field("_facility_facilitycategore"),
                fieldset_field(),
                fieldset_field(),
            ]),
            fieldset_row(fields=[
                fieldset_field("procedure"),
                fieldset_field("orderstatu"),
                fieldset_field()
            ]),

        ]),
        (None,[
            fieldset_row(fields=[
                fieldset_field("detail",width="90%",width_label="10%"),

            ]),
            fieldset_row(fields=[
                fieldset_field("notice"),

            ]),


        ])

    ]

    report_title = "الزيارات اليومية - تفاصيل الزيارة"

    def report_get_context(self, request, object_id=None, extra_context=None):
        context = {}
        report_get_context = super().report_get_context(request, object_id, extra_context)
        content = ""




        context.update(
            content = format_html(content),

            **report_get_context
        )
        return context

view_site.register(models.Visit,VisitView)


class ViolationView(LicensingParts):

    fieldsets = (
        ("تفاصيل المخالفة", {
            "fields": (
                ("date","day_name",),("facility",),
                ("facility_activitytypes",),("facility_facilitycategore","facility_address",),
                ("procedure","item","orderstatu"),("number","amount_fine"),
                ("detail","notice"),("file",)
            ),
        }),
    )



    report_fieldsets = [
        (None,[
            fieldset_row(fields=[
                fieldset_field("date",width="40%",width_label="10%"),
                fieldset_field("_id",width="40%",width_label="10%")
            ]),
            fieldset_row(fields=[
                fieldset_field("user"),
                fieldset_field("number"),

            ])
        ]),
        (None,[
            fieldset_row(fields=[
                fieldset_field("_facility_tradename",width="20%",width_label="13%"),
                fieldset_field("_facility_tradenumber",width="20%",width_label="13%"),
                fieldset_field("_facility_activitytypes",width="20%",width_label="14%")
            ]),
            fieldset_row(fields=[
                fieldset_field(),
                fieldset_field(),
                fieldset_field()
            ]),
            fieldset_row(fields=[
                fieldset_field("orderstatu"),
                fieldset_field("amount_fine"),
                fieldset_field()
            ]),

        ]),
        (None,[
            fieldset_row(fields=[
                fieldset_field("detail",width="90%",width_label="10%"),

            ]),
            fieldset_row(fields=[
                fieldset_field("notice"),

            ]),
        ])
    ]
    report_title = "المخالفات الصحية - تفاصيل المخالفة"

view_site.register(models.Violation,ViolationView)

class ComplaintView(LicensingParts):

    fieldsets = (
        ("تسجيل الشكاوى والبلاغات", {
            "fields": (
                ("date","day_name",),
                ("complaint_type","phone"),("complaint_side","detail"),
                ("facility",),
                ("facility_activitytypes",),("facility_facilitycategore","facility_address",),
            ),
        }),
        ("ما بعد التقصي والإجراء", {
            "fields": (
                ("procedure","date_end","orderstatu",),("detail_procedure","notice"),"file",

            ),
        }),
    )



    report_fieldsets = [
        (None,[
            fieldset_row(fields=[
                fieldset_field("date",width="40%",width_label="10%"),
                fieldset_field("_id",width="40%",width_label="10%")
            ]),
            fieldset_row(fields=[
                fieldset_field("user"),
                fieldset_field(""),

            ])
        ]),
        (None,[
            fieldset_row(fields=[
                fieldset_field("_facility_tradename",width="20%",width_label="13%"),
                fieldset_field("_facility_tradenumber",width="20%",width_label="13%"),
                fieldset_field("_facility_activitytypes",width="20%",width_label="14%")
            ]),
            fieldset_row(fields=[
                fieldset_field("_facility_village"),
                fieldset_field(),
                fieldset_field("complaint_type")
            ]),
            fieldset_row(fields=[
                fieldset_field("orderstatu"),
                fieldset_field("date_end"),
                fieldset_field()
            ]),
            fieldset_row(fields=[
                fieldset_field("complaint_side"),
                fieldset_field("phone"),
                fieldset_field()
            ]),

        ]),
        (None,[
            fieldset_row(fields=[
                fieldset_field("detail",width="90%",width_label="10%"),

            ]),
            fieldset_row(fields=[
                fieldset_field("notice"),

            ]),
        ])
    ]
    report_title = ""

view_site.register(models.Complaint,ComplaintView)


class DamageMaterialInline(TabularInline):
    model = models.DamageMaterial
    extra = 0
    min_num = 1
    fields = ["material_type","because","total","setting_number","release_number","damage_number"]
class DamageView(LicensingParts):

    fieldsets = (
        ("بيانات المنشأة التجارية", {
            "fields": (
                ("date","day_name",),
                ("facility",),
                ("facility_activitytypes",),("facility_facilitycategore","facility_address",),
            ),
        }),
        ("الإجراء", {
            "fields": (
                ("procedure","orderstatu"),"notice","file",

            ),
        }),
    )



    report_fieldsets = [
        (None,[
            fieldset_row(fields=[
                fieldset_field("date",width="40%",width_label="10%"),
                fieldset_field("_id",width="40%",width_label="10%")
            ]),
            fieldset_row(fields=[
                fieldset_field("user"),
                fieldset_field(),

            ])
        ]),
        (None,[
            fieldset_row(fields=[
                fieldset_field("_facility_tradename",width="20%",width_label="13%"),
                fieldset_field("_facility_tradenumber",width="20%",width_label="13%"),
                fieldset_field("_facility_activitytypes",width="20%",width_label="14%")
            ]),
            fieldset_row(fields=[
                fieldset_field("_facility_address"),
                fieldset_field(),
                fieldset_field()
            ]),
            fieldset_row(fields=[
                fieldset_field("damage_because"),
                fieldset_field(),
                fieldset_field()
            ]),

        ]),

    ]

    #report_title = "محر اتلاف"

    inlines = [DamageMaterialInline]
    report_inline_fieldsets = (
        (None, {
            "fields": (
                "_id","material_type","because","total","setting_number","release_number","damage_number",
            ),
        }),
    )
view_site.register(models.Damage,DamageView)


class FoodSampleMaterialInline(TabularInline):
    model = models.FoodSampleMaterial
    extra = 0
    min_num = 1
    fields = ["foodsamplematerial_type","foodsample_number","product_name","number_units","date_withdrawal","date_submit","material_because","result"]
class FoodSampleView(LicensingParts):

    fieldsets = (
        ("بيانات المنشأة التجارية", {
            "fields": (
                ("date","day_name"),
                ("facility",),
                ("facility_activitytypes",),("facility_facilitycategore","facility_address",),
            ),
        }),
        ("الإجراء", {
            "fields": (
                ("procedure","orderstatu"),"notice",

            ),
        }),
    )



    report_fieldsets = [
        (None,[
            fieldset_row(fields=[
                fieldset_field("date",width="40%",width_label="10%"),
                fieldset_field("_id",width="40%",width_label="10%")
            ]),
            fieldset_row(fields=[
                fieldset_field("user"),
                fieldset_field(),

            ])
        ]),
        (None,[
            fieldset_row(fields=[
                fieldset_field("_facility_tradename",width="20%",width_label="13%"),
                fieldset_field("_facility_tradenumber",width="20%",width_label="13%"),
                fieldset_field("_facility_activitytypes",width="20%",width_label="14%")
            ]),
            fieldset_row(fields=[
                fieldset_field("_facility_village"),
                fieldset_field(),
                fieldset_field()
            ]),
            fieldset_row(fields=[
                fieldset_field(),
                fieldset_field("orderstatu"),
                fieldset_field()
            ]),

        ]),

    ]

    #report_title = "عينات الأغذية"
    inlines = [FoodSampleMaterialInline]
    report_inline_fieldsets = (
        (None, {
            "fields": (
                "foodsamplematerial_type","foodsample_number","product_name","number_units",
                "date_withdrawal","date_submit","material_because","result",
            ),
        }),
    )
view_site.register(models.FoodSample,FoodSampleView)


class WaterSampleMaterialInline(TabularInline):
    model = models.WaterSampleMaterial
    extra = 0
    min_num = 1
    fields = ["watersamplematerial_type","watersample_number","brand_name",
              "capacity","number_units","date_withdrawal","date_submit","material_because","result"]

class WaterSampleView(LicensingParts):
    fieldsets = (
        ("بيانات المنشأة التجارية", {
            "fields": (
                ("date","day_name",),
                ("facility",),
                ("facility_activitytypes",),("facility_facilitycategore","facility_address",),
            ),
        }),
        ("الإجراء", {
            "fields": (
                ("procedure","orderstatu"),"notice",

            ),
        }),
    )
    report_fieldsets = [
        (None,[
            fieldset_row(fields=[
                fieldset_field("date",width="40%",width_label="10%"),
                fieldset_field("_id",width="40%",width_label="10%")
            ]),
            fieldset_row(fields=[
                fieldset_field("user"),
                fieldset_field(),

            ])
        ]),
        (None,[
            fieldset_row(fields=[
                fieldset_field("_facility_tradename",width="20%",width_label="13%"),
                fieldset_field("_facility_tradenumber",width="20%",width_label="13%"),
                fieldset_field("_facility_activitytypes",width="20%",width_label="14%")
            ]),
            fieldset_row(fields=[
                fieldset_field("_facility_village"),
                fieldset_field(),
                fieldset_field()
            ]),
            fieldset_row(fields=[
                fieldset_field(),
                fieldset_field("orderstatu"),
                fieldset_field()
            ]),

        ]),

    ]

    #report_title = "عينات المياه"

    report_inline_fieldsets = (
        (None, {
            "fields": (
                "watersamplematerial_type","watersample_number","brand_name","capacity","number_units",
                "date_withdrawal","date_submit","material_because","result",
            ),
        }),
    )


    inlines = [WaterSampleMaterialInline]
view_site.register(models.WaterSample,WaterSampleView)


class InitiativeAdmin(ModelAdmin):
    is_viewer_object = True
    fieldsets = (
        ("تفاصيل المبادرة", {
            "fields": (
                ("date","day_name"),("address","initiative_type"),
                ("initiative_side","initiative_side_phone"),("detail","notice"),("qaim_name","orderstatu"),"file"
            ),
        }),
    )

    #is_viewer = True
    list_display = [
        "date","address","initiative_type","detail","initiative_side","initiative_side_phone","qaim_name","orderstatu","notice"
    ]
    is_api_change_form = True
    def api_data_form(self, request, data):
        data["day_name"]["disabled"] = True
        if data["date"]["value"]:
            date = parse_date(str(data["date"]["value"]))
            data["day_name"]["value"] = day_name(date)
        return super().api_data_form(request, data)
    report_fieldsets = [
        (None,[
            fieldset_row(fields=[
                fieldset_field("date",width="40%",width_label="10%"),
                fieldset_field("_day_name",width="40%",width_label="10%")
            ]),

        ]),
        (None,[
            fieldset_row(fields=[
                fieldset_field("address",width="20%",width_label="13%"),
                fieldset_field("initiative_type",width="20%",width_label="13%"),
                fieldset_field("detail",width="20%",width_label="14%")
            ]),
            fieldset_row(fields=[
                fieldset_field("initiative_side",width="20%",width_label="13%"),
                fieldset_field("qaim_name",width="20%",width_label="13%"),
                fieldset_field("orderstatu",width="20%",width_label="14%")
            ]),


        ]),
        (None,[
            fieldset_row(fields=[
                fieldset_field("notice",width="20%",width_label="13%"),
            ]),
        ])
    ]
    #report_title = "التوعية والمادرات - تفاصيل المادرة"

view_site.register(models.Initiative,InitiativeAdmin)




class ButcheryOperaAdmin(ModelAdmin):
    report_fieldsets = [
        (None,[
            fieldset_row(fields=[
                fieldset_field("date",width="40%",width_label="10%"),
                fieldset_field("",width="40%",width_label="10%")
            ]),

        ]),

    ]
    is_viewer = True
    fieldsets = (
        (None, {
            "fields": (
                ("date","beneficial"),
            ),
        }),
        ("قسم المذبوحات", {
            "fields": (
                ("salughter_beautys","salughter_cows","salughter_sheeps","salughter_livestocks"),
            ),
        }),
        ("قسم الإتلاف الكلي", {
            "fields": (
                ("damagetotal_beautys","damagetotal_cows","damagetotal_sheeps","damagetotal_livestocks"),
            ),
        }),
        ("قسم الإتلاف الجزئي", {
            "fields": (
                ("damagepartial_beautys","damagepartial_cows","damagepartial_sheeps","damagepartial_livestocks"),
            ),
        }),
    )

    report_list_display = [
        "user","beneficial","_date",
        "salughter_beautys","salughter_cows","salughter_sheeps","salughter_livestocks","salughter_total",
        "damagetotal_beautys","damagetotal_cows","damagetotal_sheeps","damagetotal_livestocks","damagetotal_total",
        "damagepartial_beautys","damagepartial_cows","damagepartial_sheeps","damagepartial_livestocks","damagepartial_total",
        "damage_total",

    ]
    list_display = [
        "user","beneficial","_date",
        "salughter_total",
        "damagetotal_total",
        "damagepartial_total",
        "damage_total",
    ]

    @display(description="date")
    def date_gte(self,request):
        return ""
    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        return queryset
    def report_result_list_html(self,request):
        cl = self.get_changelist_instance(request)
        cl.formset = None
        cl.list_display = self.report_get_list_display(request)
        cl.show_admin_actions = False

        _result_list = result_list(cl)

        _ths = [

            [
                th(content="المفتش",rowspan=3),
                th(content="المستفيد",rowspan=3),
                th(content="التاريخ",rowspan=3),
                th(content="قسم المذبوحات",colspan=5),
                th(content="قسم الإتلافات",colspan=11),

            ],
            [
                th(content="جمال",rowspan=2),
                th(content="أبقار",rowspan=2),
                th(content="خراف",rowspan=2),
                th(content="أغنام",rowspan=2),
                th(content="إجمالي المذبوحات",rowspan=2),
                th(content="الإتلاف الكلي",colspan=5),
                th(content="الإتلاف الجزئي",colspan=5),
                th(content="إجمالي الإتلافات" + " (كجم)",rowspan=2),



            ],
            [

                th(content="جمال"),
                th(content="أبقار"),
                th(content="خراف"),
                th(content="أغنام"),
                th(content="إجمالي الإتلافات الكلي"),
                th(content="جمال"),
                th(content="أبقار"),
                th(content="خراف"),
                th(content="أغنام"),
                th(content="إجمالي الإتلافات الجزئي"),

            ],
        ]
        content = row(table(th_lists=_ths,td_lists=_result_list["results"]),classes=" mt-2")
        return format_html(content)
    report_title = "إحصائية بعدد المذبوحات في مسلخ دائرة البلدية بالرستاق خلال الفترة"
    report_is_horizontal = False


view_site.register(models.ButcheryOpera,ButcheryOperaAdmin)


class ReportsBase(ModelReport):
    fieldsets = (
        ("حدد الفترة", {
            "fields": (
                ("date_gte","date_lte"),
            ),
        }),
    )
    report_list_display = [
        "day_name","date","_visits","_violations","_procedure_taogih",
        "_damage_totals","_damage_numbers","_licensing_closes","_licensing_htorah_ali",
        "_licensing_htorah_mtost",'_licensing_closed',
        ]
    def report_result_list_headers(self,request):
        return [
            "اليوم","التاريخ","عدد الزيارات","عدد المخالفات","عدد التوجيهات",
            "كمية المادة المتلفة (كجم)", "عدد المادة المتلفة", "عدد المنشآت المغلقة أثناء الزيارة",
            "عدد المنشآت عالية الخطورة", "عدد المنشآت متوسطة الخطورة", "عدد الغلق",
        ]
    
    def _visits(self,obj):
        return models.Visit.objects.filter(date=obj.get("date")).count()
    def _violations(self,obj):
        return models.Violation.objects.filter(date=obj.get("date")).count()
    def _procedure_taogih(self,obj):
        return models.Licensing.objects.filter(date=obj.get("date")).filter(procedure="توجيه").count()
    def _damage_totals(self,obj):
        DamageMaterial = models.DamageMaterial.objects.filter(damage__date=obj.get("date"))
        return DamageMaterial.aggregate(total_total=Sum("total",default=0))["total_total"]
    def _damage_numbers(self,obj):
        DamageMaterial = models.DamageMaterial.objects.filter(damage__date=obj.get("date"))
        return DamageMaterial.aggregate(damage_number_total=Sum("damage_number",default=0))["damage_number_total"]
    def _licensing_closes(self,obj):
        Licensing = models.Licensing.objects.filter(date=obj.get("date"))
        return Licensing.filter(procedure="مغلق أثناء الزيارة").count()
    def _licensing_htorah_ali(self,obj):
        Licensing = models.Licensing.objects.filter(date=obj.get("date"))
        return Licensing.filter(facility__facilitycategore="عالي الخطورة").count()
    def _licensing_htorah_mtost(self,obj):
        Licensing = models.Licensing.objects.filter(date=obj.get("date"))
        return Licensing.filter(facility__facilitycategore="متوسط الخطورة").count()
    def _licensing_closed(self,obj):
        Licensing = models.Licensing.objects.filter(date=obj.get("date"))
        return Licensing.filter(procedure="غلق المنشأة").count()
    
    report_fieldsets = [
        fieldset(fieldset_rows=[
            fieldset_row(fields=[
                fieldset_field("date_gte",width="35%",width_label="15%"),
                fieldset_field("date_lte",width="35%",width_label="15%"),
            ]),
        ]),
    ]
class DayReport(ReportsBase):

    def report_get_queryset(self,request):
        date_gte = parse_date(str(self.data["date_gte"][0]))
        date_lte = parse_date(str(self.data["date_lte"][0]))
        queryset = []
        for day in range(date_gte.toordinal(),date_lte.toordinal()+1):
            date = datetime.fromordinal(day).date()
            queryset+=[{
                        "date":date,
                        "day_name":day_name(date),
                    }]
        return queryset   
    
view_site.register(models.DayR,DayReport)



class MonthReport(ReportsBase):
    report_list_display = [
        "week_name","date_gte","date_lte","_visits","_violations","_procedure_taogih",
        "_damage_totals","_damage_numbers","_licensing_closes","_licensing_htorah_ali",
        "_licensing_htorah_mtost",'_licensing_closed',
        ]
    def report_result_list_headers(self,request):
        return [
            "الاسبوع","من","الى","عدد الزيارات","عدد المخالفات","عدد التوجيهات",
            "كمية المادة المتلفة (كجم)", "عدد المادة المتلفة", "عدد المنشآت المغلقة أثناء الزيارة",
            "عدد المنشآت عالية الخطورة", "عدد المنشآت متوسطة الخطورة", "عدد الغلق",
        ]
    
    def _visits(self,obj):
        return models.Visit.objects.filter(date__gte=obj.get("date_gte"),date__lte=obj.get("date_lte")).count()
    def _violations(self,obj):
        return models.Violation.objects.filter(date__gte=obj.get("date_gte"),date__lte=obj.get("date_lte")).count()
    def _procedure_taogih(self,obj):
        return models.Licensing.objects.filter(date__gte=obj.get("date_gte"),date__lte=obj.get("date_lte")).filter(procedure="توجيه").count()
    def _damage_totals(self,obj):
        DamageMaterial = models.DamageMaterial.objects.filter(damage__date__gte=obj.get("date_gte"),damage__date__lte=obj.get("date_lte"))
        return DamageMaterial.aggregate(total_total=Sum("total",default=0))["total_total"]
    def _damage_numbers(self,obj):
        DamageMaterial = models.DamageMaterial.objects.filter(damage__date__gte=obj.get("date_gte"),damage__date__lte=obj.get("date_lte"))
        return DamageMaterial.aggregate(damage_number_total=Sum("damage_number",default=0))["damage_number_total"]
    def _licensing_closes(self,obj):
        Licensing = models.Licensing.objects.filter(date__gte=obj.get("date_gte"),date__lte=obj.get("date_lte"))
        return Licensing.filter(procedure="مغلق أثناء الزيارة").count()
    def _licensing_htorah_ali(self,obj):
        Licensing = models.Licensing.objects.filter(date__gte=obj.get("date_gte"),date__lte=obj.get("date_lte"))
        return Licensing.filter(facility__facilitycategore="عالي الخطورة").count()
    def _licensing_htorah_mtost(self,obj):
        Licensing = models.Licensing.objects.filter(date__gte=obj.get("date_gte"),date__lte=obj.get("date_lte"))
        return Licensing.filter(facility__facilitycategore="متوسط الخطورة").count()
    def _licensing_closed(self,obj):
        Licensing = models.Licensing.objects.filter(date__gte=obj.get("date_gte"),date__lte=obj.get("date_lte"))
        return Licensing.filter(procedure="غلق المنشأة").count()
    
    
    def report_get_queryset(self,request):
        date_gte = parse_date(str(self.data["date_gte"][0]))
        date_lte = parse_date(str(self.data["date_lte"][0]))        
        months_data = {}
        week_month_number = 0
        for day in range(date_gte.toordinal(),date_lte.toordinal()+1):
            date = datetime.fromordinal(day).date()
            if not date.year in months_data:
                months_data[date.year] = {
                }
            if not date.month in months_data[date.year]:
                months_data[date.year][date.month]={

                }
                week_month_number = 1
            if not week_month_number in months_data[date.year][date.month]:
                months_data[date.year][date.month][week_month_number] = {
                    "date_gte":None,
                    "date_lte":None,
                    "week_name":"",
                }
            if not months_data[date.year][date.month][week_month_number]["date_gte"]:
                months_data[date.year][date.month][week_month_number]["date_gte"] = date
            months_data[date.year][date.month][week_month_number]["date_lte"] = date
            months_data[date.year][date.month][week_month_number]["week_name"] = None

            if date.weekday() == 5:
                week_month_number += 1
        
        queryset = []
        for year_key,months in months_data.items():
            for month_key,weeks in months.items():
                for week_key,week_dict in weeks.items():
                    queryset += [{
                        "year":year_key,
                        "month":month_key,
                        "month_name":month_name(date),
                        "week":week_key,
                        "week_name":week_name(week_key),
                        "date_gte":week_dict["date_gte"],
                        "date_lte":week_dict["date_lte"],
                    }]
        return queryset
    
    
view_site.register(models.MonthR,MonthReport)



class YearReport(ReportsBase):
    report_list_display = [
        "month_name","_visits","_violations","_procedure_taogih",
        "_damage_totals","_damage_numbers","_licensing_closes","_licensing_htorah_ali",
        "_licensing_htorah_mtost",'_licensing_closed',
        ]
    def report_result_list_headers(self,request):
        return [
            "الشهر","عدد الزيارات","عدد المخالفات","عدد التوجيهات",
            "كمية المادة المتلفة (كجم)", "عدد المادة المتلفة", "عدد المنشآت المغلقة أثناء الزيارة",
            "عدد المنشآت عالية الخطورة", "عدد المنشآت متوسطة الخطورة", "عدد الغلق",
        ]

    def report_get_queryset(self, request):
        date_gte = parse_date(str(self.data["date_gte"][0]))
        date_lte = parse_date(str(self.data["date_lte"][0]))
        queryset = []
        month = 0
        for day in range(date_gte.toordinal(),date_lte.toordinal()+1):
            date = datetime.fromordinal(day).date()
            if not month == date.month:
                queryset+=[{
                    "year":date.year,
                    "month":date.month,
                    "month_name":month_name(date),
                    "date":date,
                }]
                month = date.month 
        return queryset
      
    def report_result_list_results(self, request):

        return super().report_result_list_results(request)
    
    def _visits(self,obj):
        return models.Visit.objects.filter(date__year=obj.get("year"),date__month=obj.get("month")).count()
    def _violations(self,obj):
        return models.Violation.objects.filter(date__year=obj.get("year"),date__month=obj.get("month")).count()
    def _procedure_taogih(self,obj):
        return models.Licensing.objects.filter(date__year=obj.get("year"),date__month=obj.get("month")).filter(procedure="توجيه").count()
    def _damage_totals(self,obj):
        DamageMaterial = models.DamageMaterial.objects.filter(damage__date__year=obj.get("year"),damage__date__month=obj.get("month"))
        return DamageMaterial.aggregate(total_total=Sum("total",default=0))["total_total"]
    def _damage_numbers(self,obj):
        DamageMaterial = models.DamageMaterial.objects.filter(damage__date__year=obj.get("year"),damage__date__month=obj.get("month"))
        return DamageMaterial.aggregate(damage_number_total=Sum("damage_number",default=0))["damage_number_total"]
    def _licensing_closes(self,obj):
        Licensing = models.Licensing.objects.filter(date__year=obj.get("year"),date__month=obj.get("month"))
        return Licensing.filter(procedure="مغلق أثناء الزيارة").count()
    def _licensing_htorah_ali(self,obj):
        Licensing = models.Licensing.objects.filter(date__year=obj.get("year"),date__month=obj.get("month"))
        return Licensing.filter(facility__facilitycategore="عالي الخطورة").count()
    def _licensing_htorah_mtost(self,obj):
        Licensing = models.Licensing.objects.filter(date__year=obj.get("year"),date__month=obj.get("month"))
        return Licensing.filter(facility__facilitycategore="متوسط الخطورة").count()
    def _licensing_closed(self,obj):
        Licensing = models.Licensing.objects.filter(date__year=obj.get("year"),date__month=obj.get("month"))
        return Licensing.filter(procedure="غلق المنشأة").count()
    
   
    def report_get___context(self, request, object_id=None, extra_context=None):
        date_gte = parse_date(str(self.data["date_gte"][0]))
        date_lte = parse_date(str(self.data["date_lte"][0]))



        year_style_1="background-color: rgb(160, 235, 235);"
        year_style_2="background-color: rgb(226, 203, 140);"
        year_style = year_style_2
        years_data = {}
        for day in range(date_gte.toordinal(),date_lte.toordinal()+1):
            date = datetime.fromordinal(day).date()
            if not date.year in years_data:
                years_data[date.year] = {
                }
            if not date.month in years_data[date.year]:
                years_data[date.year][date.month]={
                    "month_name":month_name(date),
                    "data":[
                        0,
                        0,
                        0, #التوجيهلت
                        0,
                        0,
                        0,
                        0,
                        0,
                        0,
                    ]
                }

            Visit = models.Visit.objects.filter(date=date)
            DamageMaterial = models.DamageMaterial.objects.filter(damage__date=date)
            Licensing = models.Licensing.objects.filter(date=date)
            result = [
                Visit.count(),
                models.Violation.objects.filter(date=date).count(),
                Licensing.filter(procedure="توجيه").count(),
                DamageMaterial.aggregate(total_total=Sum("total",default=0))["total_total"],
                DamageMaterial.aggregate(damage_number_total=Sum("damage_number",default=0))["damage_number_total"],
                Licensing.filter(procedure="مغلق أثناء الزيارة").count(),
                Licensing.filter(facility__facilitycategore="عالي الخطورة").count(),
                Licensing.filter(facility__facilitycategore="متوسط الخطورة").count(),
                Licensing.filter(procedure="غلق المنشأة").count(),
            ]

            for i_res in range(len(result)):
                years_data[date.year][date.month]["data"][i_res] += result[i_res]
        content = ""
        result_headers = [
            th("الشهر"),
            th("عدد الزيارات"),
            th("عدد المخالفات"),
            th("عدد التوجيهات"),
            th("كمية المادة المتلفة (كجم)"),
            th("عدد المادة المتلفة"),
            th("عدد المنشآت المغلقة أثناء الزيارة"),
            th("عدد المنشآت عالية الخطورة"),
            th("عدد المنشآت متوسطة الخطورة"),
            th("عدد الغلق"),
        ]
        for year, months in years_data.items():
            _tds_months_year = []
            _total_months = [0,0,0,0,0,0,0,0,0]

            for month, month_values in months.items():
                _tds_month = [td(month_values["month_name"])]
                for i_td_month in range(len(month_values["data"])):
                    _tds_month += [
                        td(month_values["data"][i_td_month])
                    ]
                    _total_months[i_td_month] += month_values["data"][i_td_month]
                _tds_months_year += [_tds_month]
            _tds_months_year += [[td("المجموع: ")] + [td(to) for to in _total_months]]

            _result_headers = [
                [th(f"{year}",colspan=len(result_headers))],
                result_headers,
            ]
            content += row(table(th_lists=_result_headers,td_lists=_tds_months_year),classes=" mb-2 ")






        extra_context = extra_context or {}
        extra_context.update(

            report_result_list_html = format_html(content)
        )
        return super().report_get_context(request, object_id, extra_context)
view_site.register(models.YearR,YearReport)


class LicensingReport(ModelReport):
    report_is_horizontal = False
    fieldsets = (
        (None, {
            "fields": (
                ("date_gte","date_lte"),
                ("activitytypes","facilitys"),
                ("limitation_type","users"),
                ("procedure","orderstatu")
            ),
        }),
    )
    autocomplete_fields = ["activitytypes","facilitys","users"]
    def report_get_queryset(self, request):
        date_gte = parse_date(str(self.data["date_gte"][0]))
        date_lte = parse_date(str(self.data["date_lte"][0]))
        queryset = models.Licensing.objects.filter(
            date__gte=date_gte,
            date__lte=date_lte,
        )
      
        limitation_type = self.data["limitation_type"][0]
        procedure = self.data["procedure"][0]
        orderstatu = self.data["orderstatu"][0]

        if "users" in self.data:
            queryset = queryset.filter(user__in=self.data["users"])
        if "activitytypes" in self.data:
            queryset = queryset.filter()
        if "facilitys" in self.data:
            queryset = queryset.filter(facility__in=self.data["facilitys"])
        
        if limitation_type:
            queryset = queryset.filter(limitation_type=limitation_type)
        if procedure:
            queryset = queryset.filter(procedure=procedure)
        if orderstatu:
            queryset = queryset.filter(orderstatu=orderstatu)

        return queryset
    
    def report_result_list_headers(self, request):
        return [
            "التاريخ","اليوم","رقم التقرير","المستخدم",
            "الاسم التجاري للمنشأة","رقم السجل التجاري","نوع النشاط التجاري","تصنيف النشاط التجاري",
            "الإجراء","نوع القيد","حالة الطلب"
        ]
    def report_result_list_html(self, request):
        content = ""
        content += row(table(
            th_lists=[[]],
            td_lists=[[]],
        ))
        content += super().report_result_list_html(request)
        return format_html(content)
    def report_get_list_display(self, request):
        list_display = [
            "date","_day_name","_id","user",
            "_facility_tradename","_facility_tradenumber","_facility_activitytypes","_facility_facilitycategore",
            "procedure","_limitation_type","orderstatu",
        ]
        return list_display
    
    report_fieldsets = [
        fieldset(fieldset_rows=[
            fieldset_row(fields=[
                fieldset_field("date_gte"),
                fieldset_field("date_lte"),
                fieldset_field("_counts"),
            ]),
        ]),
        fieldset(fieldset_rows=[
            fieldset_row(fields=[
                fieldset_field("activitytypes"),
                fieldset_field("facilitys"),
                fieldset_field("users"),
            ]),
        ]),
        fieldset(fieldset_rows=[
            fieldset_row(fields=[
                fieldset_field("procedure"),
                fieldset_field("orderstatu"),
                fieldset_field("limitation_type"),
            ]),
        ])
    ]

    @display(description="إجمالي")
    def _counts(self,request):
        return self.report_get_queryset(request).count()


    

view_site.register(models.LicensingR,LicensingReport)

class ButcheryOperaReport(ModelReport):
    report_is_horizontal = False
    fieldsets = (
        (None, {
            "fields": (
                ("date_gte","date_lte"),
            ),
        }),
    )
    def report_get_queryset(self, request):
        date_gte = parse_date(str(self.data["date_gte"][0]))
        date_lte = parse_date(str(self.data["date_lte"][0]))
        queryset = models.ButcheryOpera.objects.filter(
            date__gte=date_gte,
            date__lte=date_lte,
        )
        return queryset
    
    def report_result_list_headers(self, request):
        return [i for i in range(19)]
    def report_result_list_headers_html(self, request):
        return [

            [
                th(content="المفتش",rowspan=3),
                th(content="المستفيد",rowspan=3),
                th(content="التاريخ",rowspan=3),
                th(content="قسم المذبوحات",colspan=5),
                th(content="قسم الإتلافات",colspan=11),

            ],
            [
                th(content="جمال",rowspan=2),
                th(content="أبقار",rowspan=2),
                th(content="خراف",rowspan=2),
                th(content="أغنام",rowspan=2),
                th(content="إجمالي المذبوحات",rowspan=2),
                th(content="الإتلاف الكلي",colspan=5),
                th(content="الإتلاف الجزئي",colspan=5),
                th(content="إجمالي الإتلافات" + " (كجم)",rowspan=2),



            ],
            [

                th(content="جمال"),
                th(content="أبقار"),
                th(content="خراف"),
                th(content="أغنام"),
                th(content="إجمالي الإتلافات الكلي"),
                th(content="جمال"),
                th(content="أبقار"),
                th(content="خراف"),
                th(content="أغنام"),
                th(content="إجمالي الإتلافات الجزئي"),

            ],
        ]
    def report_get_list_display(self, request):
        list_display = [
            "user","beneficial","date",
            "salughter_beautys","salughter_cows","salughter_sheeps","salughter_livestocks","salughter_total",
            "damagetotal_beautys","damagetotal_cows","damagetotal_sheeps","damagetotal_livestocks","damagetotal_total",
            "damagepartial_beautys","damagepartial_cows","damagepartial_sheeps","damagepartial_livestocks","damagepartial_total",
            "damage_total",
        ]
        return list_display
    
    report_fieldsets = [
        fieldset(fieldset_rows=[
            fieldset_row(fields=[
                fieldset_field("date_gte"),
                fieldset_field("date_lte"),
            ]),
        ]),
        fieldset(fieldset_rows=[
            fieldset_row(fields=[
                fieldset_field("_counts"),
            ]),
        ]),
    ]
    @display(description="إجمالي")
    def _counts(self,request):
        return self.report_get_queryset(request).count()
view_site.register(models.ButcheryOperaR,ButcheryOperaReport)

#from . import tests

#tests.activity_emport()
#tests.activitytypes_emport()
