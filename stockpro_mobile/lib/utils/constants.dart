import 'package:flutter/material.dart';

class AppConstants {
  static const String appName = 'STOCKPRO';
  static const String appVersion = '1.0.0';
  
  static const Color primaryColor = Color(0xFF2563EB);
  static const Color successColor = Color(0xFF10B981);
  static const Color warningColor = Color(0xFFF59E0B);
  static const Color dangerColor = Color(0xFFEF4444);
  
  static const List<String> roles = [
    'ADMIN', 'MANAGER', 'CASHIER', 'STOREKEEPER', 'ACCOUNTANT', 'SALESPERSON', 'AUDITOR'
  ];
}