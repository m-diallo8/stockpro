import '../models/product.dart';
import '../config/api_config.dart';
import 'api_service.dart';

class ProductService {
  final ApiService _apiService;

  ProductService(this._apiService);

  Future<List<Product>> getProducts({String? search, int? categoryId}) async {
    try {
      final params = <String, String>{};
      if (search != null && search.isNotEmpty) params['search'] = search;
      if (categoryId != null) params['category'] = categoryId.toString();

      final response = await _apiService.get(ApiConfig.productsUrl, params: params);
      
      final results = response['results'] as List;
      return results.map((json) => Product.fromJson(json)).toList();
    } catch (e) {
      throw Exception('Erreur chargement produits: $e');
    }
  }

  Future<Product> getProduct(int id) async {
    try {
      final response = await _apiService.get('${ApiConfig.productsUrl}$id/');
      return Product.fromJson(response);
    } catch (e) {
      throw Exception('Erreur chargement produit: $e');
    }
  }

  Future<Product> createProduct(Map<String, dynamic> data) async {
    try {
      final response = await _apiService.post(ApiConfig.productsUrl, body: data);
      return Product.fromJson(response);
    } catch (e) {
      throw Exception('Erreur création produit: $e');
    }
  }
}