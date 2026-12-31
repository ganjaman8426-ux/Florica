class Order {
  const Order({
    required this.id,
    required this.orderType,
    required this.status,
    required this.totalAmountBani,
  });

  final String id;
  final String orderType;
  final String status;
  final int totalAmountBani;

  factory Order.fromJson(Map<String, dynamic> json) => Order(
        id: json['id'] as String,
        orderType: (json['order_type'] ?? '') as String,
        status: (json['status'] ?? '') as String,
        totalAmountBani: (json['total_amount_bani'] ?? 0) as int,
      );

  String get totalMdl => (totalAmountBani / 100).toStringAsFixed(0);
}
