from django.urls import path
from . import views

urlpatterns = [
    # Publiczne
    path('', views.index, name='index'),
    path('rejestracja/', views.rejestracja, name='rejestracja'),
    path('logowanie/', views.logowanie, name='logowanie'),
    path('wylogowanie/', views.wylogowanie, name='wylogowanie'),
    
    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # Klient
    path('klient/', views.klient_dashboard, name='klient_dashboard'),
    path('klient/pojazdy/', views.klient_pojazdy, name='klient_pojazdy'),
    path('klient/zamowienie/<int:pojazd_id>/', views.klient_nowe_zamowienie, name='klient_nowe_zamowienie'),
    
    # Pracownik
    path('pracownik/', views.pracownik_dashboard, name='pracownik_dashboard'),
    path('pracownik/pojazdy/', views.pracownik_pojazdy, name='pracownik_pojazdy'),
    path('pracownik/pojazdy/dodaj/', views.pracownik_dodaj_pojazd, name='pracownik_dodaj_pojazd'),
    path('pracownik/pojazdy/edytuj/<int:pojazd_id>/', views.pracownik_edytuj_pojazd, name='pracownik_edytuj_pojazd'),
    path('pracownik/pojazdy/usun/<int:pojazd_id>/', views.pracownik_usun_pojazd, name='pracownik_usun_pojazd'),
    path('pracownik/zamowienie/<int:zamowienie_id>/', views.pracownik_zamowienie_szczegoly, name='pracownik_zamowienie_szczegoly'),
    
    # Admin
    path('admin-panel/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-panel/uzytkownicy/', views.admin_uzytkownicy, name='admin_uzytkownicy'),
    path('admin-panel/uzytkownicy/nadaj-role/<int:user_id>/', views.admin_nadaj_role, name='admin_nadaj_role'),
    path('admin-panel/uzytkownicy/usun/<int:user_id>/', views.admin_usun_uzytkownika, name='admin_usun_uzytkownika'),
]
