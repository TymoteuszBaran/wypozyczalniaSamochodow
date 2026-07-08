from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import Uzytkownik, Rola, UzytkownikRola, Pojazd, Zamowienie


class UzytkownikRolaInline(admin.TabularInline):
    """Inline do zarządzania rolami użytkownika"""
    model = UzytkownikRola
    extra = 1


@admin.register(Uzytkownik)
class UzytkownikAdmin(BaseUserAdmin):
    """Admin panel dla użytkowników"""
    
    list_display = ['login', 'email', 'imie', 'nazwisko', 'is_active', 'is_staff', 'get_role_list']
    list_filter = ['is_active', 'is_staff', 'role__nazwa_roli']
    search_fields = ['login', 'email', 'imie', 'nazwisko', 'pesel']
    
    fieldsets = (
        (None, {'fields': ('login', 'password')}),
        ('Informacje osobiste', {'fields': ('imie', 'nazwisko', 'email', 'telefon', 'pesel')}),
        ('Uprawnienia', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Daty', {'fields': ('last_login', 'date_joined')}),
        ('Audyt', {'fields': ('kto_utworzyl', 'kiedy_utworzono', 'kto_zmodyfikowal', 'kiedy_zmodyfikowano')}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('login', 'email', 'password1', 'password2', 'imie', 'nazwisko'),
        }),
    )
    
    readonly_fields = ['kiedy_utworzono', 'kiedy_zmodyfikowano', 'date_joined', 'last_login']
    ordering = ['login']
    inlines = [UzytkownikRolaInline]
    
    def get_role_list(self, obj):
        """Wyświetla listę ról użytkownika"""
        return ", ".join([rola.get_nazwa_roli_display() for rola in obj.get_aktywne_role()])
    get_role_list.short_description = 'Role'


@admin.register(Rola)
class RolaAdmin(admin.ModelAdmin):
    """Admin panel dla ról"""
    
    list_display = ['nazwa_roli', 'czy_aktywna', 'data_utworzenia', 'data_wylaczenia']
    list_filter = ['czy_aktywna', 'nazwa_roli']
    search_fields = ['nazwa_roli']
    readonly_fields = ['data_utworzenia']


@admin.register(Pojazd)
class PojazdAdmin(admin.ModelAdmin):
    """Admin panel dla pojazdów"""
    
    list_display = ['nr_rejestracyjny', 'marka', 'model', 'rocznik', 'status', 'cena_za_dzien']
    list_filter = ['status', 'marka', 'rocznik']
    search_fields = ['marka', 'model', 'nr_rejestracyjny']
    readonly_fields = ['kiedy_utworzono', 'kiedy_zmodyfikowano']
    
    fieldsets = (
        ('Informacje o pojeździe', {
            'fields': ('marka', 'model', 'rocznik', 'nr_rejestracyjny')
        }),
        ('Status i cena', {
            'fields': ('status', 'cena_za_dzien')
        }),
        ('Audyt', {
            'fields': ('kto_utworzyl', 'kiedy_utworzono', 'kto_zmodyfikowal', 'kiedy_zmodyfikowano'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Zamowienie)
class ZamowienieAdmin(admin.ModelAdmin):
    """Admin panel dla zamówień"""
    
    list_display = ['id_zamowienie', 'klient', 'pojazd', 'status', 'data_wypozyczenia', 'planowana_data_zwrotu']
    list_filter = ['status', 'data_wypozyczenia']
    search_fields = ['klient__login', 'pojazd__nr_rejestracyjny', 'pojazd__marka']
    date_hierarchy = 'data_wypozyczenia'
    
    fieldsets = (
        ('Podstawowe informacje', {
            'fields': ('klient', 'pojazd', 'status')
        }),
        ('Pracownik obsługujący', {
            'fields': ('pracownik',)
        }),
        ('Daty', {
            'fields': ('data_wypozyczenia', 'planowana_data_zwrotu', 'rzeczywista_data_zwrotu')
        }),
        ('Koszty', {
            'fields': ('calkowity_koszt',)
        }),
    )
