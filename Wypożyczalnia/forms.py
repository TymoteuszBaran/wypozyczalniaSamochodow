from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import Uzytkownik, Pojazd, Zamowienie, Rola, UzytkownikRola


class RejestracjaKlientaForm(UserCreationForm):
    """Formularz rejestracji nowego klienta"""
    
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={
        'class': 'form-control',
        'placeholder': 'Email'
    }))
    imie = forms.CharField(max_length=100, required=True, widget=forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'Imię'
    }))
    nazwisko = forms.CharField(max_length=100, required=True, widget=forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'Nazwisko'
    }))
    telefon = forms.CharField(max_length=20, required=False, widget=forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'Telefon'
    }))
    pesel = forms.CharField(max_length=11, required=False, widget=forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'PESEL'
    }))
    
    class Meta:
        model = Uzytkownik
        fields = ['login', 'email', 'imie', 'nazwisko', 'telefon', 'pesel', 'password1', 'password2']
        widgets = {
            'login': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Login'
            })
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Hasło'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Powtórz hasło'})
    
    def save(self, commit=True):
        user = super().save(commit=False)
        if commit:
            user.save()
            # Przypisz automatycznie rolę klienta
            rola_klient, _ = Rola.objects.get_or_create(nazwa_roli='klient')
            UzytkownikRola.objects.create(uzytkownik=user, rola=rola_klient)
        return user


class LoginForm(AuthenticationForm):
    """Formularz logowania"""
    
    username = forms.CharField(widget=forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'Login'
    }))
    password = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'form-control',
        'placeholder': 'Hasło'
    }))


class PojazdForm(forms.ModelForm):
    """Formularz dodawania/edycji pojazdu"""
    
    class Meta:
        model = Pojazd
        fields = ['marka', 'model', 'rocznik', 'nr_rejestracyjny', 'status', 'cena_za_dzien']
        widgets = {
            'marka': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Marka'}),
            'model': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Model'}),
            'rocznik': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Rocznik'}),
            'nr_rejestracyjny': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nr rejestracyjny'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'cena_za_dzien': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Cena za dzień', 'step': '0.01'}),
        }


class ZamowienieKlientForm(forms.ModelForm):
    """Formularz zgłoszenia wypożyczenia przez klienta"""
    
    class Meta:
        model = Zamowienie
        fields = ['pojazd', 'planowana_data_zwrotu']
        widgets = {
            'pojazd': forms.Select(attrs={'class': 'form-control'}),
            'planowana_data_zwrotu': forms.DateTimeInput(attrs={
                'class': 'form-control',
                'type': 'datetime-local'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Pokaż tylko dostępne pojazdy
        self.fields['pojazd'].queryset = Pojazd.objects.filter(status='dostepny')


class ZamowieniePracownikForm(forms.ModelForm):
    """Formularz zatwierdzania/edycji zamówienia przez pracownika"""
    
    class Meta:
        model = Zamowienie
        fields = ['status', 'data_wypozyczenia', 'rzeczywista_data_zwrotu', 'calkowity_koszt']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-control'}),
            'data_wypozyczenia': forms.DateTimeInput(attrs={
                'class': 'form-control',
                'type': 'datetime-local'
            }),
            'rzeczywista_data_zwrotu': forms.DateTimeInput(attrs={
                'class': 'form-control',
                'type': 'datetime-local'
            }),
            'calkowity_koszt': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01'
            }),
        }


class NadajRoleForm(forms.Form):
    """Formularz nadawania roli użytkownikowi (dla admina)"""
    
    uzytkownik = forms.ModelChoiceField(
        queryset=Uzytkownik.objects.all(),
        widget=forms.Select(attrs={'class': 'form-control'}),
        label='Użytkownik'
    )
    rola = forms.ModelChoiceField(
        queryset=Rola.objects.filter(czy_aktywna=True),
        widget=forms.Select(attrs={'class': 'form-control'}),
        label='Rola'
    )
