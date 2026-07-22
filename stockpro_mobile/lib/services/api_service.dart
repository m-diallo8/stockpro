import 'dart:convert';
import 'dart:io';
import 'package:http/http.dart' as http;
import '../config/api_config.dart';

class ApiService {
  String? _token;

  void setToken(String token) {
    _token = token;
  }

  void clearToken() {
    _token = null;
  }

  Map<String, String> get _headers => {
    'Content-Type': 'application/json',
    'Accept': 'application/json',
    if (_token != null) 'Authorization': 'Token $_token',
  };

  // GET request
  Future<dynamic> get(String url, {Map<String, String>? params}) async {
    try {
      final uri = Uri.parse(url).replace(queryParameters: params);
      final response = await http.get(uri, headers: _headers);
      return _handleResponse(response);
    } on SocketException {
      throw Exception('Pas de connexion internet');
    }
  }

  // POST request
  Future<dynamic> post(String url, {Map<String, dynamic>? body}) async {
    try {
      final response = await http.post(
        Uri.parse(url),
        headers: _headers,
        body: body != null ? jsonEncode(body) : null,
      );
      return _handleResponse(response);
    } on SocketException {
      throw Exception('Pas de connexion internet');
    }
  }

  // PUT request
  Future<dynamic> put(String url, {Map<String, dynamic>? body}) async {
    try {
      final response = await http.put(
        Uri.parse(url),
        headers: _headers,
        body: body != null ? jsonEncode(body) : null,
      );
      return _handleResponse(response);
    } on SocketException {
      throw Exception('Pas de connexion internet');
    }
  }

  // DELETE request
  Future<dynamic> delete(String url) async {
    try {
      final response = await http.delete(Uri.parse(url), headers: _headers);
      return _handleResponse(response);
    } on SocketException {
      throw Exception('Pas de connexion internet');
    }
  }

  dynamic _handleResponse(http.Response response) {
    if (response.statusCode >= 200 && response.statusCode < 300) {
      if (response.body.isEmpty) return {};
      return jsonDecode(response.body);
    } else if (response.statusCode == 401) {
      throw Exception('Session expirée. Veuillez vous reconnecter.');
    } else if (response.statusCode == 403) {
      throw Exception('Accès non autorisé.');
    } else if (response.statusCode == 404) {
      throw Exception('Ressource non trouvée.');
    } else {
      final body = jsonDecode(response.body);
      throw Exception(body['detail'] ?? 'Erreur serveur');
    }
  }
}