from django.apps import AppConfig


class RustaqMunicipalityConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'rustaq_municipality'
    verbose_name = "بلدية الرستاق"
    """def ready(self):
        from django.contrib.auth import models as auth_models
        from . import models
        
        models.Group.objects.get_or_create(
            name="Inspector",
        )[0].permissions.set(auth_models.Permission.objects.filter(codename__in=[
            "view_licensing","add_","change_","delete_",
            "view_","add_visit","change_","delete_",
            "view_","add_violation","change_","delete_",
            "view_","add_complaint","change_","delete_",
            "view_","add_damage","change_","delete_",
            "view_damagematerial","add_damagematerial","change_","delete_",
            "view_","add_foodsample","change_","delete_",
            "view_foodSamplematerial","add_foodSamplematerial","change_","delete_",
            "view_","add_watersample","change_","delete_",
            "view_watersamplematerial","add_watersamplematerial","change_","delete_",
            "view_initiative","add_initiative","change_","delete_",
            "view_","add_","change_","delete_",
            "view_","add_","change_","delete_",
            "view_","add_","change_","delete_",
            "view_","add_","change_","delete_",
            "view_","add_","change_","delete_",
            "view_","add_","change_","delete_",
            "view_","add_","change_","delete_",

            ]))

        models.Group.objects.get_or_create(
            name="Management",
        )[0].permissions.set(auth_models.Permission.objects.filter(codename__in=[
            "view_licensing","add_","change_","delete_",
            "view_","add_visit","change_","delete_",
            "view_","add_violation","change_","delete_",
            "view_","add_complaint","change_","delete_",
            "view_","add_damage","change_","delete_",
            "view_damagematerial","add_damagematerial","change_","delete_",
            "view_","add_foodsample","change_","delete_",
            "view_foodSamplematerial","add_foodSamplematerial","change_","delete_",
            "view_","add_watersample","change_","delete_",
            "view_watersamplematerial","add_watersamplematerial","change_","delete_",
            "view_initiative","add_initiative","change_","delete_",
            "view_butcheryopera","add_butcheryopera","change_","delete_",
            "view_butcheryoperasalughter","add_butcheryoperasalughter","change_","delete_",
            "view_butcheryoperatotaldamage","add_butcheryoperatotaldamage","change_","delete_",
            "view_butcheryoperapartialdamage","add_butcheryoperapartialdamage","change_","delete_",

            "view_dayr","add_dayr","change_","delete_",
            "view_monthr","add_monthr","change_","delete_",
            "view_yearr","add_yearr","change_","delete_",            
            "view_licensingr","add_licensingr","change_","delete_",
            "view_butcheryoperar","add_butcheryoperar","change_","delete_",
            "view_initiativer","add_initiativer","change_","delete_",

            "view_user","add_user","change_","delete_",
            "view_activity","add_activity","change_","delete_",
            "view_activitytype","add_activitytype","change_","delete_",
            "view_tradename","add_tradename","change_","delete_",
            "view_tradenumber","add_tradenumber","change_","delete_",
            "view_address","add_address","change_","delete_",
            "view_facility","add_facility","change_","delete_",

            "view_village","add_village","change_","delete_",
            "view_group","add_","change_","delete_",

            ]))

        models.Group.objects.get_or_create(
            name="Butchery",
        )[0].permissions.set(auth_models.Permission.objects.filter(codename__in=[
            "view_butcheryopera","add_butcheryopera","change_","delete_",
            "view_butcheryoperasalughter","add_butcheryoperasalughter","change_","delete_",
            "view_butcheryoperatotaldamage","add_butcheryoperatotaldamage","change_","delete_",
            "view_butcheryoperapartialdamage","add_butcheryoperapartialdamage","change_","delete_",
            "view_","add_","change_","delete_",
            "view_","add_","change_","delete_",
            "view_","add_","change_","delete_",
            "view_","add_","change_","delete_",
            "view_","add_","change_","delete_",
            "view_","add_","change_","delete_",
            "view_","add_","change_","delete_",
            "view_","add_","change_","delete_",
            "view_","add_","change_","delete_",
            "view_","add_","change_","delete_",
            "view_","add_","change_","delete_",

            ]))
        if not models.User.objects.filter(username="manager").exists():
            models.User.objects.create_user(
                username="manager",
                password="12345",
                last_login=models.date_naw,
                is_staff=True,
                first_name="manager",
                last_name="User",
            ).groups.set(
                auth_models.Group.objects.filter(name="Management")
            )
        if not models.User.objects.filter(username="admin").exists():
            models.User.objects.create_superuser(
                username="admin",
                password="1234567",
                last_login=models.date_naw,
                first_name="admin",
                last_name="Super User",
            )
        super().ready()"""

