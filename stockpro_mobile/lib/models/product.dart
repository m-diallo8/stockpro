class Product {
  final int id;
  final String sku;
  final String? barcode;
  final String name;
  final String? categoryName;
  final String? brandName;
  final double costPrice;
  final double sellingPrice;
  final double? taxRate;
  final int currentStock;
  final int minStock;
  final String? image;
  final String status;
  final DateTime createdAt;

  Product({
    required this.id,
    required this.sku,
    this.barcode,
    required this.name,
    this.categoryName,
    this.brandName,
    required this.costPrice,
    required this.sellingPrice,
    this.taxRate,
    required this.currentStock,
    required this.minStock,
    this.image,
    required this.status,
    required this.createdAt,
  });

  factory Product.fromJson(Map<String, dynamic> json) {
    return Product(
      id: json['id'],
      sku: json['sku'] ?? '',
      barcode: json['barcode'],
      name: json['name'] ?? '',
      categoryName: json['category_name'],
      brandName: json['brand_name'],
      costPrice: (json['cost_price'] ?? 0).toDouble(),
      sellingPrice: (json['selling_price'] ?? 0).toDouble(),
      taxRate: json['tax_rate'] != null ? (json['tax_rate'] as num).toDouble() : null,
      currentStock: json['current_stock'] ?? 0,
      minStock: json['min_stock'] ?? 0,
      image: json['image'],
      status: json['status'] ?? 'ACTIVE',
      createdAt: DateTime.parse(json['created_at'] ?? DateTime.now().toIso8601String()),
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'sku': sku,
      'barcode': barcode,
      'name': name,
      'cost_price': costPrice,
      'selling_price': sellingPrice,
      'current_stock': currentStock,
    };
  }

  bool get isLowStock => currentStock <= minStock && currentStock > 0;
  bool get isOutOfStock => currentStock <= 0;
  String get stockStatus => isOutOfStock ? 'Rupture' : (isLowStock ? 'Faible' : 'OK');
}