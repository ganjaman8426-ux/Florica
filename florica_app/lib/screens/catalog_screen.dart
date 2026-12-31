import 'package:flutter/material.dart';

import '../models/bouquet.dart';
import '../services/api_client.dart';
import '../widgets/bouquet_card.dart';
import 'bouquet_detail_screen.dart';
import 'orders_screen.dart';
import 'tracking_screen.dart';

class CatalogScreen extends StatefulWidget {
  const CatalogScreen({super.key, required this.api});

  final ApiClient api;

  @override
  State<CatalogScreen> createState() => _CatalogScreenState();
}

class _CatalogScreenState extends State<CatalogScreen> {
  late Future<List<Bouquet>> _bouquets;

  @override
  void initState() {
    super.initState();
    _bouquets = widget.api.fetchBouquets();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('FLORiCa'),
        actions: [
          IconButton(
            icon: const Icon(Icons.local_shipping),
            onPressed: () => Navigator.push(
              context,
              MaterialPageRoute(builder: (_) => TrackingScreen(api: widget.api)),
            ),
          ),
          IconButton(
            icon: const Icon(Icons.receipt_long),
            onPressed: () => Navigator.push(
              context,
              MaterialPageRoute(builder: (_) => OrdersScreen(api: widget.api)),
            ),
          ),
        ],
      ),
      body: FutureBuilder<List<Bouquet>>(
        future: _bouquets,
        builder: (context, snapshot) {
          if (snapshot.connectionState == ConnectionState.waiting) {
            return const Center(child: CircularProgressIndicator());
          }
          if (snapshot.hasError) {
            return Center(child: Text('Ошибка загрузки: ${snapshot.error}'));
          }
          final items = snapshot.data ?? [];
          return GridView.builder(
            padding: const EdgeInsets.all(16),
            gridDelegate: const SliverGridDelegateWithMaxCrossAxisExtent(
              maxCrossAxisExtent: 220,
              childAspectRatio: 0.72,
              crossAxisSpacing: 12,
              mainAxisSpacing: 12,
            ),
            itemCount: items.length,
            itemBuilder: (context, i) => BouquetCard(
              bouquet: items[i],
              onTap: () => Navigator.push(
                context,
                MaterialPageRoute(builder: (_) => BouquetDetailScreen(bouquet: items[i], api: widget.api)),
              ),
            ),
          );
        },
      ),
    );
  }
}
