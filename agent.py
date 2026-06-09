import psutil
import requests
import time
import sys


API_URL = "http://docker.internal"

SERVER_ID = 1

INTERVAL = 5


def monitor_movies_site_hardware():

    endpoint = f"{API_URL}/api/monitoring/servers/{SERVER_ID}/metrics"

    print(f"🎬 [movies_site] Агент моніторингу заліза успішно запущено!")
    print(f"📡 Очікуйте... Збір системних метрик кожні {INTERVAL} сек.")
    print(f"🔗 Адреса приймача API: {endpoint}\n")

    while True:
        try:
            cpu = psutil.cpu_percent(interval=1)
            ram = psutil.virtual_memory().percent
            disk = psutil.disk_usage('/').percent

            payload = {
                "cpu_usage": round(cpu, 1),
                "ram_usage": round(ram, 1),
                "disk_usage": round(disk, 1)
            }

            response = requests.post(endpoint, json=payload, timeout=5)

            if response.status_code == 201:
                print(
                    f"🍿 [{time.strftime('%X')}] Метрики успішно надіслано ➔ CPU: {payload['cpu_usage']}% | RAM: {payload['ram_usage']}% | DISK: {payload['disk_usage']}%")
            elif response.status_code == 404:
                print(
                    f"❌ Помилка: Сервер з ID {SERVER_ID} не зареєстрований у системі моніторингу! Створи його спочатку у Swagger UI.")
            else:
                print(f"⚠️ Неочікувана відповідь від API (Код {response.status_code}): {response.text}")

        except requests.exceptions.ConnectionError:
            print(
                f"🚨 Помилка зв'язку: Не вдається підключитися до сервера моніторингу. Перевірте, чи запущено Docker-контейнер з API.")
        except KeyboardInterrupt:
            print("\n🛑 Моніторинг проекту [movies_site] зупинено користувачем.")
            sys.exit(0)
        except Exception as e:
            print(f"💥 Виникла критична помилка в роботі агента: {e}")

        time.sleep(INTERVAL)


if __name__ == "__main__":
    monitor_movies_site_hardware()
