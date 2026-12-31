class Shipment {
  const Shipment({
    required this.trackingNumber,
    required this.status,
    required this.recipientName,
    required this.recipientAddress,
    required this.costMdl,
  });

  final String trackingNumber;
  final String status;
  final String recipientName;
  final String recipientAddress;
  final double costMdl;

  factory Shipment.fromJson(Map<String, dynamic> json) => Shipment(
        trackingNumber: (json['tracking_number'] ?? '') as String,
        status: (json['status'] ?? '') as String,
        recipientName: (json['recipient_name'] ?? '') as String,
        recipientAddress: (json['recipient_address'] ?? '') as String,
        costMdl: ((json['cost_mdl'] ?? 0) as num).toDouble(),
      );
}
