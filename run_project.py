import os
import sys
import time
import subprocess
import webbrowser

def main():
    if sys.platform == 'win32':
        # Enable ANSI escape sequences/color codes in Windows 10+ console
        os.system('')
    
    print("=====================================================================")
    print("              БЫСТРЫЙ ЗАПУСК ПРОЕКТА \"FASTFOOD VISION\"")
    print("=====================================================================")
    print()
    print("Этот скрипт автоматически запустит все части проекта для проверки.")
    print()

    # 1. Запуск сервера
    print("[1/3] Запуск локального API-сервера на http://localhost:8000...")
    try:
        if sys.platform == 'win32':
            subprocess.Popen('start "FastFood Server" cmd /k "echo Сервер запущен. Не закрывайте это окно! && python server.py"', shell=True)
        else:
            subprocess.Popen([sys.executable, 'server.py'])
    except Exception as e:
        print(f"[ОШИБКА] Не удалось запустить сервер: {e}")
        input("Нажмите Enter для выхода...")
        sys.exit(1)

    # Даем серверу 2 секунды на инициализацию
    time.sleep(2)

    # 2. Открытие веб-интерфейсов
    print()
    print("[2/3] Открытие веб-клиентов в браузере...")
    print(" - Открываем Табло очереди (index.html)")
    webbrowser.open('http://localhost:8000/client_web/index.html')
    print(" - Открываем Терминал заказа (terminal.html)")
    webbrowser.open('http://localhost:8000/client_web/terminal.html')

    # 3. Проверка и запуск C# приложения
    print()
    print("=====================================================================")
    print("[ОПЦИОНАЛЬНО] Запуск десктопного приложения C# (Панель сотрудника)")
    print("=====================================================================")
    
    dotnet_installed = False
    try:
        result = subprocess.run(['dotnet', '--version'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if result.returncode == 0:
            dotnet_installed = True
    except FileNotFoundError:
        pass

    if dotnet_installed:
        print("Обнаружен .NET SDK.")
        choice = input("Запустить десктопное приложение C# автоматически? (y/n) [по умолчанию n]: ").strip().lower()
        if choice == 'y':
            print("Запуск C# приложения...")
            try:
                subprocess.Popen('start "FastFood Staff Desktop" cmd /k "dotnet run --project client_desktop"', shell=True)
            except Exception as e:
                print(f"[ОШИБКА] Не удалось запустить C# приложение: {e}")
        else:
            print("Пропущено. Вы можете запустить его вручную через: dotnet run --project client_desktop")
    else:
        print(".NET SDK не обнаружен в системе.")
        print("Вы можете запустить C# приложение (FastFoodStaff), открыв файл:")
        print("  client_desktop\\FastFoodStaff.csproj")
        print("в Visual Studio и нажав F5 (или Ctrl+F5).")

    print()
    print("=====================================================================")
    print("ВСЕ КОМПОНЕНТЫ ЗАПУЩЕНЫ!")
    print()
    print("Для проверки работы:")
    print("1. Откройте открывшийся в браузере Терминал заказа (зеленый).")
    print("2. Выберите блюда и нажмите кнопку \"ОПЛАТИТЬ\".")
    print("3. Перейдите на вкладку Табло очереди (темный фон) - заказ появится там в \"В процессе\".")
    print("4. Откройте C# приложение сотрудника, выберите этот заказ и нажмите \"ГОТОВ\".")
    print("5. На Табло очереди заказ автоматически переместится в колонку \"Готовы!\".")
    print("=====================================================================")
    print()
    input("Нажмите Enter для выхода из загрузчика (сервер останется работать)...")

if __name__ == '__main__':
    main()
