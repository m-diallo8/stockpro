import '../models/customer.dart';
import '../config/api_config.dart';
import 'api_service.dart';

class CustomerService {
  final ApiService _apiService;

  CustomerService(this._apiService);

  Future<List<Customer>> getCustomers({String? search}) async {
    try {
      final params = <String, String>{};
      if (search != null && search.isNotEmpty) params['search'] = search;

      final response = await _apiService.get(ApiConfig.customersUrl, params: params);
      
      final results = response['results'] as List;
      return results.map((json) => Customer.fromJson(json)).toList();
    } catch (e) {
      throw Exception('Erreur chargement clients: $e');
    }
  }

  Future<Customer> createCustomer(Map<String, dynamic> data) async {
    try {
      final response = await _apiService.post(ApiConfig.customersUrl, body: data);
      return Customer.fromJson(response);
    } catch (e) {
      throw Exception('Erreur création client: $e');
    }
  }
}