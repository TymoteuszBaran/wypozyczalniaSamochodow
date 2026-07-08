from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.utils import timezone


class Rola(models.Model):
    """Model definiujący role użytkowników w systemie"""
    ROLE_CHOICES = [
        ('admin', 'Administrator'),
        ('pracownik', 'Pracownik'),
        ('klient', 'Klient'),
    ]
    
    id_rola = models.AutoField(primary_key=True)
    nazwa_roli = models.CharField(max_length=50, choices=ROLE_CHOICES, unique=True)
    czy_aktywna = models.BooleanField(default=True)
    data_utworzenia = models.DateTimeField(auto_now_add=True)
    data_wylaczenia = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'role'
        verbose_name = 'Rola'
        verbose_name_plural = 'Role'
    
    def __str__(self):
        return self.get_nazwa_roli_display()


class UzytkownikManager(BaseUserManager):
    """Manager dla niestandardowego modelu użytkownika"""
    
    def create_user(self, login, email, password=None, **extra_fields):
        if not login:
            raise ValueError('Login jest wymagany')
        if not email:
            raise ValueError('Email jest wymagany')
        
        email = self.normalize_email(email)
        user = self.model(login=login, email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, login, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        
        user = self.create_user(login, email, password, **extra_fields)
        # Przypisz rolę admin
        admin_role, _ = Rola.objects.get_or_create(nazwa_roli='admin')
        UzytkownikRola.objects.create(uzytkownik=user, rola=admin_role)
        return user


class Uzytkownik(AbstractBaseUser, PermissionsMixin):
    """Model użytkownika z polami RODO i audytowymi"""
    
    id_user = models.AutoField(primary_key=True)
    login = models.CharField(max_length=150, unique=True)
    email = models.EmailField(unique=True)
    imie = models.CharField(max_length=100, blank=True)
    nazwisko = models.CharField(max_length=100, blank=True)
    telefon = models.CharField(max_length=20, blank=True)
    pesel = models.CharField(max_length=11, blank=True)
    
    # Role - relacja many-to-many przez model pośredniczący
    role = models.ManyToManyField(Rola, through='UzytkownikRola', related_name='uzytkownicy')
    
    # Pola RODO/Audytowe
    kto_utworzyl = models.ForeignKey(
        'self', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='utworzeni_uzytkownicy'
    )
    kiedy_utworzono = models.DateTimeField(auto_now_add=True)
    kto_zmodyfikowal = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='zmodyfikowani_uzytkownicy'
    )
    kiedy_zmodyfikowano = models.DateTimeField(auto_now=True)
    
    # Pola wymagane przez Django
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(default=timezone.now)
    
    objects = UzytkownikManager()
    
    USERNAME_FIELD = 'login'
    REQUIRED_FIELDS = ['email']
    
    class Meta:
        db_table = 'uzytkownicy'
        verbose_name = 'Użytkownik'
        verbose_name_plural = 'Użytkownicy'
    
    def __str__(self):
        return f"{self.login} ({self.imie} {self.nazwisko})".strip()
    
    def ma_role(self, nazwa_roli):
        """Sprawdza czy użytkownik ma określoną rolę"""
        return self.role.filter(nazwa_roli=nazwa_roli, czy_aktywna=True).exists()
    
    def get_aktywne_role(self):
        """Zwraca listę aktywnych ról użytkownika"""
        return self.role.filter(czy_aktywna=True)


class UzytkownikRola(models.Model):
    """Tabela asocjacyjna dla relacji N-N między użytkownikami a rolami"""
    
    uzytkownik = models.ForeignKey(Uzytkownik, on_delete=models.CASCADE, db_column='id_user')
    rola = models.ForeignKey(Rola, on_delete=models.CASCADE, db_column='id_rola')
    data_nadania = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'uzytkownicy_role'
        unique_together = [['uzytkownik', 'rola']]
        verbose_name = 'Rola użytkownika'
        verbose_name_plural = 'Role użytkowników'
    
    def __str__(self):
        return f"{self.uzytkownik.login} - {self.rola.nazwa_roli}"


class Pojazd(models.Model):
    """Model pojazdu w wypożyczalni"""
    
    STATUS_CHOICES = [
        ('dostepny', 'Dostępny'),
        ('wypozyczony', 'Wypożyczony'),
        ('w_serwisie', 'W serwisie'),
        ('niedostepny', 'Niedostępny'),
    ]
    
    id_pojazd = models.AutoField(primary_key=True)
    marka = models.CharField(max_length=100)
    model = models.CharField(max_length=100)
    rocznik = models.IntegerField()
    nr_rejestracyjny = models.CharField(max_length=20, unique=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='dostepny')
    cena_za_dzien = models.DecimalField(max_digits=10, decimal_places=2)
    
    # Pola RODO/Audytowe
    kto_utworzyl = models.ForeignKey(
        Uzytkownik,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='utworzone_pojazdy',
        db_column='kto_utworzyl'
    )
    kiedy_utworzono = models.DateTimeField(auto_now_add=True)
    kto_zmodyfikowal = models.ForeignKey(
        Uzytkownik,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='zmodyfikowane_pojazdy',
        db_column='kto_zmodyfikowal'
    )
    kiedy_zmodyfikowano = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'pojazdy'
        verbose_name = 'Pojazd'
        verbose_name_plural = 'Pojazdy'
    
    def __str__(self):
        return f"{self.marka} {self.model} ({self.nr_rejestracyjny})"


class Zamowienie(models.Model):
    """Model zamówienia/wypożyczenia pojazdu"""
    
    STATUS_CHOICES = [
        ('oczekujace', 'Oczekujące na zatwierdzenie'),
        ('zatwierdzone', 'Zatwierdzone'),
        ('w_trakcie', 'W trakcie wypożyczenia'),
        ('zakonczone', 'Zakończone'),
        ('anulowane', 'Anulowane'),
    ]
    
    id_zamowienie = models.AutoField(primary_key=True)
    klient = models.ForeignKey(
        Uzytkownik,
        on_delete=models.CASCADE,
        related_name='zamowienia_jako_klient',
        db_column='id_klient'
    )
    pracownik = models.ForeignKey(
        Uzytkownik,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='zamowienia_jako_pracownik',
        db_column='id_pracownik'
    )
    pojazd = models.ForeignKey(
        Pojazd,
        on_delete=models.CASCADE,
        related_name='zamowienia',
        db_column='id_pojazd'
    )
    data_wypozyczenia = models.DateTimeField(null=True, blank=True)
    planowana_data_zwrotu = models.DateTimeField()
    rzeczywista_data_zwrotu = models.DateTimeField(null=True, blank=True)
    calkowity_koszt = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='oczekujace')
    
    class Meta:
        db_table = 'zamowienia'
        verbose_name = 'Zamówienie'
        verbose_name_plural = 'Zamówienia'
        ordering = ['-id_zamowienie']
    
    def __str__(self):
        return f"Zamówienie #{self.id_zamowienie} - {self.pojazd} - {self.klient.login}"
