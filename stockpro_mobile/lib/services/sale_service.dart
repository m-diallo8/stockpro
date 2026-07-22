import '../models/sale.dart';
import '../config/api_config.dart';
import 'api_service.dart';

class SaleService {
  final ApiService _apiService;

  SaleService(this._apiService);

  Future<List<Sale>> getSales({int limit = 20}) async {
    try {
      final response = await _apiService.get(
        ApiConfig.salesUrl,
        params: {'limit': limit.toString()},
      );
      
      final results = response['results'] as List;
      return results.map((json) => Sale.fromJson(json)).toList();
    } catch (e) {
      throw Exception('Erreur chargement ventes: $e');
    }
  }

  Future<Sale> createSale(Map<String, dynamic> data) async {
    try {
      final response = await _apiService.post(ApiConfig.salesUrl, body: data);
      return Sale.fromJson(response);
    } catch (e) {
      throw Exception('Erreur création vente: $e');
    }
  }

  Future<Sale> getSaleDetail(int id) async {
    try {
      final response = await _apiService.get('${ApiConfig.salesUrl}$id/');
      return Sale.fromJson(response);
    } catch (e) {
      throw Exception('Erreur chargement vente: $e');
    }
  }
}