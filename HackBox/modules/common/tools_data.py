TOOLS_DATA = {
    "Мережа": {
        "nmap": {
            "binary": "nmap",
            "desc": "Сканер мережі та портів",
            "needs_target": True,
            "target_placeholder": "192.168.0.0/24 або host",
            "methods": [
                {"id": "sn", "flag": "-sn", "label": "Ping scan",
                 "desc": "Виявлення живих хостів без сканування портів",
                 "conflicts": ["sS", "sT", "sU", "sA"]},
                {"id": "sS", "flag": "-sS", "label": "SYN scan",
                 "desc": "Прихований TCP SYN скан",
                 "conflicts": ["sn", "sT", "sU", "sA"], "sudo": True},
                {"id": "sT", "flag": "-sT", "label": "TCP connect",
                 "desc": "Повне TCP з'єднання (не потребує root)",
                 "conflicts": ["sn", "sS", "sU", "sA"]},
                {"id": "sU", "flag": "-sU", "label": "UDP scan",
                 "desc": "Сканування UDP-портів (повільніше за TCP)",
                 "conflicts": ["sn", "sS", "sT", "sA"], "sudo": True},
                {"id": "sA", "flag": "-sA", "label": "ACK scan",
                 "desc": "Мапування правил файрвола (не визначає open/closed)",
                 "conflicts": ["sn", "sS", "sT", "sU"], "sudo": True},
                {"id": "sV", "flag": "-sV", "label": "Версії служб",
                 "desc": "Визначення версій ПЗ на відкритих портах", "conflicts": []},
                {"id": "sC", "flag": "-sC", "label": "Default scripts",
                 "desc": "Запуск стандартних NSE-скриптів", "conflicts": []},
                {"id": "O", "flag": "-O", "label": "Визначення ОС",
                 "desc": "Спроба визначити операційну систему хоста", "conflicts": [], "sudo": True},
                {"id": "A", "flag": "-A", "label": "Aggressive",
                 "desc": "ОС + версії + traceroute + скрипти (поєднує -O -sV -sC --traceroute)",
                 "conflicts": []},
                {"id": "allports", "flag": "-p-", "label": "Всі порти",
                 "desc": "Сканувати всі 65535 портів замість топ-1000", "conflicts": ["topports"]},
                {"id": "topports", "flag": "--top-ports 100", "label": "Топ-100 портів",
                 "desc": "Швидкий скан 100 найпоширеніших портів", "conflicts": ["allports"]},
                {"id": "Pn", "flag": "-Pn", "label": "Без ping",
                 "desc": "Вважати хост живим, не перевіряючи ping (обхід блокування ICMP)",
                 "conflicts": []},
                {"id": "T4", "flag": "-T4", "label": "Швидкість T4",
                 "desc": "Агресивний таймінг - швидше, але помітніше", "conflicts": []},
                {"id": "f", "flag": "-f", "label": "Фрагментація",
                 "desc": "Розбиття пакетів на фрагменти для обходу IDS/файрвола",
                 "conflicts": [], "sudo": True},
                {"id": "six", "flag": "-6", "label": "IPv6",
                 "desc": "Сканувати ціль як IPv6-адресу", "conflicts": []},
                {"id": "vverbose", "flag": "-v", "label": "Детальний вивід",
                 "desc": "Більше інформації про хід сканування", "conflicts": []},
                {"id": "nresolve", "flag": "-n", "label": "Без DNS",
                 "desc": "Не резолвити імена хостів (швидше)", "conflicts": []},
                {"id": "scriptvuln", "flag": "--script vuln", "label": "Скан вразливостей",
                 "desc": "Запуск категорії NSE-скриптів vuln", "conflicts": []},
            ],
            "examples": (
                "Приклади використання nmap:\n"
                "  nmap -sn 192.168.1.0/24            - знайти живі хости в мережі\n"
                "  nmap -sS -p- 192.168.1.10          - SYN-скан усіх портів хоста\n"
                "  nmap -A -T4 192.168.1.10           - агресивний скан з ОС і версіями\n"
                "  nmap -sU -p 53,161 192.168.1.10    - UDP скан обраних портів\n"
                "  nmap -sV --script vuln 192.168.1.10 - пошук вразливостей через NSE\n"
                "  nmap -Pn -sT 192.168.1.10          - скан без ping (хост блокує ICMP)"
            ),
        },
        "tcpdump": {
            "binary": "tcpdump",
            "desc": "Перехоплення мережевого трафіку",
            "needs_target": True,
            "target_placeholder": "назва інтерфейсу, напр. eth0",
            "target_flag": "-i",
            "methods": [
                {"id": "v", "flag": "-v", "label": "Детально",
                 "desc": "Розширений вивід пакетів", "conflicts": []},
                {"id": "nn", "flag": "-nn", "label": "Без резолву",
                 "desc": "Не перетворювати IP/порти на імена (швидше)", "conflicts": []},
                {"id": "count", "flag": "-c 100", "label": "Ліміт 100 пакетів",
                 "desc": "Зупинитись після 100 захоплених пакетів", "conflicts": []},
            ],
            "sudo": True,
        },
    },
    "Підбір паролю": {
        "hydra": {
            "binary": "hydra",
            "desc": "Брутфорс логінів/паролів для мережевих служб",
            "needs_target": True,
            "target_placeholder": "ssh://192.168.0.10",
            "methods": [
                {"id": "l", "flag": "-l admin", "label": "Логін: admin",
                 "desc": "Фіксований логін замість списку", "conflicts": ["L"]},
                {"id": "L", "flag": "-L users.txt", "label": "Список логінів",
                 "desc": "Файл users.txt зі списком логінів", "conflicts": ["l"]},
                {"id": "P", "flag": "-P passwords.txt", "label": "Список паролів",
                 "desc": "Файл passwords.txt зі списком паролів", "conflicts": []},
                {"id": "V", "flag": "-V", "label": "Показувати спроби",
                 "desc": "Виводити кожну пару логін/пароль у процесі", "conflicts": []},
            ],
        },
        "crunch": {
            "binary": "crunch",
            "desc": "Генератор словників паролів за шаблоном",
            "needs_target": False,
            "methods": [
                {"id": "minmax", "flag": "4 6", "label": "Довжина 4-6",
                 "desc": "Мін. та макс. довжина пароля", "conflicts": []},
                {"id": "charset", "flag": "-f charset.lst mixalpha-numeric", "label": "Набір символів",
                 "desc": "Літери + цифри з вбудованого charset.lst", "conflicts": []},
                {"id": "out", "flag": "-o wordlist.txt", "label": "Зберегти у файл",
                 "desc": "Записати результат у wordlist.txt", "conflicts": []},
            ],
        },
        "hashcat": {
            "binary": "hashcat",
            "desc": "Відновлення паролів з хешів (брутфорс/словник)",
            "needs_target": True,
            "target_placeholder": "hash.txt",
            "file_browse": True,
            "methods": [
                {"id": "m0", "flag": "-m 0", "label": "Режим: MD5",
                 "desc": "Тип хешу - MD5", "conflicts": ["m1000"]},
                {"id": "m1000", "flag": "-m 1000", "label": "Режим: NTLM",
                 "desc": "Тип хешу - NTLM", "conflicts": ["m0"]},
                {"id": "a0", "flag": "-a 0 wordlist.txt", "label": "Атака по словнику",
                 "desc": "Перебір по wordlist.txt", "conflicts": ["a3"]},
                {"id": "a3", "flag": "-a 3", "label": "Брутфорс маскою",
                 "desc": "Повний перебір за маскою символів", "conflicts": ["a0"]},
                {"id": "increment", "flag": "-i", "label": "Increment",
                 "desc": "Інкрементний режим: перебір масок від коротшої довжини до довшої "
                         "(працює разом з -a 3)", "conflicts": []},
                {"id": "incmin", "flag": "--increment-min=4", "label": "Increment min 4",
                 "desc": "Мінімальна довжина пароля в інкрементному режимі", "conflicts": []},
                {"id": "incmax", "flag": "--increment-max=8", "label": "Increment max 8",
                 "desc": "Максимальна довжина пароля в інкрементному режимі", "conflicts": []},
            ],
            "examples": (
                "Приклади використання hashcat:\n"
                "  hashcat -m 0 -a 0 hash.txt wordlist.txt      - MD5 по словнику\n"
                "  hashcat -m 1000 -a 3 -i --increment-min=4 --increment-max=8 hash.txt "
                "?a?a?a?a?a?a?a?a  - NTLM брутфорс з інкрементом довжини"
            ),
        },
    },
}
