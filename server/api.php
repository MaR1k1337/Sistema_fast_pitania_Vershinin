<?php
/**
 * Серверный модуль системы оповещения Fast Food.
 * Обрабатывает запросы от терминалов и клиентских приложений.
 */

header('Content-Type: application/json');
header('Access-Control-Allow-Origin: *'); // Разрешаем запросы с любого домена (для прототипа)
header('Access-Control-Allow-Methods: GET, POST');

$dataFile = 'orders.json';

// Инициализация файла данных, если его нет
if (!file_exists($dataFile)) {
    file_put_contents($dataFile, json_encode([
        ['id' => 'A120', 'status' => 'cooking', 'items' => ['Бургер']],
        ['id' => 'A121', 'status' => 'cooking', 'items' => ['Картофель']],
        ['id' => 'K077', 'status' => 'cooking', 'items' => ['Кола']],
        ['id' => 'A118', 'status' => 'ready', 'items' => []],
        ['id' => 'A090', 'status' => 'ready', 'items' => []]
    ]));
}

$action = $_GET['action'] ?? '';

// Чтение текущих заказов
function getOrders() {
    global $dataFile;
    return json_decode(file_get_contents($dataFile), true);
}

// Сохранение заказов
function saveOrders($orders) {
    global $dataFile;
    file_put_contents($dataFile, json_encode($orders, JSON_PRETTY_PRINT));
}

switch ($action) {
    case 'get_orders':
        // Возвращаем список всех заказов
        echo json_encode(getOrders());
        break;

    case 'add_order':
        // Добавление нового заказа (от терминала)
        $input = json_decode(file_get_contents('php://input'), true);
        if ($input) {
            $orders = getOrders();
            $newOrder = [
                'id' => 'O' . rand(100, 999),
                'status' => 'cooking',
                'items' => $input['items'] ?? []
            ];
            $orders[] = $newOrder;
            saveOrders($orders);
            echo json_encode(['success' => true, 'order' => $newOrder]);
        }
        break;

    case 'update_status':
        // Обновление статуса заказа (от панели повара/десктопа)
        $input = json_decode(file_get_contents('php://input'), true);
        if ($input && isset($input['id'])) {
            $orders = getOrders();
            foreach ($orders as &$order) {
                if ($order['id'] === $input['id']) {
                    $order['status'] = $input['status'];
                    break;
                }
            }
            saveOrders($orders);
            echo json_encode(['success' => true]);
        }
        break;

    default:
        echo json_encode(['error' => 'Invalid action']);
        break;
}
?>
