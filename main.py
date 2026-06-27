from __future__ import annotations
import math
import random
from dataclasses import dataclass

@dataclass
class Location:
    x: int
    y: int

    def distance_to(self, other: Location) -> float:
        return math.dist((self.x, self.y), (other.x, other.y))
    
def random_location() -> Location:
    return Location(random.randint(0, 10), random.randint(0, 10))
    
@dataclass
class MenuItem:
    name: str
    price: float

    def __str__(self) -> str:
        return f"{self.name} - {self.price:.2f} zl"
    

class User:
    def __init__(self, login: str, password: str):
        self._login = login
        self._password = password
        self._notifications: list[str] = []
        self.location = random_location()

    @property
    def login(self) -> str:
        return self._login

    def authenticate(self, password: str) -> bool:
        return self._password == password

    def add_notification(self, message: str) -> None:
        self._notifications.append(message)

    def show_notifications(self) -> None:
        print("=== Powiadomienia ===")
        if not self._notifications:
            print("Brak nowych powiadomien.")
            return
        for message in self._notifications:
            print(f"- {message}")
        self._notifications.clear()

    def menu(self, app: DeliveryApp) -> str | None:
        raise NotImplementedError("Klasy pochodne musza zaimplementowac menu().")

class Customer(User):
    def __init__(self, login: str, password: str):
        super().__init__(login, password)
        self.orders: list[Order] = []
    
    def menu(self, app: DeliveryApp) -> str | None:
        print(f"Witaj, {self.login}!")
        print("  1. Pokaz restauracje")
        print("  2. Zloz zamowienie")
        print("  3. Moje zamowienia")
        print("  4. Powiadomienia")
        print("  5. Wyloguj sie")
        print("  6. Wyjscie z programu\n")

        choice = input("Wybierz opcje: ").strip()

        if choice == "1":
            app.show_restaurants(self)
        elif choice == "2":
            app.place_order(self)
        elif choice == "3":
            app.show_customer_orders(self)
        elif choice == "4":
            self.show_notifications()
        elif choice == "5":
            return "logout"
        elif choice == "6":
            return "exit"
        
class Manager(User):
    def __init__(self, login: str, password: str, restaurant: Restaurant | None = None):
        super().__init__(login, password)
        self.restaurant = restaurant

    def menu(self, app: DeliveryApp) -> str | None:
        print(f"Witaj, {self.login}!")
        print("  1. Zobacz oczekujace zamowienia")
        print("  2. Rozpatrz zamowienie")
        print("  3. Aktywne zamowienia")
        print("  4. Powiadomienia")
        print("  5. Wyloguj sie")
        print("  6. Wyjscie z programu\n")
    
        choice = input("Wybierz opcje: ").strip()

        if choice == "1":
            app.show_pending_orders(self)
        elif choice == "2":
            app.review_order(self)
        elif choice == "3":
            app.show_active_orders(self)
        elif choice == "4":
            self.show_notifications()
        elif choice == "5":
            return "logout"
        elif choice == "6":
            return "exit"
        
    
class Driver(User):
    def __init__(self, login: str, password: str):
        super().__init__(login, password)
        self.status = "wolny"
        self.current_order: Order | None = None

    @property
    def is_free(self) -> bool:
        return self.current_order is None

    def menu(self, app: DeliveryApp) -> str | None:
        print(f"Witaj, {self.login}!")
        print("  1. Aktualne zlecenie")
        print("  2. Zmien status / potwierdz etap")
        print("  3. Powiadomienia")
        print("  4. Wyloguj sie")
        print("  5. Wyjscie z programu\n")

        choice = input("Wybierz opcje: ").strip()

        if choice == "1":
            app.show_driver_order(self)
        elif choice == "2":
            app.update_driver_status(self)
        elif choice == "3":
            self.show_notifications()
        elif choice == "4":
            return "logout"
        elif choice == "5":
            return "exit"

class Restaurant:
    def __init__(self, name: str, menu: list[MenuItem], manager: Manager):
        self.name = name
        self.location = random_location()
        self.menu = menu
        self.manager = manager

    def show_menu(self) -> None:
        print(f"\n=== Menu: {self.name} | lokalizacja {self.location} ===")
        for index, item in enumerate(self.menu, start=1):
            print(f"  {index}. {item}")

    def __str__(self) -> str:
        return f"{self.name} (lokalizacja: {self.location})"

class Order:
    order_id_counter = 1000

    def __init__(self, customer: Customer, restaurant: Restaurant, items: list[tuple[MenuItem, int]]):
        self.id = Order.order_id_counter
        Order.order_id_counter += 1
        self.customer = customer
        self.restaurant = restaurant
        self.items = items
        self.delivery_fee = 0.0
        self.status = "oczekuje na decyzje managera"
        self.driver: Driver | None = None
    @property
    def food_total(self) -> float:
        return sum(item.price * quantity for item, quantity in self.items)

    @property
    def total(self) -> float:
        return self.food_total + self.delivery_fee
    
    def summary_lines(self) -> list[str]:
        lines = [
            f"Zamowienie #{self.id}",
            f"  Restauracja: {self.restaurant.name}",
            f"  Klient: {self.customer.login} ({self.customer.location})",
            f"  Status: {self.status}",
            "  Pozycje:",
        ]
        for item, quantity in self.items:
            lines.append(f"    - {item.name} x{quantity} = {item.price * quantity:.2f} zl")
        lines.append(f"  Koszt jedzenia: {self.food_total:.2f} zl")
        lines.append(f"  Koszt dowozu: {self.delivery_fee:.2f} zl")
        lines.append(f"  Razem: {self.total:.2f} zl")
        if self.driver is not None:
            lines.append(f"  Dostawca: {self.driver.login}")
        return lines
    
class DeliveryApp:
    def __init__(self, restaurants: list[Restaurant], users: list[User]):
        self.restaurants = restaurants
        self.users = users
        self.customers = [user for user in users if isinstance(user, Customer)]
        self.managers = [user for user in users if isinstance(user, Manager)]
        self.drivers = [user for user in users if isinstance(user, Driver)]
        self.pending_orders: list[Order] = []
        self.active_orders: list[Order] = []
        self.rejected_orders: list[Order] = []
        self.completed_orders: list[Order] = []
        
    def login(self) -> User | None:
        print("=== Logowanie do systemu dostaw ===")
        max_attempts = 3
        for attempt in range(max_attempts):
            print(f"Proba {attempt + 1} z {max_attempts}")
            login = input("Login: ").strip()
            password = input("Haslo: ").strip()

            for user in self.users:
                if user.login == login and user.authenticate(password):
                    print(f"Zalogowano jako {login}")
                    return user

            print("Niepoprawny login lub haslo")

        print("Przekroczono maksymalna liczbe prob logowania.")
        return None
    
    def show_restaurants(self, customer: Customer) -> None:
        print("=== Restauracje ===")
        for index, restaurant in enumerate(self.restaurants, start=1):
            fee = self.calculate_delivery_fee(customer.location, restaurant.location)
            print(f"  {index}. {restaurant} | Dowóz: {fee:.2f} zl")

    def calculate_delivery_fee(self, customer_location: Location, restaurant_location: Location) -> float:
        distance = customer_location.distance_to(restaurant_location)
        return round(5 + distance * 2.5, 2)

    def choose_restaurant(self, customer: Customer) -> Restaurant | None:
        self.show_restaurants(customer)
        choice = input("Wybierz restauracje: ").strip()

        if not choice.isdigit():
            print("Niepoprawny wybor.")
            return None

        index = int(choice) - 1
        if index < 0 or index >= len(self.restaurants):
            print("Nie ma takiej restauracji.")
            return None

        return self.restaurants[index]
    
    def place_order(self, customer: Customer) -> None:
        restaurant = self.choose_restaurant(customer)
        if restaurant is None:
            return

        selected_items: list[tuple[MenuItem, int]] = []

        while True:
            restaurant.show_menu()
            choice = input("Wybierz numer dania lub 0 aby zakonczyc: ").strip()
            if choice == "0":
                break

            if not choice.isdigit() or not (1 <= int(choice) <= len(restaurant.menu)):
                print("Niepoprawny wybor dania.")
                continue

            menu_item = restaurant.menu[int(choice) - 1]
            quantity_text = input(f"Ile sztuk '{menu_item.name}'? ").strip()
            if not quantity_text.isdigit() or int(quantity_text) <= 0:
                print("Niepoprawna ilosc.")
                continue

            selected_items.append((menu_item, int(quantity_text)))
            print(f"Dodano: {menu_item.name} x{quantity_text}")

        if not selected_items:
            print("Nie zlozono zamowienia.")
            return

        order = Order(customer, restaurant, selected_items)
        order.delivery_fee = self.calculate_delivery_fee(customer.location, restaurant.location)
        self.pending_orders.append(order)
        customer.orders.append(order)

        print("\nZamowienie utworzone:")
        for line in order.summary_lines():
            print(line)

        restaurant.manager.add_notification(
            f"Nowe zamowienie #{order.id} w {restaurant.name} od {customer.login}."
        )

        customer.add_notification(
            f"Zlozono zamowienie #{order.id} w {restaurant.name}. Czeka na decyzje managera."
        )

    def show_customer_orders(self, customer: Customer) -> None:
        print(f"=== Zamowienia klienta: {customer.login} ===")
        if not customer.orders:
            print("Brak zamowien.")
            return

        for order in customer.orders:
            for line in order.summary_lines():
                print(line)
            print()

    def show_active_orders(self, manager: Manager) -> None:
        print("=== Aktywne zamowienia ===")
        active_orders = [order for order in self.active_orders if order.restaurant.manager is manager]
        if not active_orders:
            print("Brak aktywnych zamowien.")
            return

        for order in active_orders:
            for line in order.summary_lines():
                print(line)
            print()

    def show_pending_orders(self, manager: Manager) -> None:
        print("=== Oczekujace zamowienia ===")
        pending_orders = [order for order in self.pending_orders if order.restaurant.manager is manager]
        if not pending_orders:
            print("Brak zamowien oczekujacych na decyzje.")
            return

        for order in pending_orders:
            for line in order.summary_lines():
                print(line)
            print()

    def show_driver_order(self, driver: Driver) -> None:
        print(f"=== Zlecenie dostawcy {driver.login} ===")
        if driver.current_order is None:
            print("Brak aktualnego zlecenia.")
            return

        for line in driver.current_order.summary_lines():
            print(line)
        print(f"  Status dostawcy: {driver.status}")

    def review_order(self, manager: Manager) -> None:
        pending_orders = [order for order in self.pending_orders if order.restaurant.manager is manager]
        if not pending_orders:
            print("Brak zamowien do rozpatrzenia.")
            return

        self.show_pending_orders(manager)
        order_id_text = input("Podaj ID zamowienia: ").strip()
        if not order_id_text.isdigit():
            print("Niepoprawne ID.")
            return

        order = self.find_order_in_list(pending_orders, int(order_id_text))
        if order is None:
            print("Nie znaleziono takiego zamowienia.")
            return

        decision = input("(A) zaakceptuj / (O)drzuc: ").strip().upper()
        if decision == "A":
            self.accept_order(order, manager)
        elif decision == "O":
            self.reject_order(order, manager)
        else:
            print("Niepoprawna decyzja.")

    def accept_order(self, order: Order, manager: Manager) -> None:
        if order.restaurant.manager is not manager:
            print("Ten manager nie jest przypisany do tej restauracji.")
            return

        if order in self.pending_orders:
            self.pending_orders.remove(order)

        order.status = "zaakceptowane przez managera"
        self.active_orders.append(order)

        manager.add_notification(f"Zaakceptowano zamowienie #{order.id}.")
        order.customer.add_notification(f"Zamowienie #{order.id} zostalo zaakceptowane.")

        driver = self.find_nearest_free_driver(order.restaurant.location)
        if driver is None:
            order.status = "zaakceptowane - oczekuje na wolnego dostawce"
            order.customer.add_notification(
                f"Zamowienie #{order.id} czeka na wolnego dostawce."
            )
            order.restaurant.manager.add_notification(
                f"Zamowienie #{order.id} zaakceptowane, ale brak wolnego dostawcy."
            )
            return

        self.assign_driver(order, driver)

    def reject_order(self, order: Order, manager: Manager) -> None:
        if order.restaurant.manager is not manager:
            print("Ten manager nie jest przypisany do tej restauracji.")
            return

        if order in self.pending_orders:
            self.pending_orders.remove(order)

        order.status = "odrzucone przez managera"
        self.rejected_orders.append(order)
        manager.add_notification(f"Odrzucono zamowienie #{order.id}.")
        order.customer.add_notification(f"Zamowienie #{order.id} zostalo odrzucone.")
        print(f"Zamowienie #{order.id} zostalo odrzucone.")

    def assign_driver(self, order: Order, driver: Driver) -> None:
        order.driver = driver
        driver.current_order = order
        driver.status = "jedzie do restauracji"
        order.status = "dostawca przydzielony"

        driver.add_notification(
            f"Nowe zlecenie #{order.id}: odbierz jedzenie z {order.restaurant.name} "
            f"{order.restaurant.location} i zawiez do klienta {order.customer.login} {order.customer.location}."
        )
        order.customer.add_notification(
            f"Dostawca {driver.login} zostal przypisany do zamowienia #{order.id}."
        )
        order.restaurant.manager.add_notification(
            f"Zamowienie #{order.id} ma przydzielonego dostawce {driver.login}."
        )

    def update_driver_status(self, driver: Driver) -> None:
        if driver.current_order is None:
            print("Brak aktywnego zamowienia do obslugi.")
            return

        print("1. Jestem przy restauracji / odebralem jedzenie")
        print("2. Dostarczylem zamowienie")
        choice = input("Wybierz opcje: ").strip()

        if choice == "1":
            self.mark_pickup(driver)
        elif choice == "2":
            self.mark_delivery_complete(driver)
        else:
            print("Niepoprawna opcja.")

    def mark_pickup(self, driver: Driver) -> None:
        order = driver.current_order
        if order is None:
            print("Brak aktywnego zamowienia.")
            return

        driver.status = "w drodze do klienta"
        order.status = "jedzenie odebrane - jedzie do klienta"
        driver.location = Location(order.restaurant.location.x, order.restaurant.location.y)

        order.customer.add_notification(
            f"Dostawca {driver.login} odebral zamowienie #{order.id} i jedzie do Ciebie."
        )
        driver.add_notification(f"Potwierdzono odbior zamowienia #{order.id}.")
        print(f"Dostawca {driver.login} potwierdzil odbior zamowienia #{order.id}.")

    def mark_delivery_complete(self, driver: Driver) -> None:
        order = driver.current_order
        if order is None:
            print("Brak aktywnego zamowienia.")
            return

        driver.status = "wolny"
        driver.location = Location(order.customer.location.x, order.customer.location.y)
        order.status = "dostarczone"

        order.customer.add_notification(
            f"Zamowienie #{order.id} zostalo dostarczone do lokalizacji {order.customer.location}."
        )
        driver.add_notification(
            f"Zamowienie #{order.id} zakonczone. Twoja nowa lokalizacja to {driver.location}."
        )

        if order in self.active_orders:
            self.active_orders.remove(order)
        self.completed_orders.append(order)
        driver.current_order = None

        print(f"Zamowienie #{order.id} zakonczone.")
        self.assign_waiting_orders()

    def assign_waiting_orders(self) -> None:
        waiting_orders = [
            order for order in self.active_orders if order.status == "zaakceptowane - oczekuje na wolnego dostawce"
        ]

        for order in waiting_orders:
            driver = self.find_nearest_free_driver(order.restaurant.location)
            if driver is None:
                break
            self.assign_driver(order, driver)

    def find_nearest_free_driver(self, location: Location) -> Driver | None:
        free_drivers = [driver for driver in self.drivers if driver.is_free]
        if not free_drivers:
            return None
        return min(free_drivers, key=lambda driver: driver.location.distance_to(location))
    
    @staticmethod
    def find_order_in_list(orders: list[Order], order_id: int) -> Order | None:
        for order in orders:
            if order.id == order_id:
                return order
        return None
    
users: list[User] = [
    Customer("anna", "anna"),
    Customer("tomasz", "tomasz"),
    Manager("zofia", "zofia"),
    Manager("ania", "ania"),
    Manager("ewa", "ewa"),
    Driver("adam", "adam"),
    Driver("kasia", "kasia"),
    Driver("piotr", "piotr"),
]

manager_zofia = users[2]
manager_ania = users[3]
manager_ewa = users[4]

restaurants = [
    Restaurant(
        "Pizza Roma",
        [
            MenuItem("Margherita", 24.0),
            MenuItem("Pepperoni", 29.0),
            MenuItem("Capricciosa", 31.0),
            MenuItem("Cola", 8.0),
        ],
        manager_zofia,
    ),
    Restaurant(
        "Sushi World",
        [
            MenuItem("Sushi Set 12", 39.0),
            MenuItem("Ramen", 34.0),
            MenuItem("Miso Soup", 11.0),
            MenuItem("Green Tea", 9.0),
        ],
        manager_ania,
    ),
    Restaurant(
        "Burger House",
        [
            MenuItem("Cheeseburger", 22.0),
            MenuItem("Double Burger", 28.0),
            MenuItem("Fries", 12.0),
            MenuItem("Milkshake", 15.0),
        ],
        manager_ewa,
    ),
]

manager_zofia.restaurant = restaurants[0]
manager_ania.restaurant = restaurants[1]
manager_ewa.restaurant = restaurants[2]


def show_startup_locations(restaurants: list[Restaurant], users: list[User]) -> None:
    print("=== Lokalizacje startowe ===")
    for restaurant in restaurants:
        print(f"Restauracja {restaurant.name}: {restaurant.location}")

    for user in users:
        print(f"{type(user).__name__} {user.login}: {user.location}")



def main() -> None:
    app = DeliveryApp(restaurants, users)

    print("=== Projekt dostaw jedzenia ===")
    show_startup_locations(restaurants, users)

    while True:
        user = app.login()
        if user is None:
            print("Zakończenie programu.")
            break

        while True:
            result = user.menu(app)
            if result == "logout":
                print(f"Wylogowano: {user.login}")
                break
            if result == "exit":
                print("Zakończenie programu.")
                return

main()