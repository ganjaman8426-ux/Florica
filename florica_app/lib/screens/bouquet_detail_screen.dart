import 'package:flutter/material.dart';

import '../models/bouquet.dart';
import '../services/api_client.dart';
import '../theme.dart';
import 'checkout_screen.dart';

class BouquetDetailScreen extends StatelessWidget {
  const BouquetDetailScreen({super.key, required this.bouquet, required this.api});

  final Bouquet bouquet;
  final ApiClient api;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text(bouquet.name)),
      body: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Container(
              height: 240,
              width: double.infinity,
              decoration: BoxDecoration(
                color: sage.withValues(alpha: 0.2),
                borderRadius: BorderRadius.circular(12),
              ),
              child: const Center(child: Icon(Icons.local_florist, color: sage, size: 80)),
            ),
            const SizedBox(height: 16),
            Text(bouquet.name, style: const TextStyle(fontSize: 22, fontWeight: FontWeight.bold, color: charcoal)),
            const SizedBox(height: 8),
            Text('${bouquet.priceMdl} MDL', style: const TextStyle(fontSize: 18, color: sage, fontWeight: FontWeight.w600)),
            const SizedBox(height: 16),
            Text(bouquet.description, style: const TextStyle(color: charcoal)),
            const Spacer(),
            SizedBox(
              width: double.infinity,
              child: ElevatedButton(
                onPressed: () => Navigator.push(
                  context,
                  MaterialPageRoute(builder: (_) => CheckoutScreen(bouquet: bouquet, api: api)),
                ),
                child: const Text('Заказать'),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
