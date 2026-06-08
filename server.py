# Импортируем стандартные библиотеки Python. 
# Мы не используем сторонние сложные библиотеки, тут всё понимание основ языка и сетевого взаимодействия.
import http.server
import socketserver
import json
import os
import random
import logging
from urllib.parse import urlparse, parse_qs

# Устанавливаем рабочую директорию в папку со скриптом, чтобы пути к файлам всегда работали правильно
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# Настройки сервера
PORT = 8000 # Порт, на котором будет работать наш локальный сервер (http://localhost:8000)
DATA_FILE = os.path.join("server", "orders.json") # Путь к файлу, который выступает в роли нашей базы данных
LOG_FILE = os.path.join("server", "server.log") # Путь к файлу логов

# Настройка логирования
logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    encoding='utf-8'
)
logging.info("Инициализация сервера...")

# Функция для получения списка всех заказов
def get_orders():
    # Если файла базы данных еще нет, мы его создаем и наполняем начальными демо-данными
    if not os.path.exists(DATA_FILE):
        os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
        initial_orders = [
            {'id': 'A120', 'status': 'cooking', 'items': ['Бургер']},
            {'id': 'A121', 'status': 'cooking', 'items': ['Картофель']},
            {'id': 'K077', 'status': 'cooking', 'items': ['Кола']},
            {'id': 'A118', 'status': 'ready', 'items': []},
            {'id': 'A090', 'status': 'ready', 'items': []}
        ]
        save_orders(initial_orders) # Сразу сохраняем этот начальный список в файл
    
    # Пытаемся открыть файл и загрузить из него данные в формате JSON (преобразуем в список Python)
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return [] # Если произошла ошибка (например файл пуст), возвращаем пустой массив

# Функция для сохранения текущего списка заказов обратно в файл
def save_orders(orders):
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    # Записываем массив данных в файл
    # ensure_ascii=False нужно для корректного сохранения русских букв, а indent=4 делает файл читаемым (с отступами)
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(orders, f, ensure_ascii=False, indent=4)

# Класс-обработчик входящих запросов к серверу. Наследуемся от встроенного SimpleHTTPRequestHandler
class APIHandler(http.server.SimpleHTTPRequestHandler):
    
    # Этот метод добавляет специальные заголовки к ответу сервера
    def end_headers(self):
        # Разрешаем запросы с любых источников (чтобы не было ошибки CORS в браузере)
        self.send_header('Access-Control-Allow-Origin', '*')
        # Отключаем кеширование для API, чтобы всегда отдавать самые свежие данные заказов
        if self.path.startswith('/server/api.php'):
            self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate')
        super().end_headers()

    # Обработка GET-запросов (когда клиент хочет ПОЛУЧИТЬ данные)
    def do_GET(self):
        parsed_path = urlparse(self.path) # Разбиваем адрес запроса на части
        
        # Проверяем, обращается ли клиент к нашему API скрипту
        if parsed_path.path == '/server/api.php':
            qs = parse_qs(parsed_path.query) # Получаем параметры из ссылки (то что после знака вопроса)
            action = qs.get('action', [''])[0] # Достаем параметр action
            
            # Если клиент запрашивает список заказов
            if action == 'get_orders':
                self.send_response(200) # Отправляем код 200 (Всё хорошо)
                self.send_header('Content-Type', 'application/json; charset=utf-8') # Указываем тип ответа JSON
                self.end_headers()
                
                # Получаем заказы из нашей функции и отправляем их клиенту (браузеру)
                data = get_orders()
                self.wfile.write(json.dumps(data, ensure_ascii=False).encode('utf-8'))
                logging.info(f"Отправлен список заказов (всего: {len(data)})")
                return
            else:
                # Если action неизвестный, возвращаем ошибку 400
                self.send_response(400)
                self.end_headers()
                return
                
        # Если клиент просит обычный файл (html, css картинку), используем стандартный встроенный обработчик
        super().do_GET()

    # Обработка POST-запросов (когда клиент хочет ОТПРАВИТЬ или ИЗМЕНИТЬ данные)
    def do_POST(self):
        parsed_path = urlparse(self.path)
        
        if parsed_path.path == '/server/api.php':
            qs = parse_qs(parsed_path.query)
            action = qs.get('action', [''])[0]
            
            # Считываем тело запроса (данные, которые прислал браузер или C# клиент)
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length)
            
            # Если действие "добавить заказ" (срабатывает при нажатии "Оплатить" в терминале)
            if action == 'add_order':
                try:
                    data = json.loads(post_data.decode('utf-8')) # Декодируем JSON из клиента
                    orders = get_orders() # Загружаем текущие заказы
                    
                    # Формируем новый заказ: даем ему случайный номер (например O452) и статус "cooking" (готовится)
                    new_order = {
                        'id': f'O{random.randint(100, 999)}',
                        'status': 'cooking',
                        'items': data.get('items', []) # Сохраняем товары, которые заказал клиент
                    }
                    
                    orders.append(new_order) # Добавляем новый заказ в конец списка
                    save_orders(orders) # Обновляем файл базы данных
                    
                    # Отправляем ответ клиенту об успешном завершении
                    self.send_response(200)
                    self.send_header('Content-Type', 'application/json; charset=utf-8')
                    self.end_headers()
                    self.wfile.write(json.dumps({'success': True, 'order': new_order}, ensure_ascii=False).encode('utf-8'))
                    logging.info(f"Создан новый заказ: {new_order['id']} (Товары: {len(new_order['items'])})")
                except Exception as e:
                    self.send_response(500) # Если что-то сломалось, отправляем ошибку 500 (Ошибка сервера)
                    self.end_headers()
                    logging.error(f"Ошибка при создании заказа: {e}")
                return
                
            # Если действие "обновить статус" (срабатывает, когда сотрудник в C# нажимает "Готово")
            elif action == 'update_status':
                try:
                    data = json.loads(post_data.decode('utf-8'))
                    orders = get_orders()
                    
                    order_id = data.get('id')       # Какой заказ меняем
                    status = data.get('status')     # На какой статус меняем
                    
                    # Проходимся по списку (циклом), ищем нужный заказ по id и меняем ему статус
                    for order in orders:
                        if order['id'] == order_id:
                            order['status'] = status
                            break
                            
                    save_orders(orders) # Сохраняем изменения в файл
                    
                    self.send_response(200) # Сообщаем что всё прошло успешно
                    self.end_headers()
                    logging.info(f"Обновлен статус заказа {order_id} на '{status}'")
                except Exception as e:
                    self.send_response(500)
                    self.end_headers()
                    logging.error(f"Ошибка при обновлении статуса заказа: {e}")
                return

        # Если адрес не найден, отдаем ошибку 404
        self.send_response(404)
        self.end_headers()

# Настройки сокетов: разрешаем повторное использование порта 8000, чтобы не было ошибки "Порт занят" при перезапуске
socketserver.TCPServer.allow_reuse_address = True

# Поднимаем сервер на порту 8000 и заставляем его работать бесконечно (serve_forever)
with socketserver.TCPServer(("", PORT), APIHandler) as httpd:
    print(f"Сервер запущен на http://localhost:{PORT}")
    logging.info(f"Сервер запущен на порту {PORT}")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        logging.info("Сервер остановлен")
