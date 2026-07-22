class Sale {
  final int id;
  final String saleNumber;
  final String? customerName;
  final String status;
  final DateTime saleDate;
  final double subtotal;
  final double discount;
  final double totalAmount;
  final double paidAmount;
  final double remainingAmount;
  final List<SaleItem>? items;

  Sale({
    required this.id,
    required this.saleNumber,
    this.customerName,
    required this.status,
    required this.saleDate,
    required this.subtotal,
    required this.discount,
    required this.totalAmount,
    required this.paidAmount,
    required this.remainingAmount,
    this.items,
  });

  factory Sale.fromJson(Map<String, dynamic> json) {
    return Sale(
      id: json['id'],
      saleNumber: json['sale_number'] ?? '',
      customerName: json['customer_name'],
      status: json['status'] ?? '',
      saleDate: DateTime.parse(json['sale_date'] ?? DateTime.now().toIso8601String()),
      subtotal: (json['subtotal'] ?? 0).toDouble(),
      discount: (json['discount'] ?? 0).toDouble(),
      totalAmount: (json['total_amount'] ?? 0).toDouble(),
      paidAmount: (json['paid_amount'] ?? 0).toDouble(),
      remainingAmount: (json['remaining_amount'] ?? 0).toDouble(),
      items: json['items'] != null
          ? (json['items'] as List).map((i) => SaleItem.fromJson(i)).toList()
          : null,
    );
  }
}

class SaleItem {
  final int id;
  final String productName;
  final int quantity;
  final double unitPrice;
  final double discount;
  final double totalPrice;

  SaleItem({
    required this.id,
    required this.productName,
    required this.quantity,
    required this.unitPrice,
    required this.discount,
    required this.totalPrice,
  });

  factory SaleItem.fromJson(Map<String, dynamic> json) {
    return SaleItem(
      id: json['id'],
      productName: json['product_name'] ?? '',
      quantity: json['quantity'] ?? 0,
      unitPrice: (json['unit_price'] ?? 0).toDouble(),
      discount: (json['discount'] ?? 0).toDouble(),
      totalPrice: (json['total_price'] ?? 0).toDouble(),
    );
  }
}