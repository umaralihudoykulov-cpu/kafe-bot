import os
import django


def django_ormni_ishga_tushur() -> None:
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "asosiy.settings")
    django.setup()