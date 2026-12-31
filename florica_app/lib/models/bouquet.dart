class Bouquet {
  const Bouquet({
    required this.id,
    required this.name,
    required this.description,
    required this.priceBani,
    required this.imageUrl,
  });

  final String id;
  final String name;
  final String description;
  final int priceBani; // минимальные единицы MDL (бань)
  final String imageUrl;

  factory Bouquet.fromJson(Map<String, dynamic> json) => Bouquet(
        id: json['id'] as String,
        name: json['name'] as String,
        description: (json['description'] ?? '') as String,
        priceBani: (json['price_bani'] ?? 0) as int,
        imageUrl: (json['image_url'] ?? '') as String,
      );

  String get priceMdl => (priceBani / 100).toStringAsFixed(0);
}
