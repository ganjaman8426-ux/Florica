class Florist {
  const Florist({
    required this.id,
    required this.floristId,
    required this.fullName,
    required this.tier,
    required this.slaRating,
    required this.verified,
  });

  final int id;
  final String floristId;
  final String fullName;
  final String tier;
  final double slaRating;
  final bool verified;

  factory Florist.fromJson(Map<String, dynamic> json) => Florist(
        id: (json['id'] ?? 0) as int,
        floristId: (json['florist_id'] ?? '') as String,
        fullName: (json['full_name'] ?? '') as String,
        tier: (json['tier'] ?? '') as String,
        slaRating: ((json['sla_rating'] ?? 0) as num).toDouble(),
        verified: (json['verified'] ?? false) as bool,
      );
}
