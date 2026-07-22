import 'package:flutter/material.dart';
import '../models/user.dart';
import '../config/api_config.dart';
import 'api_service.dart';

class AuthService extends ChangeNotifier {
  final ApiService _apiService = ApiService();
  User? _user;
  bool _isLoading = true;
  String? _error;

  User? get user => _user;
  bool get isLoading => _isLoading;
  bool get isAuthenticated => _user != null && _user!.token != null;
  String? get error => _error;

  AuthService() {
    _checkStoredAuth();
  }

  Future<void> _checkStoredAuth() async {
    // Vérifier le token stocké localement (SharedPreferences)
    _isLoading = false;
    notifyListeners();
  }

  Future<bool> login(String username, String password) async {
    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      final response = await _apiService.post(
        ApiConfig.loginUrl,
        body: {'username': username, 'password': password},
      );

      final token = response['token'];
      _apiService.setToken(token);

      // Récupérer les infos utilisateur
      // Pour simplifier, on crée un user basique
      _user = User(
        id: 0,
        username: username,
        email: '',
        firstName: username,
        lastName: '',
        role: '',
        token: token,
      );

      _isLoading = false;
      notifyListeners();
      return true;
    } catch (e) {
      _error = e.toString();
      _isLoading = false;
      notifyListeners();
      return false;
    }
  }

  Future<void> logout() async {
    _user = null;
    _apiService.clearToken();
    notifyListeners();
  }

  ApiService get apiService => _apiService;
}