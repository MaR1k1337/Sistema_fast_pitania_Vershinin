using System;
using System.Collections.Generic;
using System.Net.Http;
using System.Text;
using System.Text.Json;
using System.Threading.Tasks;
using System.Windows;
using System.Windows.Threading;

namespace FastFoodStaff
{
    public partial class MainWindow : Window
    {
        private static readonly HttpClient client = new HttpClient();
        private const string BaseUrl = "http://localhost:8000/server/api.php"; 

        public MainWindow()
        {
            InitializeComponent();
            RefreshOrders();

            DispatcherTimer timer = new DispatcherTimer();
            timer.Interval = TimeSpan.FromSeconds(3);
            timer.Tick += (s, e) => RefreshOrders();
            timer.Start();
        }

        private async void RefreshOrders()
        {
            try
            {
                string response = await client.GetStringAsync($"{BaseUrl}?action=get_orders");
                var orders = JsonSerializer.Deserialize<List<OrderModel>>(response);
                
                OrdersList.ItemsSource = orders.FindAll(o => o.status == "cooking" || o.status == "ready");
            }
            catch (Exception)
            {
                // Игнорируем ошибку сети для таймера, чтобы не спамить
            }
        }

        private async void ActionButton_Click(object sender, RoutedEventArgs e)
        {
            var btn = sender as System.Windows.Controls.Button;
            var order = btn.DataContext as OrderModel;
            if (order == null) return;

            string newStatus = order.status == "cooking" ? "ready" : "completed";

            var data = new { id = order.id, status = newStatus };
            string json = JsonSerializer.Serialize(data);
            var content = new StringContent(json, Encoding.UTF8, "application/json");

            try
            {
                var response = await client.PostAsync($"{BaseUrl}?action=update_status", content);
                if (response.IsSuccessStatusCode)
                {
                    RefreshOrders();
                }
            }
            catch (Exception ex)
            {
                MessageBox.Show("Ошибка при передаче данных: " + ex.Message);
            }
        }
    }

    public class OrderModel
    {
        public string id { get; set; }
        public string status { get; set; }
        public List<string> items { get; set; }
        public string OrderId => id; 
        public string StatusDisplay => status == "cooking" ? "ГОТОВИТСЯ" : "ОЖИДАЕТ ВЫДАЧИ";
        public string ButtonText => status == "cooking" ? "ГОТОВ" : "ВЫДАНО";
        public string BackgroundColor => status == "cooking" ? "#3B82F6" : "#10B981";
    }
}
