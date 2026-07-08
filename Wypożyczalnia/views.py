from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.urls import reverse
from .models import Uzytkownik, Pojazd, Zamowienie, Rola, UzytkownikRola
from .forms import (
    RejestracjaKlientaForm, 
    LoginForm, 
    PojazdForm, 
    ZamowienieKlientForm,
    ZamowieniePracownikForm,
    NadajRoleForm
)


# === WIDOKI PUBLICZNE ===

def index(request):
    """Strona główna - dostępna dla wszystkich"""
    pojazdy = Pojazd.objects.filter(status='dostepny')[:6]
    context = {
        'pojazdy': pojazdy,
    }
    return render(request, 'index.html', context)


def rejestracja(request):
    """Rejestracja nowego klienta"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = RejestracjaKlientaForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Rejestracja zakończona pomyślnie!')
            return redirect('dashboard')
    else:
        form = RejestracjaKlientaForm()
    
    return render(request, 'rejestracja.html', {'form': form})


def logowanie(request):
    """Logowanie użytkownika z AJAX"""
    if request.user.is_authenticated:
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'success': True, 'redirect_url': reverse('dashboard')})
        return redirect('dashboard')

    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)

            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'success': True, 'redirect_url': reverse('dashboard')})

            messages.success(request, f'Witaj, {user.login}!')
            return redirect('dashboard')
        else:
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                errors = {}
                if form.non_field_errors():
                    errors['__all__'] = [str(e) for e in form.non_field_errors()]
                for field, field_errors in form.errors.items():
                    if field != '__all__':
                        errors[field] = [str(e) for e in field_errors]
                return JsonResponse({'success': False, 'errors': errors})
    else:
        form = LoginForm()
    
    return render(request, 'logowanie.html', {'form': form})


def wylogowanie(request):
    """Wylogowanie użytkownika"""
    logout(request)
    messages.info(request, 'Zostałeś wylogowany.')
    return redirect('index')


# === DASHBOARD - PRZEKIEROWANIE WEDŁUG ROLI ===

@login_required
def dashboard(request):
    """Dashboard - przekierowanie w zależności od roli"""
    user = request.user
    
    if user.ma_role('admin'):
        return redirect('admin_dashboard')
    elif user.ma_role('pracownik'):
        return redirect('pracownik_dashboard')
    elif user.ma_role('klient'):
        return redirect('klient_dashboard')
    else:
        messages.warning(request, 'Nie masz przypisanej żadnej roli.')
        return redirect('index')


# === WIDOKI KLIENTA ===

@login_required
def klient_dashboard(request):
    """Dashboard klienta"""
    if not request.user.ma_role('klient'):
        messages.error(request, 'Brak dostępu.')
        return redirect('dashboard')
    
    moje_zamowienia = Zamowienie.objects.filter(klient=request.user).order_by('-id_zamowienie')
    
    context = {
        'zamowienia': moje_zamowienia,
    }
    return render(request, 'klient/dashboard.html', context)


@login_required
def klient_pojazdy(request):
    """Lista dostępnych pojazdów dla klienta"""
    if not request.user.ma_role('klient'):
        messages.error(request, 'Brak dostępu.')
        return redirect('dashboard')

    pojazdy_list = Pojazd.objects.filter(status='dostepny').order_by('id_pojazd')

    paginator = Paginator(pojazdy_list, 4)

    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
    }
    return render(request, 'klient/pojazdy.html', context)


@login_required
def klient_nowe_zamowienie(request, pojazd_id):
    """Utworzenie nowego zgłoszenia o wypożyczenie"""
    if not request.user.ma_role('klient'):
        messages.error(request, 'Brak dostępu.')
        return redirect('dashboard')
    
    pojazd = get_object_or_404(Pojazd, id_pojazd=pojazd_id, status='dostepny')
    
    if request.method == 'POST':
        form = ZamowienieKlientForm(request.POST)
        if form.is_valid():
            zamowienie = form.save(commit=False)
            zamowienie.klient = request.user
            zamowienie.pojazd = pojazd
            zamowienie.status = 'oczekujace'
            zamowienie.save()
            messages.success(request, 'Zgłoszenie zostało wysłane!')
            return redirect('klient_dashboard')
    else:
        form = ZamowienieKlientForm(initial={'pojazd': pojazd})
    
    context = {
        'form': form,
        'pojazd': pojazd,
    }
    return render(request, 'klient/nowe_zamowienie.html', context)


# === WIDOKI PRACOWNIKA ===

@login_required
def pracownik_dashboard(request):
    """Dashboard pracownika"""
    if not request.user.ma_role('pracownik'):
        messages.error(request, 'Brak dostępu.')
        return redirect('dashboard')
    
    oczekujace = Zamowienie.objects.filter(status='oczekujace').order_by('-id_zamowienie')
    w_trakcie = Zamowienie.objects.filter(status__in=['zatwierdzone', 'w_trakcie']).order_by('-id_zamowienie')
    
    context = {
        'oczekujace': oczekujace,
        'w_trakcie': w_trakcie,
    }
    return render(request, 'pracownik/dashboard.html', context)


@login_required
def pracownik_pojazdy(request):
    """Zarządzanie pojazdami"""
    if not request.user.ma_role('pracownik'):
        messages.error(request, 'Brak dostępu.')
        return redirect('dashboard')
    
    pojazdy = Pojazd.objects.all().order_by('-id_pojazd')
    
    context = {
        'pojazdy': pojazdy,
    }
    return render(request, 'pracownik/pojazdy.html', context)


@login_required
def pracownik_dodaj_pojazd(request):
    """Dodawanie nowego pojazdu"""
    if not request.user.ma_role('pracownik'):
        messages.error(request, 'Brak dostępu.')
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = PojazdForm(request.POST)
        if form.is_valid():
            pojazd = form.save(commit=False)
            pojazd.kto_utworzyl = request.user
            pojazd.save()
            messages.success(request, 'Pojazd został dodany!')
            return redirect('pracownik_pojazdy')
    else:
        form = PojazdForm()
    
    return render(request, 'pracownik/pojazd_form.html', {'form': form, 'akcja': 'Dodaj'})


@login_required
def pracownik_edytuj_pojazd(request, pojazd_id):
    """Edycja pojazdu"""
    if not request.user.ma_role('pracownik'):
        messages.error(request, 'Brak dostępu.')
        return redirect('dashboard')
    
    pojazd = get_object_or_404(Pojazd, id_pojazd=pojazd_id)
    
    if request.method == 'POST':
        form = PojazdForm(request.POST, instance=pojazd)
        if form.is_valid():
            pojazd = form.save(commit=False)
            pojazd.kto_zmodyfikowal = request.user
            pojazd.save()
            messages.success(request, 'Pojazd został zaktualizowany!')
            return redirect('pracownik_pojazdy')
    else:
        form = PojazdForm(instance=pojazd)
    
    return render(request, 'pracownik/pojazd_form.html', {'form': form, 'akcja': 'Edytuj', 'pojazd': pojazd})


@login_required
def pracownik_usun_pojazd(request, pojazd_id):
    """Usunięcie pojazdu"""
    if not request.user.ma_role('pracownik'):
        messages.error(request, 'Brak dostępu.')
        return redirect('dashboard')
    
    pojazd = get_object_or_404(Pojazd, id_pojazd=pojazd_id)
    
    if request.method == 'POST':
        pojazd.delete()
        messages.success(request, 'Pojazd został usunięty!')
        return redirect('pracownik_pojazdy')
    
    return render(request, 'pracownik/pojazd_usun.html', {'pojazd': pojazd})


@login_required
def pracownik_zamowienie_szczegoly(request, zamowienie_id):
    """Szczegóły i edycja zamówienia"""
    if not request.user.ma_role('pracownik'):
        messages.error(request, 'Brak dostępu.')
        return redirect('dashboard')
    
    zamowienie = get_object_or_404(Zamowienie, id_zamowienie=zamowienie_id)
    
    if request.method == 'POST':
        form = ZamowieniePracownikForm(request.POST, instance=zamowienie)
        if form.is_valid():
            zamowienie = form.save(commit=False)
            zamowienie.pracownik = request.user
            
            # Automatyczna zmiana statusu pojazdu
            if zamowienie.status == 'zatwierdzone' or zamowienie.status == 'w_trakcie':
                zamowienie.pojazd.status = 'wypozyczony'
                zamowienie.pojazd.kto_zmodyfikowal = request.user
                zamowienie.pojazd.save()
            elif zamowienie.status == 'zakonczone':
                zamowienie.pojazd.status = 'dostepny'
                zamowienie.pojazd.kto_zmodyfikowal = request.user
                zamowienie.pojazd.save()
            
            zamowienie.save()
            messages.success(request, 'Zamówienie zostało zaktualizowane!')
            return redirect('pracownik_dashboard')
    else:
        form = ZamowieniePracownikForm(instance=zamowienie)
    
    context = {
        'form': form,
        'zamowienie': zamowienie,
    }
    return render(request, 'pracownik/zamowienie_szczegoly.html', context)


# === WIDOKI ADMINA ===

@login_required
def admin_dashboard(request):
    """Dashboard admina"""
    if not request.user.ma_role('admin'):
        messages.error(request, 'Brak dostępu.')
        return redirect('dashboard')
    
    stats = {
        'uzytkownicy': Uzytkownik.objects.count(),
        'pojazdy': Pojazd.objects.count(),
        'zamowienia': Zamowienie.objects.count(),
        'oczekujace': Zamowienie.objects.filter(status='oczekujace').count(),
    }
    
    ostatnie_zamowienia = Zamowienie.objects.all().order_by('-id_zamowienie')[:10]
    
    context = {
        'stats': stats,
        'ostatnie_zamowienia': ostatnie_zamowienia,
    }
    return render(request, 'admin_custom/dashboard.html', context)


@login_required
def admin_uzytkownicy(request):
    """Zarządzanie użytkownikami"""
    if not request.user.ma_role('admin'):
        messages.error(request, 'Brak dostępu.')
        return redirect('dashboard')
    
    uzytkownicy = Uzytkownik.objects.all().order_by('-id_user')
    
    context = {
        'uzytkownicy': uzytkownicy,
    }
    return render(request, 'admin_custom/uzytkownicy.html', context)


@login_required
def admin_nadaj_role(request, user_id):
    """Nadawanie roli użytkownikowi"""
    if not request.user.ma_role('admin'):
        messages.error(request, 'Brak dostępu.')
        return redirect('dashboard')
    
    uzytkownik = get_object_or_404(Uzytkownik, id_user=user_id)
    
    if request.method == 'POST':
        form = NadajRoleForm(request.POST)
        if form.is_valid():
            rola = form.cleaned_data['rola']
            UzytkownikRola.objects.get_or_create(uzytkownik=uzytkownik, rola=rola)
            messages.success(request, f'Rola {rola} została nadana użytkownikowi {uzytkownik.login}!')
            return redirect('admin_uzytkownicy')
    else:
        form = NadajRoleForm(initial={'uzytkownik': uzytkownik})
    
    context = {
        'form': form,
        'uzytkownik': uzytkownik,
    }
    return render(request, 'admin_custom/nadaj_role.html', context)


@login_required
def admin_usun_uzytkownika(request, user_id):
    """Usunięcie użytkownika"""
    if not request.user.ma_role('admin'):
        messages.error(request, 'Brak dostępu.')
        return redirect('dashboard')
    
    uzytkownik = get_object_or_404(Uzytkownik, id_user=user_id)
    
    if request.method == 'POST':
        if uzytkownik == request.user:
            messages.error(request, 'Nie możesz usunąć samego siebie!')
            return redirect('admin_uzytkownicy')
        
        uzytkownik.delete()
        messages.success(request, 'Użytkownik został usunięty!')
        return redirect('admin_uzytkownicy')
    
    return render(request, 'admin_custom/uzytkownik_usun.html', {'uzytkownik': uzytkownik})
