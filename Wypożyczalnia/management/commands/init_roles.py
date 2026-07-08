from django.core.management.base import BaseCommand
from Wypożyczalnia.models import Rola


class Command(BaseCommand):
    help = 'Inicjalizuje podstawowe role w systemie'

    def handle(self, *args, **options):
        role = [
            {'nazwa_roli': 'admin', 'czy_aktywna': True},
            {'nazwa_roli': 'pracownik', 'czy_aktywna': True},
            {'nazwa_roli': 'klient', 'czy_aktywna': True},
        ]
        
        for rola_data in role:
            rola, created = Rola.objects.get_or_create(
                nazwa_roli=rola_data['nazwa_roli'],
                defaults={'czy_aktywna': rola_data['czy_aktywna']}
            )
            
            if created:
                self.stdout.write(
                    self.style.SUCCESS(f'[OK] Utworzono role: {rola.get_nazwa_roli_display()}')
                )
            else:
                self.stdout.write(
                    self.style.WARNING(f'[INFO] Rola juz istnieje: {rola.get_nazwa_roli_display()}')
                )
        
        self.stdout.write(self.style.SUCCESS('\n[OK] Inicjalizacja rol zakonczona!'))
