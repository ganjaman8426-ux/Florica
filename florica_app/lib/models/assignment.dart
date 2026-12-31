class Assignment {
  const Assignment({
    required this.id,
    required this.orderId,
    required this.floristId,
    required this.segment,
    required this.status,
    required this.qcStatus,
  });

  final int id;
  final String orderId;
  final String floristId;
  final String segment;
  final String status;
  final String qcStatus;

  factory Assignment.fromJson(Map<String, dynamic> json) => Assignment(
        id: (json['id'] ?? 0) as int,
        orderId: (json['order_id'] ?? '') as String,
        floristId: (json['florist_id'] ?? '') as String,
        segment: (json['segment'] ?? '') as String,
        status: (json['status'] ?? '') as String,
        qcStatus: (json['qc_status'] ?? '') as String,
      );
}
