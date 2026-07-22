class ApiConfig {
  // Changer l'URL selon votre serveur
  static const String baseUrl = 'http://192.168.1.100:8000';
  static const String apiVersion = '/api/v1';
  static const String apiUrl = '$baseUrl$apiVersion';
  
  // Endpoints
  static const String loginUrl = '$baseUrl/api/auth/login/';
  static const String productsUrl = '$apiUrl/products/';
  static const String categoriesUrl = '$apiUrl/categories/';
  static const String customersUrl = '$apiUrl/customers/';
  static const String salesUrl = '$apiUrl/sales/';
  static const String stockItemsUrl = '$apiUrl/stock-items/';
  static const String invoicesUrl = '$apiUrl/invoices/';
  static const String dashboardUrl = '$baseUrl/api/dashboard/';
}