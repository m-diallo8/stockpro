class Customer {
  final int id;
  final String fullName;
  final String? email;
  final String? phone;
  final String? address;
  final String? city;
  final String customerType;
  final bool isActive;

  Customer({
    required this.id,
    required this.fullName,
    this.email,
    this.phone,
    this.address,
    this.city,
    required this.customerType,
    required this.isActive,
  });

  factory Customer.fromJson(Map<String, dynamic> json) {
    return Customer(
      id: json['id'],
      fullName: json['full_name'] ?? json['first_name'] ?? '',
      email: json['email'],
      phone: json['phone'],
      address: json['address'],
      city: json['city'],
      customerType: json['customer_type'] ?? 'INDIVIDUAL',
      isActive: json['is_active'] ?? true,
    );
  }
}