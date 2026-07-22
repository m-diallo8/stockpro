String formatCurrency(double amount) {
  final parts = amount.toStringAsFixed(0).split('.');
  final integerPart = parts[0].replaceAllMapped(
    RegExp(r'(\d{1,3})(?=(\d{3})+(?!\d))'),
    (Match m) => '${m[1]} ',
  );
  return '$integerPart FCFA';
}